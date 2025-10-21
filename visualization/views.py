from django.shortcuts import render, redirect
from .models import Airline, DailyFlightSummary, ParsedLog
from django.db.models import Sum, Count, Avg, Max, Min
from django.db.models import Case, When, Q
import json
from django.core.paginator import Paginator
from django.urls import reverse

def data_statistics(request):
    """
    数据统计页面。
    总航班数来自 DailyFlightSummary。
    航空公司总数来自 Airline。
    图表数据也来自 DailyFlightSummary。
    """
    # --- 聚合数量信息 ---
    airline_fields = [f.name for f in DailyFlightSummary._meta.get_fields() if f.name not in ['id', 'summary_date', 'time']]
    
    # 计算总航班数 - 分别计算每个航司的航班数然后相加
    total_flights = 0
    for field in airline_fields:
        field_total = DailyFlightSummary.objects.aggregate(total=Sum(field))['total'] or 0
        total_flights += field_total
    airline_count = Airline.objects.count()
    date_count = DailyFlightSummary.objects.values_list('summary_date', flat=True).distinct().count()

    # --- 为图表准备数据 ---
    flights_per_airline = {}
    for field in airline_fields:
        total = DailyFlightSummary.objects.aggregate(total=Sum(field))['total'] or 0
        flights_per_airline[field.upper()] = total
    
    sorted_airlines = sorted(flights_per_airline.items(), key=lambda x: x[1], reverse=True)

    top_10_airlines = sorted_airlines[:10]
    other_airlines_flights = sum(item[1] for item in sorted_airlines[10:])
    
    pie_chart_labels = [item[0] for item in top_10_airlines]
    pie_chart_data = [item[1] for item in top_10_airlines]
    if other_airlines_flights > 0:
        pie_chart_labels.append('其它')
        pie_chart_data.append(other_airlines_flights)

    # 按小时计算总航班数 - 分别计算每个航司的航班数然后相加
    hourly_trends = {}
    for hour in range(24):
        hour_total = 0
        for field in airline_fields:
            field_total = DailyFlightSummary.objects.filter(time=hour).aggregate(total=Sum(field))['total'] or 0
            hour_total += field_total
        hourly_trends[hour] = hour_total
    line_chart_labels = [f"{h:02d}:00" for h in range(24)]
    line_chart_data = [hourly_trends.get(h, 0) for h in range(24)]

    chart_data = {
        'bar_chart_labels': [item[0] for item in sorted_airlines],
        'bar_chart_data': [item[1] for item in sorted_airlines],
        'pie_chart_labels': pie_chart_labels,
        'pie_chart_data': pie_chart_data,
        'line_chart_labels': line_chart_labels,
        'line_chart_data': line_chart_data
    }

    # 准备一个包含链接的航空公司列表，用于表格
    flights_per_airline_with_links = [
        (code, value, request.build_absolute_uri(reverse('airline_detail', args=[code])))
        for code, value in sorted_airlines
    ]

    context = {
        'total_flights': total_flights,
        'airline_count': airline_count,
        'date_count': date_count,
        'flights_per_airline': flights_per_airline_with_links, # 使用带链接的版本
        'chart_data_json': json.dumps(chart_data),
    }
    return render(request, 'visualization/data_statistics.html', context)

def data_analysis(request):
    """
    高级统计分析页面。
    计算 DailyFlightSummary 表中每家航司记录的平均值、最大值和（非零）最小值。
    增加了按小时范围筛选的功能。
    """
    # 获取并验证小时范围
    start_hour = request.GET.get('start_hour', '0')
    end_hour = request.GET.get('end_hour', '23')
    
    try:
        start_hour = int(start_hour)
        end_hour = int(end_hour)
        if not (0 <= start_hour <= 23 and 0 <= end_hour <= 23 and start_hour <= end_hour):
            raise ValueError()
    except (ValueError, TypeError):
        start_hour = 0
        end_hour = 23

    # 基于小时范围筛选查询集
    queryset = DailyFlightSummary.objects.filter(time__gte=start_hour, time__lte=end_hour).order_by('-summary_date', '-time')

    # 为表格分页
    paginator = Paginator(queryset, 10) # 每页显示10条
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    airline_fields = [f.name for f in DailyFlightSummary._meta.get_fields() if f.name not in ['id', 'summary_date', 'time']]
    
    # 构建聚合查询
    aggregations = {}
    for field in airline_fields:
        # 使用 Case 和 When 可以在计算最小值时忽略0
        aggregations[f'avg_{field}'] = Avg(field)
        aggregations[f'max_{field}'] = Max(field)
        aggregations[f'min_{field}'] = Min(Case(
            When(**{f'{field}__gt': 0}, then=f'{field}'),
            default=None
        ))

    # 执行一次数据库查询获取所有结果
    results = queryset.aggregate(**aggregations) if queryset.exists() else {}

    # 将结果组织成更适合模板渲染的结构
    stats_by_airline = {}
    for field in airline_fields:
        stats_by_airline[field.upper()] = {
            'avg': results.get(f'avg_{field}'),
            'max': results.get(f'max_{field}'),
            'min': results.get(f'min_{field}'),
        }
    
    # 分成三组，方便模板循环
    avg_stats = {code: data['avg'] for code, data in stats_by_airline.items()}
    max_stats = {code: data['max'] for code, data in stats_by_airline.items()}
    min_stats = {code: data['min'] for code, data in stats_by_airline.items()}

    context = {
        'avg_stats': avg_stats,
        'max_stats': max_stats,
        'min_stats': min_stats,
        'start_hour': start_hour,
        'end_hour': end_hour,
        'page_obj': page_obj,
        'airline_fields': airline_fields,
    }
    return render(request, 'visualization/data_analysis.html', context)

def airline_detail(request, airline_code):
    """
    航司详情页。
    展示特定航司的详细统计、小时趋势和原始日志。
    """
    airline_code_lower = airline_code.lower()

    # 1. 关键指标
    # 计算市场份额
    airline_fields = [f.name for f in DailyFlightSummary._meta.get_fields() if f.name not in ['id', 'summary_date', 'time']]
    
    # 计算总航班数
    total_flights = 0
    for field in airline_fields:
        field_total = DailyFlightSummary.objects.aggregate(total=Sum(field))['total'] or 0
        total_flights += field_total
    total_flights = max(total_flights, 1)  # 避免除以0

    airline_flights = 0
    if airline_code_lower in airline_fields:
        airline_flights_agg = DailyFlightSummary.objects.aggregate(total=Sum(airline_code_lower))
        airline_flights = airline_flights_agg.get('total', 0)
    
    market_share = (airline_flights / total_flights) * 100 if total_flights > 0 else 0

    # 2. 小时趋势图
    hourly_trends = {}
    if airline_code_lower in airline_fields:
        hourly_trends_agg = DailyFlightSummary.objects.values('time').annotate(
            total_flights_per_hour=Sum(airline_code_lower)
        ).order_by('time')
        hourly_trends = {item['time']: item['total_flights_per_hour'] for item in hourly_trends_agg}

    line_chart_labels = [f"{h:02d}:00" for h in range(24)]
    line_chart_data = [hourly_trends.get(h, 0) for h in range(24)]
    chart_data_json = json.dumps({
        'labels': line_chart_labels,
        'data': line_chart_data,
    })

    # 3. 原始日志分页
    logs_list = ParsedLog.objects.filter(airline_code__iexact=airline_code).order_by('-id')
    paginator = Paginator(logs_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'airline_code': airline_code,
        'airline_flights': airline_flights,
        'market_share': market_share,
        'chart_data_json': chart_data_json,
        'page_obj': page_obj,
    }

    return render(request, 'visualization/airline_detail.html', context)

def data_query(request):
    """
    数据查询页面，允许按航空公司代码筛选原始日志。
    """
    logs_list = ParsedLog.objects.all()
    airline_code = request.GET.get('airline_code', '')

    if airline_code:
        logs_list = logs_list.filter(airline_code__icontains=airline_code)

    paginator = Paginator(logs_list, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'airline_code': airline_code,
    }
    return render(request, 'visualization/data_query.html', context)

def data_sorting(request):
    """
    数据排序页面，允许按ID和航空公司代码排序。
    """
    sort_by = request.GET.get('sort_by', '-id')
    valid_sort_fields = ['id', '-id', 'airline_code', '-airline_code']
    
    if sort_by not in valid_sort_fields:
        sort_by = '-id'

    logs_list = ParsedLog.objects.all().order_by(sort_by)

    paginator = Paginator(logs_list, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'current_sort': sort_by,
    }
    return render(request, 'visualization/data_sorting.html', context)

def home_redirect(request):
    """
    重定向到主统计页面。
    """
    return redirect('data_statistics')

def calendar_heatmap(request):
    """
    日历热力图页面。
    按天聚合所有航空公司的航班总数。
    """
    airline_fields = [f.name for f in DailyFlightSummary._meta.get_fields() if f.name not in ['id', 'summary_date', 'time']]
    
    # 按日期分组，并计算每天所有航班的总和
    daily_totals_agg = DailyFlightSummary.objects.values('summary_date').annotate(
        daily_total=sum(Sum(field) for field in airline_fields)
    ).order_by('summary_date')

    # 格式化为 ECharts 需要的 [date, value] 格式
    chart_data = [
        [item['summary_date'].strftime('%Y-%m-%d'), item['daily_total']]
        for item in daily_totals_agg
    ]

    # 确定年份范围和数据最大值，用于 ECharts 配置
    years = sorted(list(set(item['summary_date'].year for item in daily_totals_agg)))
    max_value = max(item[1] for item in chart_data) if chart_data else 0

    context = {
        'chart_data_json': json.dumps(chart_data),
        'years': years,
        'max_value': max_value,
    }
    return render(request, 'visualization/calendar_heatmap.html', context)
