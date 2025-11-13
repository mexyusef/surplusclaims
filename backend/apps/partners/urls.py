"""
Partner management URLs for SurplusClaims Investment Platform
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'partners', views.PartnerViewSet, basename='partner')
router.register(r'commissions', views.PartnerCommissionViewSet, basename='partner-commission')
router.register(r'programs', views.PartnerProgramViewSet, basename='partner-program')

urlpatterns = [
    # Partner actions
    path('summary/', views.partner_summary, name='partner-summary'),
    path('register/', views.register_partner, name='register-partner'),
    path('analytics/', views.partner_analytics, name='partner-analytics'),
    path('dashboard/', views.PartnerDashboardView.as_view(), name='partner-dashboard'),
    path('create-referral/', views.create_referral, name='create-referral'),

    # Include router URLs
    path('', include(router.urls)),
]