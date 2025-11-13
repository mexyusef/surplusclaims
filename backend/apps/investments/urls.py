"""
Investment URLs for SurplusClaims Investment Platform
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'strategies', views.InvestmentStrategyViewSet, basename='investment-strategy')
router.register(r'investments', views.InvestmentViewSet, basename='investment')

urlpatterns = [
    # Investment management
    path('investments/<uuid:pk>/returns/', views.InvestmentReturnView.as_view(), name='investment-returns'),
    path('investments/<uuid:investment_id>/returns/', views.InvestmentReturnView.as_view(), name='investment-returns-by-id'),
    path('summary/', views.investment_summary, name='investment-summary'),
    path('performance/', views.investment_performance, name='investment-performance'),
    path('dashboard/', views.InvestmentDashboardView.as_view(), name='investment-dashboard'),

    # Include router URLs
    path('', include(router.urls)),
]