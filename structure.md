# 项目文件结构详解 (Tree格式)

这份文档以`tree`命令的格式，详细解析了项目中每一个代码相关文件的具体作用，旨在为您的答辩提供最清晰、最细致的文件级别参考。

E:.
│
├── **manage.py**
│   └── **作用**: Django项目的核心命令行管理工具。所有项目级的管理任务都通过它执行，例如：
│       - `python manage.py runserver`: 启动用于开发的Web服务器。
│       - `python manage.py <command>`: 执行在`visualization/management/commands`中定义的自定义命令（如`populate_data`）。
│
├── **requirements.txt**
│   └── **作用**: 定义了项目的所有Python依赖库及其版本。通过`pip install -r requirements.txt`命令可以一键安装所有必需的包，确保在任何环境中都能成功运行项目。常见的库包括`Django`, `faker`, `tqdm`等。
│
├── **BD_lab4/** (Django项目配置目录)
│   ├── **settings.py**
│   │   └── **作用**: Django项目的"心脏"，包含了所有的配置信息。
│   │       - `SECRET_KEY`: 项目的安全密钥。
│   │       - `DEBUG`: 调试模式开关，开发时为`True`，生产环境为`False`。
│   │       - `INSTALLED_APPS`: 注册项目中所有启用的Django应用，如`visualization`。
│   │       - `DATABASES`: 配置数据库连接信息（本项目从MySQL切换到了SQLite）。
│   │       - `STATIC_URL`, `STATICFILES_DIRS`: 定义静态文件（CSS, JS, 图片）的访问路径和存放位置。
│   │
│   ├── **urls.py**
│   │   └── **作用**: 项目的根URL配置。它是所有HTTP请求的入口，负责根据URL路径将请求分发给正确的应用处理。例如，它会将所有指向`/`的请求都转发给`visualization`应用的`urls.py`文件进行下一步处理。
│   │
│   ├── **wsgi.py**
│   │   └── **作用**: Web服务器网关接口（WSGI）的配置文件。它是项目与生产环境Web服务器（如Gunicorn, uWSGI）之间的桥梁，用于线上部署。
│   │
│   └── **__init__.py**
│       └── **作用**: 一个空文件，但它的存在告诉Python，`BD_lab4`这个目录应该被当作一个Python包来对待。
│
├── **visualization/** (核心数据可视化应用)
│   │
│   ├── **models.py**
│   │   └── **作用**: 定义应用的数据模型，即数据库表的结构。
│   │       - `FlightBooking`类: 对应数据库中的`visualization_flightbooking`表，定义了航班预订信息的字段，如`booking_reference`, `airline`, `departure_time`, `price`等。Django的ORM会根据这个类来创建表和操作数据。
│   │
│   ├── **views.py**
│   │   └── **作用**: 项目的业务逻辑核心。处理由`urls.py`转发来的用户请求，执行数据操作，并决定返回什么内容。
│   │       - `data_statistics(request)`: 处理统计页面的请求。从数据库中查询并聚合数据（总订单、平均价格、各航司占比等），将结果处理成Chart.js需要的格式，传递给前端模板。
│   │       - `data_query(request)`: 处理数据查询页面的请求。根据用户提交的筛选条件（如日期、航空公司）进行数据库过滤查询，并使用分页器返回特定页码的数据。
│   │       - `data_sorting(request)`: 处理数据排序页面的请求。获取全量数据，并根据用户点击的表头进行排序展示。
│   │
│   ├── **urls.py**
│   │   └── **作用**: `visualization`应用的URL配置文件。它接收从项目根`urls.py`传来的请求，并将其精确匹配到`views.py`中的具体函数。
│   │       - `path('statistics/', views.data_statistics, name='data_statistics')`: 定义了`/statistics/`路径由`data_statistics`函数处理。
│   │
│   ├── **admin.py**: 注册`models.py`中定义的模型到Django自带的后台管理系统。
│   ├── **apps.py**: `visualization`应用自身的配置信息。
│   ├── **tests.py**: 用于编写单元测试，确保代码质量。
│   │
│   ├── **management/commands/** (自定义管理命令)
│   │   └── **populate_data.py**
│   │       └── **作用**: [关键脚本] 一个自定义的Django管理命令。用于将`data.txt`中的海量（200万+）原始日志数据进行解析、清洗，并批量高效地存入到SQLite数据库的`FlightBooking`表中。使用了`tqdm`库来显示数据导入进度条。
│   │
│   ├── **templates/visualization/** (HTML模板目录)
│   │   ├── **base.html**: 所有页面的基础模板，包含公共的导航栏、页脚、CSS和JS引用。
│   │   ├── **data_statistics.html**: 数据统计页面的模板，包含用于渲染图表的`<canvas>`元素和引用Chart.js的脚本。
│   │   ├── **data_query.html**: 数据查询页面的模板，包含筛选表单和展示查询结果的表格。
│   │   ├── **data_sorting.html**: 数据排序页面的模板，包含一个支持点击表头排序的功能性表格。
│   │   └── **pagination.html**: 可复用的分页组件模板。
│   │
│   └── **templatetags/** (自定义模板标签)
│       └── **custom_filters.py**: 定义自定义的模板过滤器，用于在HTML模板中直接对变量进行格式化（例如，将数字格式化为货币）。
│
└── **代码终极版/** (Java大数据处理流水线)
    │
    ├── **Kafka_Producer.java**
    │   └── **作用**: Kafka生产者。它负责读取本地的日志文件，并将每条日志作为一条消息发布到Kafka集群的指定主题(Topic)上，从而模拟实时数据流的产生。
    │
    ├── **KafkaLogTopology.java**
    │   └── **作用**: Storm拓扑（Topology）的定义文件。它描述了一个完整的数据处理工作流：从哪个Kafka主题消费数据，以及数据应该依次流经哪些Bolt进行处理。
    │
    ├── **LogParserBolt.java**
    │   └── **作用**: Storm处理单元（Bolt）。它接收从Kafka传来的原始日志行（字符串），然后进行解析，提取出航班号、时间、价格等关键信息，将其转换为结构化的数据元组（Tuple）并发送给下一个Bolt。
    │
    ├── **AggregationBolt.java** / **Sum_Bolt.java**
    │   └── **作用**: Storm聚合处理单元（Bolt）。它接收`LogParserBolt`处理后的结构化数据，并进行实时聚合计算。例如，按小时、按航空公司统计订单数量和总金额。
    │
    ├── **ResultPrinterBolt.java**
    │   └── **作用**: Storm调试用的Bolt。它通常位于拓扑的末端，作用是打印它接收到的任何数据到控制台，方便开发者在开发阶段查看数据流是否正确。
    │
    ├── **HdfsToMySQLImporter.java**
    │   └── **作用**: 一个独立的Java程序，功能是将存储在HDFS中的数据文件导入到MySQL数据库中。这是一个典型的ETL工具，用于连接Hadoop生态和关系型数据库。
    │
    ├── **HiveTools.java**
    │   └── **作用**: 一个Hive数据库的JDBC工具类。它封装了连接Hive、执行HQL（Hive SQL）查询、插入数据等操作。在Storm拓扑中，Bolt可以调用这个工具类，将实时聚合的结果直接写入Hive数仓。
    │
    └── **settings.xml**
        └── **作用**: Maven项目的配置文件。它定义了项目构建的规则、依赖的Java库（如Kafka, Storm, Hadoop的客户端库）以及仓库地址等。


.
├── manage.py                   # Django项目的命令行工具，用于运行服务器、数据库迁移、执行自定义脚本等。
├── requirements.txt            # Python的依赖包列表，定义了项目运行所需的所有第三方库（如Django, Faker, tqdm）。
├── BD_lab4/                    # Django项目的核心配置目录
│   ├── settings.py             # 项目的主配置文件，包含数据库、应用列表、静态文件路径等所有配置。
│   ├── urls.py                 # 项目的根URL配置文件，是所有访问请求的入口，负责将URL分发到对应的应用。
│   └── wsgi.py                 # WSGI（Web服务器网关接口）的配置文件，用于项目在生产环境的部署。
│
├── visualization/              # 项目的核心应用 "visualization"，负责所有数据处理和可视化功能。
│   ├── models.py               # 定义了数据库模型（数据表结构），如 FlightBooking 航班预订信息表。
│   ├── views.py                # 项目的核心业务逻辑。处理前端请求，从数据库查询和处理数据，并返回给模板进行渲染。
│   ├── urls.py                 # "visualization" 应用的URL配置文件，定义该应用下的所有页面路径（如 /statistics, /query）。
│   ├── management/commands/    # 存放自定义Django管理命令的目录。
│   │   └── populate_data.py    # [关键] 自定义数据填充脚本，负责解析巨大的`data.txt`日志文件，并将有效数据批量存入数据库。
│   ├── templates/visualization/ # 存放HTML模板文件的目录。
│   │   ├── base.html           # 基础模板，定义了网站的公共部分，如导航栏和页脚，其他页面都继承于它。
│   │   ├── data_statistics.html # 数据统计与可视化页面，使用Chart.js库将后端数据渲染成柱状图、饼图和折线图。
│   │   ├── data_query.html     # 数据查询页面，提供筛选条件，以分页表格的形式展示符合条件的航班数据。
│   │   └── data_sorting.html   # 数据排序页面，展示一个可按不同列排序的航班全量数据表格。
│   └── templatetags/           # 存放自定义模板标签和过滤器的目录。
│       └── custom_filters.py   # 自定义模板过滤器，用于在模板中对数据进行特殊格式化。
│
└── 代码终极版/                 # [关键] 包含一个独立的大数据处理流水线（Pipeline）的Java代码。
    ├── Kafka_Producer.java     # Kafka生产者程序。模拟数据采集过程，读取日志文件并将其逐行发送到Kafka消息队列中。
    ├── KafkaLogTopology.java   # Storm拓扑（Topology）定义文件。描述了如何从Kafka消费数据，并定义了处理这些数据的计算逻辑流。
    ├── LogParserBolt.java      # Storm中的一个处理单元（Bolt）。负责接收从Kafka传来的原始日志，并将其解析为结构化的数据。
    ├── AggregationBolt.java    # Storm中的聚合处理单元（Bolt）。对解析后的数据流进行实时聚合计算（如按小时统计订单量）。
    ├── HdfsToMySQLImporter.java # 一个Java工具，用于将HDFS（Hadoop分布式文件系统）中的数据导入到MySQL数据库中。
    └── settings.xml            # Maven项目的配置文件，用于管理Java项目的依赖和构建设置。



好的，没问题。答辩要求逐行理解代码是非常正确的，这能体现你对项目细节的掌控力。我们一步一步来，先把这三个Java文件彻底讲清楚。

### **一、 整体逻辑梳理**

首先，你要明白这三个文件代表了两种**完全不同**的数据处理思想和流水线（Pipeline）。在答辩时能说清这一点会非常加分。

1.  **`HdfsToMySQLImporter.java` - 代表【批处理ETL】流水线**
    *   **定位**: 这是一个独立的、一次性运行的Java程序（有`main`方法）。
    *   **工作模式**: **ETL (Extract, Transform, Load)**。
        *   **Extract (提取)**: 从**HDFS**上读取已经计算好的聚合结果文件（比如那些`booking_summary_xxx.txt`）。
        *   **Transform (转换)**: 在Java内存中解析这些文本文件，把非结构化的文本（如 "CA: 123"）转换成结构化的数据（如 `hour_range="10-11"`, `airline_code="CA"`, `count=123`）。
        *   **Load (加载)**: 将转换好的结构化数据，通过JDBC批量插入到云端的**MySQL**数据库中，供数据可视化系统直接查询。
    *   **总结**: 这是一条**离线**的、**批处理**的数据链路。它的任务是“将Hadoop生态中的数据，搬运并同步到关系型数据库中”。

2.  **`Sum_Bolt.java` + `HiveTools.java` - 代表【实时流处理】流水线**
    *   **定位**: 这两个文件是 **Apache Storm** 实时计算框架的**组件**，它们本身不能独立运行，必须被打包并提交到Storm集群中。
    *   **工作模式**: **实时聚合与存储**。
        *   `Sum_Bolt.java`: 这是Storm拓扑中的一个**计算单元**。它会**持续不断地**接收上一个组件（比如`LogParserBolt`）发来的**单条**数据流。它在自己的**内存**中进行实时累加计算，维护一个计数矩阵（`sum[][]`）。
        *   `HiveTools.java`: 这是一个**工具类（Helper）**。它不处理业务逻辑，只负责一件事：提供一套标准的、可复用的方法来**连接和操作Hive数据库**。它把连接Hive的复杂细节（如加载驱动、创建连接、执行HQL）都封装好了。
    *   **协作方式**: `Sum_Bolt`在完成所有计算后（当整个拓扑被关闭时），会调用`HiveTools`提供的功能，将自己内存里最终的聚合结果**一次性**写入到**Hive**数据仓库中。
    *   **总结**: 这是一条**准实时**的、**流式处理**的数据链路。它的任务是“在数据流动的过程中直接进行计算，并将最终结果存入大数据仓库Hive”。

---

### **二、 逐行 `HdfsToMySQLImporter.java` (HDFS -> MySQL)**


```java
// --- HDFS 和 MySQL 的配置信息 ---
// 定义了HDFS和MySQL的地址、用户名、密码、目标表名等。
// 在答辩时可以说：为了演示方便，配置信息硬编码在代码中，
// 在生产环境中，通常会把这些信息放在外部的配置文件（如.properties或.yml文件）中，方便修改且更安全。
private static final String HDFS_URI = "hdfs://cluster1:9000";
private static final String HDFS_SOURCE_DIR = "/data/flight_summary_hdfs/";
private static final String MYSQL_URL = "jdbc:mysql://rm-bp1u6l0jdv9a9d65m5o.mysql.rds.aliyuncs.com:3306/bd_lab4?useSSL=false&serverTimezone=UTC";
private static final String MYSQL_USER = "Manager";
private static final String MYSQL_PASSWORD = "Manager123";
private static final String MYSQL_TABLE_NAME = "visualization_dailyflightsummary";

public static void main(String[] args) {
    Connection mysqlConnection = null; // 先声明连接对象，方便在finally中关闭
    try {
        // 1. 连接MySQL
        System.out.println("正在连接到MySQL数据库...");
        // 使用JDBC的DriverManager来获取数据库连接
        mysqlConnection = DriverManager.getConnection(MYSQL_URL, MYSQL_USER, MYSQL_PASSWORD);
        // [关键点] 关闭自动提交，开启事务管理。这是为了后续的批量插入。
        // 如果不关闭，每条INSERT都会是一个独立的事务，性能极差。
        mysqlConnection.setAutoCommit(false);
        System.out.println("MySQL连接成功！");

        // 在导入前，清空目标表，防止重复导入数据
        clearTable(mysqlConnection);

        // 2. 准备SQL插入语句
        // 使用PreparedStatement，这是JDBC的最佳实践。
        // 好处1: 防止SQL注入攻击。
        // 好处2: 预编译SQL语句，重复执行时效率更高。
        // `?`是占位符，后续会用真实数据替换。
        String insertSql = "INSERT INTO " + MYSQL_TABLE_NAME
                + " (hour_range, airline_code, success_count) VALUES (?, ?, ?)";
        PreparedStatement preparedStatement = mysqlConnection.prepareStatement(insertSql);

        // 3. 连接HDFS
        System.out.println("正在连接到HDFS...");
        // 创建Hadoop配置对象，它会自动加载classpath下的core-site.xml, hdfs-site.xml等配置
        Configuration conf = new Configuration();
        // 根据配置获取HDFS文件系统的实例
        FileSystem fs = FileSystem.get(conf);
        // 创建一个指向HDFS目标目录的Path对象
        Path hdfsDir = new Path(HDFS_SOURCE_DIR);

        // 4. 遍历HDFS目录，解析文件并添加到批处理中
        FileStatus[] fileStatuses = fs.listStatus(hdfsDir); // 获取目录下所有文件/文件夹的状态
        int totalRecordsAdded = 0;
        int batchSize = 1000; // 定义批处理大小，每1000条记录执行一次数据库插入

        // [关键点] 这是核心的解析逻辑，使用正则表达式来匹配特定格式的行
        Pattern hourPattern = Pattern.compile("^(\\d{2}-\\d{2})$"); // 匹配 "xx-xx" 格式的小时范围
        Pattern airlinePattern = Pattern.compile("^([A-Z]{2})\\s*:\\s*(\\d+)$"); // 匹配 "XX: xxx" 格式的航司和数量

        for (FileStatus status : fileStatuses) { // 遍历HDFS目录下的每个文件
            if (status.isFile() && status.getPath().getName().startsWith("booking_summary")) {
                System.out.println("  正在处理文件: " + status.getPath().getName());
                String currentHourRange = null; // 用于记录当前正在处理的小时范围

                // 使用 try-with-resources 语法，可以自动关闭BufferedReader和文件流
                try (BufferedReader reader = new BufferedReader(new InputStreamReader(fs.open(status.getPath())))) {
                    String line;
                    while ((line = reader.readLine()) != null) { // 逐行读取文件内容
                        line = line.trim();
                        Matcher hourMatcher = hourPattern.matcher(line);
                        Matcher airlineMatcher = airlinePattern.matcher(line);

                        if (hourMatcher.matches()) { // 如果当前行是小时范围
                            currentHourRange = hourMatcher.group(1); // 更新当前小时范围
                        } else if (airlineMatcher.matches() && currentHourRange != null) { // 如果是航司数据行
                            String airlineCode = airlineMatcher.group(1); // 提取航司代码
                            int successCount = Integer.parseInt(airlineMatcher.group(2)); // 提取计数值

                            // [关键点] 将解析出的数据设置到PreparedStatement的占位符中
                            preparedStatement.setString(1, currentHourRange);
                            preparedStatement.setString(2, airlineCode);
                            preparedStatement.setInt(3, successCount);
                            preparedStatement.addBatch(); // 将这条设置好的SQL语句添加到批处理中
                            totalRecordsAdded++;

                            // 如果累积的批处理数量达到设定的batchSize
                            if (totalRecordsAdded % batchSize == 0) {
                                preparedStatement.executeBatch(); // [性能优化] 执行批量插入
                                mysqlConnection.commit(); // 提交本次事务
                            }
                        }
                    }
                }
            }
        }

        // 5. 提交最后一批数据
        System.out.println("正在执行最后一批插入...");
        preparedStatement.executeBatch(); // 执行循环结束后剩余的、不足一个batchSize的SQL语句
        mysqlConnection.commit(); // 提交最后的事务

        System.out.println("\n数据导入完成！");

    } catch (SQLException e) { // 捕获SQL相关的异常
        e.printStackTrace();
        if (mysqlConnection != null) {
            try {
                mysqlConnection.rollback(); // [关键点] 如果发生错误，回滚事务，撤销所有未提交的更改
            } catch (SQLException ex) {
                ex.printStackTrace();
            }
        }
    } catch (IOException e) { // 捕获HDFS读写相关的异常
        e.printStackTrace();
    } finally { // [关键点] finally块确保无论是否发生异常，资源都会被关闭
        if (mysqlConnection != null) {
            try {
                mysqlConnection.close(); // 关闭数据库连接
                System.out.println("MySQL连接已关闭。");
            } catch (SQLException e) {
                e.printStackTrace();
            }
        }
    }
}

/** 清空表的辅助方法 */
private static void clearTable(Connection connection) throws SQLException {
    // TRUNCATE TABLE比DELETE FROM效率更高，因为它不记录行删除的日志
    try (PreparedStatement statement = connection.prepareStatement("TRUNCATE TABLE " + MYSQL_TABLE_NAME)) {
        statement.execute();
        connection.commit(); // TRUNCATE是DDL，在某些DB中会隐式提交，但显式提交更保险
    }
}
```

---

### **三、 逐行精讲 `Sum_Bolt.java` 和 `HiveTools.java` (Storm -> Hive)**

这两个要结合起来看，`Sum_Bolt`是使用者，`HiveTools`是工具。

#### **`HiveTools.java` 精讲**

```java
public class HiveTools {
    // --- Hive JDBC 连接配置 ---
    private static String driverName = "org.apache.hive.jdbc.HiveDriver"; // Hive的JDBC驱动类
    private static String url = "jdbc:hive2://cluster2:10000/default"; // 连接HiveServer2的URL
    private static String user = "hadoop";
    private static String password = "";

    private Connection conn = null; // JDBC连接对象
    private Statement stmt = null;  // 执行HQL语句的对象

    /** 构造函数: 在这里建立和Hive的连接 */
    public HiveTools() throws SQLException {
        try {
            Class.forName(driverName); // 1. 加载驱动到JVM内存
            // 2. 建立连接
            conn = DriverManager.getConnection(url, user, password);
            // 3. 创建Statement对象，用于发送SQL
            stmt = conn.createStatement();
            System.out.println("成功连接到HiveServer2。");
        } catch (ClassNotFoundException e) {
            // 如果驱动的jar包不在classpath中，会抛出此异常
            System.err.println("找不到Hive JDBC驱动。请确保hive-jdbc-standalone.jar在classpath中。");
            throw new SQLException(e);
        }
    }

    /** 创建存储结果的表 */
    public void createSummaryTable(String tableName) throws SQLException {
        String dropSql = "DROP TABLE IF EXISTS " + tableName; // 如果表存在，先删除，保证幂等性
        String createSql = "CREATE TABLE " + tableName + " (" +
                "    time_hour      INT," +
                "    airline_code   STRING," +
                "    success_count  INT" +
                ") ROW FORMAT DELIMITED FIELDS TERMINATED BY ','"; // HQL建表语句

        System.out.println("正在执行: " + dropSql);
        stmt.execute(dropSql);
        System.out.println("正在执行: " + createSql);
        stmt.execute(createSql);
        System.out.println("表 '" + tableName + "' 创建成功。");
    }

    /** [核心] 将内存中的聚合结果写入Hive */
    public void storeToHive(String tableName, List<String> list_camp, int[][] sum) throws SQLException {
        // 遍历二维数组 sum，它代表了 [小时][航空公司] 的计数值
        for (int hour = 0; hour < sum.length; hour++) {
            for (int camp_idx = 0; camp_idx < list_camp.size(); camp_idx++) {
                int count = sum[hour][camp_idx];
                if (count > 0) { // 只插入有计数的记录，避免无效数据
                    String airline = list_camp.get(camp_idx);
                    // [注意] 这里是字符串拼接来构造HQL，在简单场景下可行。
                    // 在有用户输入的复杂场景下，有SQL注入风险。
                    String insertSql = "INSERT INTO TABLE " + tableName + " VALUES (" +
                            hour + ", '" + airline + "', " + count + ")";

                    stmt.execute(insertSql);
                }
            }
        }
    }

    /** 关闭所有资源，释放连接 */
    public void close() {
        try {
            if (stmt != null) stmt.close();
            if (conn != null) conn.close();
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }
}
```

#### **`Sum_Bolt.java` 精讲**

```java
// Linter提示的package问题，是因为文件物理路径和package声明不一致，在IDE里调整一下目录结构即可，不影响逻辑。
public class Sum_Bolt extends BaseRichBolt { // 继承Storm的Bolt基类
    // --- Bolt的成员变量，用于在内存中维持状态 ---
    private List<String> list_camp; // 动态列表，存储所有出现过的航空公司代码，用于映射索引
    private int[][] sum; // 核心状态：一个二维数组，sum[小时][航司索引] = 计数值

    /** prepare方法: Bolt的初始化方法，在Bolt启动时只调用一次 */
    @Override
    public void prepare(Map stormConf, TopologyContext context, OutputCollector collector) {
        this.list_camp = new ArrayList<>();
        // 初始化计数矩阵，假设最多24小时，最多50个不同的航空公司
        this.sum = new int[24][50];
    }

    /** execute方法: Bolt的核心处理逻辑，每流入一条数据(Tuple)，此方法就被调用一次 */
    @Override
    public void execute(Tuple input) {
        // 从输入的Tuple中，根据字段名"word"获取数据
        String str = input.getStringByField("word"); // 假设数据格式是 "19 CA CA"

        if (!"Null".equals(str)) { // 过滤无效数据
            String[] data = str.split(" ");
            int time = Integer.parseInt(data[0]); // 解析出小时
            
            for (int i = 1; i < data.length; i++) { // 遍历这行里所有的航司代码
                String airline = data[i];
                int camp_c;

                // 动态维护航空公司列表
                if (!list_camp.contains(airline)) {
                    list_camp.add(airline); // 如果是新航司，添加到列表中
                }
                camp_c = list_camp.indexOf(airline); // 获取该航司在列表中的索引

                // 根据小时和航司索引，在计数矩阵的对应位置累加1
                sum[time][camp_c]++;
            }
        }
    }

    /** cleanup方法: 在拓扑被关闭时调用一次。是持久化最终结果的最佳时机 */
    @Override
    public void cleanup() {
        HiveTools hiveTools = null; // 声明工具类对象
        String tableName = "booking_summary";

        try {
            // 1. 实例化Hive工具，这会建立JDBC连接
            hiveTools = new HiveTools();
            // 2. 调用工具方法，创建Hive表
            hiveTools.createSummaryTable(tableName);
            // 3. [关键] 调用工具方法，将Bolt内存中的两个状态变量（list_camp 和 sum）传递过去，写入Hive
            hiveTools.storeToHive(tableName, this.list_camp, this.sum);
        } catch (SQLException e) {
            e.printStackTrace();
        } finally {
            // 4. 无论成功失败，都确保关闭Hive连接
            if (hiveTools != null) {
                hiveTools.close();
            }
        }
    }

    @Override
    public void declareOutputFields(OutputFieldsDeclarer declarer) {
        // 这个Bolt是数据流的终点，不向下一级发射任何数据，所以这里为空。
    }
}
