import org.apache.hadoop.conf.Configuration;  // Hadoop配置类，用于读取HDFS配置
import org.apache.hadoop.fs.FileStatus;  // 文件状态类，表示HDFS中文件/目录的元数据
import org.apache.hadoop.fs.FileSystem;  // Hadoop文件系统抽象类，提供操作HDFS的API
import org.apache.hadoop.fs.Path;  // Hadoop路径类，表示HDFS中的文件/目录路径

import java.io.BufferedReader;  // 缓冲字符输入流，用于高效读取文本文件
import java.io.IOException;  // IO异常类
import java.io.InputStreamReader;  // 将字节流转换为字符流的桥接器
import java.sql.Connection;  // JDBC数据库连接接口
import java.sql.DriverManager;  // JDBC驱动管理类，用于获取数据库连接
import java.sql.PreparedStatement;  // 预编译SQL语句接口，防止SQL注入
import java.sql.SQLException;  // SQL异常类
import java.util.regex.Matcher;  // 正则表达式匹配器，用于模式匹配
import java.util.regex.Pattern;  // 正则表达式模式类，用于编译正则表达式

public class HdfsToMySQLImporter {

    // --- HDFS 配置 ---
    // HDFS NameNode地址，如果你的core-site.xml在classpath中，可以不写
    private static final String HDFS_URI = "hdfs://cluster1:9000";  // HDFS集群的URI地址
    // 存放聚合结果文件的HDFS目录
    private static final String HDFS_SOURCE_DIR = "/data/flight_summary_hdfs/";  // HDFS源数据目录路径

    // --- MySQL 配置 ---
    private static final String MYSQL_URL = "jdbc:mysql://rm-bp1u6l0jdv9a9d65m5o.mysql.rds.aliyuncs.com:3306/bd_lab4?useSSL=false&serverTimezone=UTC";  // MySQL数据库连接URL
    private static final String MYSQL_USER = "Manager";  // MySQL数据库用户名
    private static final String MYSQL_PASSWORD = "Manager123";  // MySQL数据库密码
    private static final String MYSQL_TABLE_NAME = "visualization_dailyflightsummary";  // 目标MySQL表名

    // 主程序入口
    public static void main(String[] args) {
        Connection mysqlConnection = null;  // MySQL数据库连接对象
        try {
            // 1. 连接到MySQL数据库
            System.out.println("正在连接到MySQL数据库...");
            mysqlConnection = DriverManager.getConnection(MYSQL_URL, MYSQL_USER, MYSQL_PASSWORD);  // 获取数据库连接
            mysqlConnection.setAutoCommit(false); // 开启事务，用于批量插入
            System.out.println("MySQL连接成功！");

            // 清空旧数据 (可选，每次运行前清空表，避免数据重复)
            clearTable(mysqlConnection);  // 调用清空表方法

            // 2. 准备SQL插入语句
            String insertSql = "INSERT INTO " + MYSQL_TABLE_NAME
                    + " (hour_range, airline_code, success_count) VALUES (?, ?, ?)";  // 准备插入SQL语句模板
            PreparedStatement preparedStatement = mysqlConnection.prepareStatement(insertSql);  // 创建预编译语句对象
            System.out.println("MySQL插入语句已准备。");

            // 3. 连接到HDFS并读取文件
            System.out.println("正在连接到HDFS...");
            Configuration conf = new Configuration();  // 创建Hadoop配置对象
            FileSystem fs = FileSystem.get(conf);  // 获取HDFS文件系统实例
            Path hdfsDir = new Path(HDFS_SOURCE_DIR);  // 创建HDFS路径对象

            if (!fs.exists(hdfsDir)) {  // 检查HDFS目录是否存在
                System.err.println("错误: HDFS目录 " + HDFS_SOURCE_DIR + " 不存在！");
                return;
            }
            System.out.println("HDFS连接成功！");

            // 4. 遍历HDFS目录下的所有文件进行处理
            FileStatus[] fileStatuses = fs.listStatus(hdfsDir);  // 获取目录下所有文件状态
            int totalRecordsAdded = 0;  // 记录成功插入的总记录数
            int batchSize = 1000; // 每1000条记录执行一次批量插入

            // 定义正则表达式模式
            Pattern hourPattern = Pattern.compile("^(\\d{2}-\\d{2})$");  // 匹配小时范围的正则表达式
            Pattern airlinePattern = Pattern.compile("^([A-Z]{2})\\s*:\\s*(\\d+)$");  // 匹配航空公司代码和计数的正则表达式

            // 遍历HDFS目录下的所有文件
            for (FileStatus status : fileStatuses) {
                // 只处理以"booking_summary"开头的文件
                if (status.isFile() && status.getPath().getName().startsWith("booking_summary")) {
                    System.out.println("  正在处理文件: " + status.getPath().getName());
                    String currentHourRange = null;  // 当前处理的小时范围

                    // 使用try-with-resources自动关闭资源
                    try (BufferedReader reader = new BufferedReader(new InputStreamReader(fs.open(status.getPath())))) {
                        String line;
                        // 逐行读取文件内容
                        while ((line = reader.readLine()) != null) {
                            line = line.trim();  // 去除行首尾空白字符
                            Matcher hourMatcher = hourPattern.matcher(line);  // 创建小时范围匹配器
                            Matcher airlineMatcher = airlinePattern.matcher(line);  // 创建航空公司匹配器

                            // 如果是小时范围行
                            if (hourMatcher.matches()) {
                                currentHourRange = hourMatcher.group(1);  // 提取小时范围
                            } 
                            // 如果是航空公司数据行且已有小时范围
                            else if (airlineMatcher.matches() && currentHourRange != null) {
                                String airlineCode = airlineMatcher.group(1);  // 提取航空公司代码
                                int successCount = Integer.parseInt(airlineMatcher.group(2));  // 提取成功计数

                                // 只有当计数值大于0时才插入
                                if (successCount > 0) {
                                    // 设置预编译语句的参数
                                    preparedStatement.setString(1, currentHourRange);
                                    preparedStatement.setString(2, airlineCode);
                                    preparedStatement.setInt(3, successCount);
                                    preparedStatement.addBatch(); // 添加到批量处理
                                    totalRecordsAdded++;  // 增加总记录数

                                    // 达到批量大小后执行批量插入
                                    if (totalRecordsAdded % batchSize == 0) {
                                        System.out.println("  正在执行批量插入，已处理 " + totalRecordsAdded + " 条记录...");
                                        preparedStatement.executeBatch(); // 执行批量插入
                                        mysqlConnection.commit(); // 提交事务
                                    }
                                }
                            }
                        }
                    }
                }
            }

            // 执行最后一批不足batchSize的记录
            System.out.println("正在执行最后一批插入...");
            preparedStatement.executeBatch();  // 执行剩余的批量操作
            mysqlConnection.commit();  // 提交事务

            System.out.println("\n数据导入完成！总共向MySQL插入了 " + totalRecordsAdded + " 条有效记录。");

            // 关闭资源
            preparedStatement.close();  // 关闭预编译语句
            fs.close();  // 关闭HDFS文件系统

        } catch (SQLException e) {
            System.err.println("MySQL数据库操作失败！");
            e.printStackTrace();
            if (mysqlConnection != null) {
                try {
                    mysqlConnection.rollback(); // 如果出错，回滚事务
                } catch (SQLException ex) {
                    ex.printStackTrace();
                }
            }
        } catch (IOException e) {
            System.err.println("HDFS操作失败！");
            e.printStackTrace();
        } finally {
            // 确保数据库连接被关闭
            if (mysqlConnection != null) {
                try {
                    mysqlConnection.close();
                    System.out.println("MySQL连接已关闭。");
                } catch (SQLException e) {
                    e.printStackTrace();
                }
            }
        }
    }

    /**
     * 清空目标表的数据
     * 
     * @param connection 数据库连接
     * @throws SQLException
     */
    private static void clearTable(Connection connection) throws SQLException {
        System.out.println("正在清空旧数据从表: " + MYSQL_TABLE_NAME);
        // 使用try-with-resources自动关闭资源
        try (PreparedStatement statement = connection.prepareStatement("TRUNCATE TABLE " + MYSQL_TABLE_NAME)) {
            statement.execute();  // 执行清空表操作
            connection.commit();  // 提交事务
        }
        System.out.println("旧数据已清空。");
    }
}