import logging
from django.core.management.base import BaseCommand
from django.db import connection

# 配置日志记录
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

class Command(BaseCommand):
    help = 'Inspects the columns of a specified database table and prints them.'

    def add_arguments(self, parser):
        parser.add_argument('table_name', type=str, help='The name of the table to inspect.')

    def handle(self, *args, **options):
        table_name = options['table_name']
        self.stdout.write(f"Inspecting table: '{table_name}'...")
        
        try:
            with connection.cursor() as cursor:
                # 这条查询会从 information_schema 中获取指定表的所有列名
                # 这是所有兼容 MySQL 的数据库（包括 AliSQL）的标准方法
                cursor.execute("""
                    SELECT COLUMN_NAME 
                    FROM INFORMATION_SCHEMA.COLUMNS 
                    WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s
                """, [table_name])
                
                columns = [row[0] for row in cursor.fetchall()]
                
                if not columns:
                    self.stdout.write(self.style.WARNING(f"Table '{table_name}' not found or has no columns."))
                    return

                self.stdout.write(self.style.SUCCESS(f"Columns in '{table_name}':"))
                for column_name in columns:
                    self.stdout.write(f"- {column_name}")

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"An error occurred: {e}")) 