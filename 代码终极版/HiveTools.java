import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.List;
import java.util.ArrayList;

public class HiveTools {
    // Hive JDBC驱动类名
    private static String driverName = "org.apache.hive.jdbc.HiveDriver";
    // HiveServer2的连接URL
    private static String url = "jdbc:hive2://cluster2:10000/default";
    // 连接Hive的用户名
    private static String user = "hadoop";
    // 连接Hive的密码，密码为空不填
    private static String password = "";

    private Connection conn = null;
    private Statement stmt = null;

    /**
     * 构造函数，加载驱动并建立连接
     * 
     * @throws SQLException
     */
    public HiveTools() throws SQLException {
        try {
            Class.forName(driverName);
            conn = DriverManager.getConnection(url, user, password);
            stmt = conn.createStatement();
            System.out.println("成功连接到HiveServer2。");
        } catch (ClassNotFoundException e) {
            System.err.println("找不到Hive JDBC驱动。请确保hive-jdbc-standalone.jar在classpath中。");
            e.printStackTrace();
            throw new SQLException(e);
        }
    }

    /**
     * 关闭所有资源
     */
    public void close() {
        try {
            if (stmt != null) {
                stmt.close();
            }
            if (conn != null) {
                conn.close();
            }
            System.out.println("已关闭Hive JDBC连接。");
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    /**
     * 创建一个表来存储聚合结果，如果表已存在则先删除。
     * 
     * @param tableName 表名
     * @throws SQLException
     */
    public void createSummaryTable(String tableName) throws SQLException {
        String dropSql = "DROP TABLE IF EXISTS " + tableName;
        String createSql = "CREATE TABLE " + tableName + " (" +
                "    time_hour      INT," +
                "    airline_code   STRING," +
                "    success_count  INT" +
                ") ROW FORMAT DELIMITED FIELDS TERMINATED BY ','"; // 定义表结构和分隔符

        System.out.println("正在执行: " + dropSql);
        stmt.execute(dropSql);
        System.out.println("正在执行: " + createSql);
        stmt.execute(createSql);
        System.out.println("表 '" + tableName + "' 创建成功。");
    }

    /**
     * 将Storm Bolt聚合的结果插入到Hive表中
     * 
     * @param tableName 表名
     * @param list_camp 航空公司代码列表
     * @param sum       二维数组，存储[小时][航空公司]的计数值
     * @throws SQLException
     */
    public void storeToHive(String tableName, List<String> list_camp, int[][] sum) throws SQLException {
        System.out.println("************** 开始将聚合结果写入 Hive **************");
        if (list_camp == null || list_camp.isEmpty() || sum == null) {
            System.err.println("传入的数据为空，无法写入Hive。");
            return;
        }

        // 遍历所有小时和所有航空公司，将有计数的记录插入Hive
        for (int hour = 0; hour < sum.length; hour++) {
            for (int camp_idx = 0; camp_idx < list_camp.size(); camp_idx++) {
                int count = sum[hour][camp_idx];
                // 只有当计数值大于0时才插入，减少不必要的操作
                if (count > 0) {
                    String airline = list_camp.get(camp_idx);
                    // 构造 INSERT 语句
                    String insertSql = "INSERT INTO TABLE " + tableName + " VALUES (" +
                            hour + ", '" + airline + "', " + count + ")";

                    System.out.println("正在执行插入: " + insertSql);
                    stmt.execute(insertSql);
                }
            }
        }
        System.out.println("************** 数据写入 Hive 完成 **************");
    }

    /**
     * 查询并打印表中的所有数据
     * 
     * @param tableName 表名
     * @throws SQLException
     */
    public void selectAll(String tableName) throws SQLException {
        String sql = "SELECT * FROM " + tableName;
        System.out.println("查询表 '" + tableName + "' 的所有数据:");
        ResultSet res = stmt.executeQuery(sql);
        while (res.next()) {
            System.out.println(res.getInt(1) + "\t" + res.getString(2) + "\t" + res.getInt(3));
        }
    }
}