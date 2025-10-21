from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_redirect, name='home_redirect'),
    path('statistics/', views.data_statistics, name='data_statistics'),
    path('query/', views.data_query, name='data_query'),
    path('sorting/', views.data_sorting, name='data_sorting'),
    path('analysis/', views.data_analysis, name='data_analysis'),
    path('airline/<str:airline_code>/', views.airline_detail, name='airline_detail'),
    path('heatmap/', views.calendar_heatmap, name='calendar_heatmap'),
] 