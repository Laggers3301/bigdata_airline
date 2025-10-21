import org.apache.storm.task.OutputCollector;
import org.apache.storm.task.TopologyContext;
import org.apache.storm.topology.OutputFieldsDeclarer;
import org.apache.storm.topology.base.BaseRichBolt;
import org.apache.storm.tuple.Tuple;

import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

public class Sum_Bolt extends BaseRichBolt {
    // 用来存储航空公司代码的列表，它的顺序决定了二维数组的列索引
    private List<String> list_camp;
    // 二维数组，存储[小时][航空公司]的计数值。假设最多24小时。
    private int[][] sum;

    @Override
    public void prepare(Map stormConf, TopologyContext context, OutputCollector collector) {
        this.list_camp = new ArrayList<>();
        // 假设最多有24个时间段 (0-23小时) 和最多50个航空公司
        this.sum = new int[24][50];
    }

    @Override
    public void execute(Tuple input) {
        String str = input.getStringByField("word");

        // 如果不是Null数据（即有效数据）
        if (!"Null".equals(str)) {
            String[] data = str.split(" "); // e.g., "19 CA CA"
            int time = Integer.parseInt(data[0]); // 获取小时

            // 遍历该行中出现的所有航空公司代码
            for (int i = 1; i < data.length; i++) {
                String airline = data[i];
                int camp_c; // 航空公司在列表中的索引

                // 如果该航空公司是第一次出现，则添加到列表中
                if (!list_camp.contains(airline)) {
                    list_camp.add(airline);
                }
                // 获取其索引
                camp_c = list_camp.indexOf(airline);

                // 在对应的小时和航空公司索引处，计数值加1
                if (time >= 0 && time < 24 && camp_c >= 0 && camp_c < 50) {
                    sum[time][camp_c]++;
                }
            }
        }
    }

    /**
     * 在拓扑关闭时被调用，这是将最终结果写入持久化存储的理想位置。
     */
    @Override
    public void cleanup() {
        HiveTools hiveTools = null;
        String tableName = "booking_summary"; // 定义Hive表名

        try {
            // 实例化Hive工具类，建立JDBC连接
            hiveTools = new HiveTools();
            // 创建用于存储结果的Hive表
            hiveTools.createSummaryTable(tableName);
            // 将聚合的sum数组和航空公司列表写入Hive
            hiveTools.storeToHive(tableName, this.list_camp, this.sum);

            // 可选：写入后查询一次以验证
            hiveTools.selectAll(tableName);

        } catch (SQLException e) {
            System.err.println("在Bolt cleanup期间操作Hive失败。");
            e.printStackTrace();
        } finally {
            // 确保关闭连接
            if (hiveTools != null) {
                hiveTools.close();
            }
        }
    }

    @Override
    public void declareOutputFields(OutputFieldsDeclarer declarer) {
        // Bolt是数据流的终点，不发射任何数据
    }
}