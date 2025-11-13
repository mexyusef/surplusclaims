"""
Analytics URLs for SurplusClaims Investment Platform
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

urlpatterns = [
    # Analytics endpoints
    path('overview/', views.platform_overview, name='platform-overview'),
    path('investments/', views.investment_analytics, name='investment-analytics'),
    path('transactions/', views.transaction_analytics, name='transaction-analytics'),
    path('users/', views.user_analytics, name='user-analytics'),
    path('revenue/', views.revenue_analytics, name='revenue-analytics'),
    path('dashboard/', views.DashboardAnalyticsView.as_view(), name='dashboard-analytics'),
]