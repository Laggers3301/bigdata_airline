import os
import django
import re
from datetime import datetime
from tqdm import tqdm

# --- Django 环境设置 ---
# 将 'BD_lab4.settings' 替换为您的项目设置模块
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'BD_lab4.settings')
django.setup()

from visualization.models import Airline, HourlyFlightSummary

# --- 配置 ---
# 数据文件所在的目录
DATA_DIR = '聚合结果'

# 航空公司代码到全称的映射
AIRLINE_MAPPING = {
    'CA': '中国国际航空 (Air China)',
    'CX': '国泰航空 (Cathay Pacific)',
    'AE': '华信航空 (Mandarin Airlines)',
    'HX': '香港航空 (Hong Kong Airlines)',
    'B7': '立荣航空 (Uni Air)',
    'CI': '中华航空 (China Airlines)',
    'HU': '海南航空 (Hainan Airlines)',
    'GS': '天津航空 (Tianjin Airlines)',
    'MU': '中国东方航空 (China Eastern Airlines)',
    'CZ': '中国南方航空 (China Southern Airlines)',
    'TG': '泰国国际航空 (Thai Airways)',
}

def populate_data():
    """
    读取聚合数据文件并将其填充到数据库中。
    """
    print("--- 开始数据填充过程 ---")

    # 步骤 1: 确保所有航空公司都已存在于数据库中
    print("1. 检查并创建航空公司记录...")
    for code, name in AIRLINE_MAPPING.items():
        airline, created = Airline.objects.get_or_create(
            code=code,
            defaults={'name': name}
        )
        if created:
            print(f"   - 创建了新的航空公司: {name}")
    print("   航空公司记录准备就绪。")

    # 步骤 2: 读取聚合文件并填充数据
    print(f"\n2. 从 '{DATA_DIR}' 目录读取文件...")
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

    for filename in tqdm(summary_files, desc="处理文件"):
        match = date_re.search(filename)
        if not match:
            print(f"警告: 无法从文件名 '{filename}' 中提取日期，已跳过。")
            continue

        summary_date_str = match.group(1)
        summary_date = datetime.strptime(summary_date_str, '%Y%m%d').date()
        
        file_path = os.path.join(DATA_DIR, filename)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            current_hour = None
            for line in f:
                line = line.strip()
                if not line or '---' in line:
                    continue

                # 检查是否是小时范围行，例如 "16-17"
                if re.match(r'^\d{2}-\d{2}$', line):
                    current_hour = int(line.split('-')[0])
                    continue
                
                # 如果是数据行，例如 "CA : 1281"
                if ':' in line and current_hour is not None:
                    parts = line.split(':')
                    try:
                        airline_code = parts[0].strip()
                        flight_count = int(parts[1].strip())

                        # 获取航空公司对象
                        try:
                            airline = Airline.objects.get(code=airline_code)
                        except Airline.DoesNotExist:
                            print(f"警告: 在数据库中找不到代码为 '{airline_code}' 的航空公司，已跳过此条记录。")
                            continue

                        # 创建或更新数据库记录
                        HourlyFlightSummary.objects.update_or_create(
                            airline=airline,
                            summary_date=summary_date,
                            hour_start=current_hour,
                            defaults={'flight_count': flight_count}
                        )
                    except (ValueError, IndexError):
                        print(f"警告: 无法解析行 '{line}'，已跳过。")

    print("\n--- 数据填充过程完成 ---")

if __name__ == '__main__':
    populate_data() 