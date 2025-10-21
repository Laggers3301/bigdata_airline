# 导入所需的Python模块
import random  # 用于生成随机数
from django.core.management.base import BaseCommand  # Django自定义命令基类
from faker import Faker  # 用于生成假数据
from visualization.models import Airline, FlightBooking  # 从应用中导入模型
from django.utils import timezone  # Django时区工具
import datetime  # 处理日期和时间
import os  # 操作系统相关功能
from django.conf import settings  # Django设置
from tqdm import tqdm  # 进度条显示

# 定义自定义Django管理命令类
class Command(BaseCommand):
    # 命令的帮助文本
    help = 'Populates the database with real flight data from data.txt, with progress bar.'

    # 命令的主要处理方法
    def handle(self, *args, **kwargs):
        # 输出开始信息
        self.stdout.write('Starting data population from data.txt...')
        
        # 初始化Faker实例用于生成假数据
        fake = Faker()
        
        # 构建data.txt文件的完整路径
        file_path = os.path.join(settings.BASE_DIR, 'data.txt')
        # 检查文件是否存在
        if not os.path.exists(file_path):
            # 如果文件不存在，输出错误信息并返回
            self.stdout.write(self.style.ERROR(f'data.txt not found at: {file_path}'))
            return

        # 清除现有数据
        self.stdout.write('Clearing old data...')
        # 删除所有FlightBooking记录
        FlightBooking.objects.all().delete()
        # 删除所有Airline记录
        Airline.objects.all().delete()
        # 输出成功信息
        self.stdout.write(self.style.SUCCESS('Successfully cleared old data.'))

        # 初始化航空公司缓存字典
        airlines_cache = {}
        # 初始化待创建的预订列表
        bookings_to_create = []
        
        # 计算文件总行数用于进度条显示
        self.stdout.write('Counting lines in data.txt for progress bar...')
        # 打开文件并计算行数
        total_lines = sum(1 for line in open(file_path, 'r', encoding='utf-8', errors='ignore'))
        
        # 开始读取和解析文件
        self.stdout.write('Reading and parsing data.txt...')
        # 打开文件进行读取
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            # 使用tqdm显示进度条，逐行处理文件
            for line in tqdm(f, total=total_lines, desc="Parsing data.txt", unit="line"):
                # 去除行首尾空白并分割为列表
                parts = line.strip().split(',')
                # 检查行是否有效(至少有9部分且第二部分是'ITARES')
                if len(parts) >= 9 and parts[1] == 'ITARES':
                    try:
                        # 提取日期和时间字符串
                        date_str = parts[2]
                        time_str = parts[4]
                        
                        # 处理时间字符串中的冒号问题
                        if ':' in time_str[8:]:
                            time_str = time_str[:8] + '.' + time_str[9:]

                        # 组合日期时间字符串
                        dt_str = f"{date_str} {time_str}"
                        # 将字符串解析为datetime对象(无时区)
                        booking_time_naive = datetime.datetime.strptime(dt_str, '%Y%m%d %H:%M:%S.%f')
                        # 将datetime对象转换为有时区的datetime对象
                        booking_time_aware = timezone.make_aware(booking_time_naive)

                        # 处理成功记录部分
                        success_records = parts[8].split(';')
                        for record in success_records:
                            # 只处理包含':success'的记录
                            if ':success' in record:
                                # 提取航空公司代码
                                airline_code = record.split(':')[0].strip()
                                # 跳过空代码
                                if not airline_code:
                                    continue
                                
                                # 检查航空公司是否已在缓存中
                                if airline_code not in airlines_cache:
                                    # 如果不在缓存中，则获取或创建航空公司
                                    airline, created = Airline.objects.get_or_create(name=airline_code)
                                    # 将航空公司添加到缓存
                                    airlines_cache[airline_code] = airline
                                # 从缓存中获取航空公司
                                airline = airlines_cache[airline_code]

                                # 创建FlightBooking实例并添加到待创建列表
                                bookings_to_create.append(FlightBooking(
                                    airline=airline,  # 航空公司
                                    booking_time=booking_time_aware,  # 预订时间(有时区)
                                    passenger_name=fake.name(),  # 随机乘客姓名
                                    seat_number=f'{random.randint(1, 40)}{random.choice("ABCDEF")}',  # 随机座位号
                                    price=round(random.uniform(100.00, 2000.00), 2),  # 随机价格
                                    flight_class=random.choice(['economy', 'business', 'first']),  # 随机舱位等级
                                    origin_city=fake.city(),  # 随机出发城市
                                    destination_city=fake.city(),  # 随机目的地城市
                                    booking_reference=fake.bothify(text='??##??##')  # 随机预订参考号
                                ))
                    # 忽略解析错误
                    except (ValueError, IndexError):
                        continue
        
        # 输出找到的有效预订记录数
        self.stdout.write(f'Found {len(bookings_to_create)} valid booking records.')
        # 开始批量插入数据库
        self.stdout.write('Starting bulk insert into database (this may take a while)...')
        
        # 批量创建记录，使用进度条显示
        batch_size = 5000  # 每批处理5000条记录
        for i in tqdm(range(0, len(bookings_to_create), batch_size), desc="Inserting into DB", unit="batch"):
            # 获取当前批次
            batch = bookings_to_create[i:i+batch_size]
            # 批量创建记录
            FlightBooking.objects.bulk_create(batch)
        
        # 输出成功信息，显示创建的记录总数
        self.stdout.write(self.style.SUCCESS(f'Successfully created {FlightBooking.objects.count()} flight bookings.'))
        # 数据填充完成
        self.stdout.write(self.style.SUCCESS('Data population complete.'))