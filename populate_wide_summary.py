import os
import django
import re
from datetime import datetime
from tqdm import tqdm

# --- Django 环境设置 ---
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'BD_lab4.settings')
django.setup()

from visualization.models import DailyFlightSummary

# --- 配置 ---
DATA_DIR = '聚合结果'

def populate_wide_data():
    """
    读取聚合数据文件，并以宽表形式填充到数据库中。
    """
    print("--- 开始宽表数据填充过程 ---")

    # 步骤 1: 检查数据目录
    print(f"\n1. 从 '{DATA_DIR}' 目录读取文件...")
    try:
        summary_files = [f for f in os.listdir(DATA_DIR) if f.startswith('booking_summary_') and f.endswith('.txt')]
        if not summary_files:
            print(f"错误: 在 '{DATA_DIR}' 目录中没有找到'booking_summary_*.txt' 文件。请检查路径。")
            return
    except FileNotFoundError:
        print(f"错误: 找不到目录 '{DATA_DIR}'。请确保该目录存在于项目根目录下。")
        return

    # 正则表达式，用于从文件名中提取日期
    date_re = re.compile(r'booking_summary_(\d{8})_')

    # 步骤 2: 逐文件解析并存入数据库
    for filename in tqdm(summary_files, desc="处理文件"):
        match = date_re.search(filename)
        if not match:
            print(f"警告: 无法从文件名 '{filename}' 中提取日期，已跳过。")
            continue

        summary_date_str = match.group(1)
        summary_date = datetime.strptime(summary_date_str, '%Y%m%d').date()
        
        file_path = os.path.join(DATA_DIR, filename)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        hourly_data_map = {} # {1: {'ca': 10, 'cx': 5}, 2: {...}}

        current_hour = None
        for line in lines:
            line = line.strip()
            if not line or '---' in line:
                continue

            # 检查是否是小时范围行, e.g., "16-17"
            hour_match = re.match(r'^(\d{2})-\d{2}$', line)
            if hour_match:
                current_hour = int(hour_match.group(1))
                if current_hour not in hourly_data_map:
                    hourly_data_map[current_hour] = {}
                continue
            
            # 如果是数据行, e.g., "CA : 1281"
            if ':' in line and current_hour is not None:
                try:
                    parts = line.split(':')
                    airline_code = parts[0].strip().lower() # 转为小写以匹配模型字段名
                    flight_count = int(parts[1].strip())
                    hourly_data_map[current_hour][airline_code] = flight_count
                except (ValueError, IndexError):
                    print(f"警告: 无法解析行 '{line}' 于文件 '{filename}'，已跳过。")

        # 步骤 3: 将解析出的数据写入数据库
        if not hourly_data_map:
            print(f"警告: 文件 '{filename}' 中未找到可解析的数据。")
            continue

        for hour, counts in hourly_data_map.items():
            # 使用 update_or_create 来避免重复记录
            DailyFlightSummary.objects.update_or_create(
                summary_date=summary_date,
                time=hour,
                defaults=counts
            )
            
    print("\n--- 宽表数据填充过程完成 ---")

if __name__ == '__main__':
    populate_wide_data() 