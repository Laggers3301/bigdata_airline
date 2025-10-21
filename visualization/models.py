from django.db import models

class Airline(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return f"{self.name} ({self.code})"

class HourlyFlightSummary(models.Model):
    airline = models.ForeignKey(Airline, on_delete=models.CASCADE, related_name='hourly_summaries')
    summary_date = models.DateField()
    hour_start = models.IntegerField()  # e.g., 16 for "16-17"
    flight_count = models.IntegerField()

    class Meta:
        unique_together = ('airline', 'summary_date', 'hour_start')
        ordering = ['summary_date', 'hour_start', 'airline']

    def __str__(self):
        return f"{self.summary_date} {self.hour_start:02d}:00 - {self.airline.code}: {self.flight_count}"

class DailyFlightSummary(models.Model):
    """
    以宽表形式存储每日每小时的航班聚合数据。
    """
    summary_date = models.DateField(help_text="数据所属日期")
    time = models.IntegerField(help_text="小时 (0-23)")
    ca = models.IntegerField(default=0, help_text="中国国际航空")
    cx = models.IntegerField(default=0, help_text="国泰航空")
    ae = models.IntegerField(default=0, help_text="华信航空")
    hx = models.IntegerField(default=0, help_text="香港航空")
    b7 = models.IntegerField(default=0, help_text="立荣航空")
    ci = models.IntegerField(default=0, help_text="中华航空")
    hu = models.IntegerField(default=0, help_text="海南航空")
    gs = models.IntegerField(default=0, help_text="天津航空")
    mu = models.IntegerField(default=0, help_text="中国东方航空")
    cz = models.IntegerField(default=0, help_text="中国南方航空")
    tg = models.IntegerField(default=0, help_text="泰国国际航空")

    class Meta:
        # 确保每个日期的每个小时只有一条记录
        unique_together = ('summary_date', 'time')
        ordering = ['summary_date', 'time']
        verbose_name = "每日航班小时聚合"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"Summary for {self.summary_date} at {self.time}:00"

class ParsedLog(models.Model):
    """
    对应于由 logdb.sql 创建的 parsed_logs 表。
    这是一个非托管模型，其列名通过 'inspect_table' 命令从数据库直接获取。
    """
    id = models.IntegerField(primary_key=True)
    group_id = models.CharField(max_length=100)
    log_date = models.CharField(max_length=8)
    log_hour = models.CharField(max_length=2)
    log_time = models.CharField(max_length=12)
    airline_code = models.CharField(max_length=10)

    class Meta:
        managed = False
        db_table = 'parsed_logs'
        verbose_name = "原始日志记录"
        verbose_name_plural = verbose_name
        ordering = ['-id']

    def __str__(self):
        return f"Log ID: {self.id} - Airline: {self.airline_code}"
