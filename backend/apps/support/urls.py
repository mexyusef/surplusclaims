"""
Support system URLs for SurplusClaims Investment Platform
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'tickets', views.SupportTicketViewSet, basename='support-ticket')
router.register(r'faqs', views.FAQViewSet, basename='faq')
router.register(r'knowledge-base', views.KnowledgeBaseViewSet, basename='knowledge-base')
router.register(r'categories', views.SupportCategoryViewSet, basename='support-category')

urlpatterns = [
    # Support actions
    path('summary/', views.support_summary, name='support-summary'),
    path('search/', views.search_support, name='search-support'),
    path('dashboard/', views.SupportDashboardView.as_view(), name='support-dashboard'),
    path('create-ticket/', views.create_ticket, name='create-ticket'),
    path('submit-feedback/', views.submit_feedback, name='submit-feedback'),

    # Include router URLs
    path('', include(router.urls)),
]