import os
import re

# --- 配置区 ---
# 你的原始聚合结果文件所在的目录
SOURCE_DIR = "聚合结果" 
# 处理后用于上传到HDFS的数据文件的保存路径
OUTPUT_FILE = "聚合结果/flight_summary_for_hive.tsv"
# -----------------

def parse_summary_file(filepath):
    """解析单个 booking_summary_xxx.txt 文件"""
    records = []
    current_hour_range = None
    
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            # 匹配小时范围，例如 '16-17'
            hour_match = re.match(r'^(\d{2}-\d{2})$', line)
            if hour_match:
                current_hour_range = hour_match.group(1)
                continue
            
            # 匹配航空公司和计数值，例如 'CA : 1281'
            count_match = re.match(r'^([A-Z]{2})\s*:\s*(\d+)$', line)
            if count_match and current_hour_range:
                airline = count_match.group(1)
                count = count_match.group(2)
                # 生成一条记录：小时范围，航空公司，成功预订数，并用制表符分隔
                records.append(f"{current_hour_range}\t{airline}\t{count}\n")
                
    return records

def main():
    """主函数，处理目录下所有文件并生成最终的tsv文件"""
    all_records = []
    
    if not os.path.exists(SOURCE_DIR):
        print(f"错误：源目录 '{SOURCE_DIR}' 不存在。请检查路径。")
        return

    print(f"开始处理目录 '{SOURCE_DIR}' 下的聚合文件...")
    
    # 遍历目录下的所有 .txt 文件
    for filename in os.listdir(SOURCE_DIR):
        if filename.startswith("booking_summary") and filename.endswith(".txt"):
            filepath = os.path.join(SOURCE_DIR, filename)
            print(f"  正在解析文件: {filename}")
            all_records.extend(parse_summary_file(filepath))
            
    # 创建输出目录（如果不存在）
    output_dir = os.path.dirname(OUTPUT_FILE)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    # 将所有记录写入到输出文件
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.writelines(all_records)
        
    print(f"\n数据预处理完成！结果已保存到: '{OUTPUT_FILE}'")
    print(f"共处理了 {len(all_records)} 条记录。")

if __name__ == "__main__":
    main()