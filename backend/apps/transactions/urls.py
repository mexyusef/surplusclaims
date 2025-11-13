"""
Transaction URLs for SurplusClaims Investment Platform
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'transactions', views.TransactionViewSet, basename='transaction')
router.register(r'categories', views.TransactionCategoryViewSet, basename='transaction-category')
router.register(r'payment-methods', views.PaymentMethodViewSet, basename='payment-method')

urlpatterns = [
    # Transaction management
    path('summary/', views.transaction_summary, name='transaction-summary'),
    path('analytics/', views.transaction_analytics, name='transaction-analytics'),
    path('dashboard/', views.TransactionDashboardView.as_view(), name='transaction-dashboard'),
    path('deposit/', views.create_deposit, name='create-deposit'),
    path('withdrawal/', views.create_withdrawal, name='create-withdrawal'),

    # Include router URLs
    path('', include(router.urls)),
]