"""
Analytics admin configuration for SurplusClaims Investment Platform
"""

from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum, Count
from django.urls import reverse

from .models import (
    PlatformMetrics, UserActivity, InvestmentPerformance,
    FinancialReport, UserAnalytics, ConversionFunnel, A_BTest
)


@admin.register(PlatformMetrics)
class PlatformMetricsAdmin(admin.ModelAdmin):
    """Admin configuration for Platform Metrics"""
    list_display = [
        'date', 'new_users', 'active_users', 'total_users',
        'total_investment_amount', 'total_transactions',
        'platform_revenue', 'total_commissions_paid'
    ]
    list_filter = ['date']
    search_fields = ['date']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-date']

    fieldsets = (
        ('User Metrics', {
            'fields': (
                'new_users', 'active_users', 'verified_users', 'total_users'
            )
        }),
        ('Investment Metrics', {
            'fields': (
                'new_investments', 'active_investments',
                'total_investment_amount', 'daily_investment_volume'
            )
        }),
        ('Transaction Metrics', {
            'fields': (
                'total_transactions', 'successful_transactions',
                'failed_transactions', 'transaction_volume'
            )
        }),
        ('Financial Metrics', {
            'fields': (
                'total_deposits', 'total_withdrawals',
                'net_funds_flow', 'platform_revenue'
            )
        }),
        ('Support Metrics', {
            'fields': (
                'new_support_tickets', 'resolved_tickets',
                'average_response_time', 'customer_satisfaction_score'
            )
        }),
        ('Partner Metrics', {
            'fields': (
                'new_partners', 'active_partners',
                'total_commissions_paid'
            )
        }),
        ('Performance Metrics', {
            'fields': (
                'page_views', 'unique_visitors', 'bounce_rate',
                'average_session_duration'
            )
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    """Admin configuration for User Activity"""
    list_display = [
        'user_email', 'activity_type_display', 'description',
        'page_title', 'ip_address', 'created_at'
    ]
    list_filter = [
        'activity_type', 'created_at'
    ]
    search_fields = [
        'user__email', 'user__first_name', 'user__last_name',
        'description', 'page_url', 'page_title'
    ]
    readonly_fields = ['id', 'created_at']
    ordering = ['-created_at']

    def user_email(self, obj):
        """Display user email with link to user admin"""
        if obj.user:
            return format_html(
                '<a href="/admin/authentication/user/{}/change/">{}</a>',
                obj.user.id, obj.user.email
            )
        return '-'
    user_email.short_description = 'User'
    user_email.admin_order_field = 'user__email'

    def activity_type_display(self, obj):
        """Display activity type with color coding"""
        colors = {
            'login': 'green',
            'logout': 'gray',
            'investment_created': 'blue',
            'deposit': 'purple',
            'withdrawal': 'orange',
            'support_ticket': 'red'
        }
        color = colors.get(obj.activity_type, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_activity_type_display()
        )
    activity_type_display.short_description = 'Activity'

    fieldsets = (
        ('Activity Information', {
            'fields': (
                'user', 'activity_type', 'description'
            )
        }),
        ('Technical Details', {
            'fields': (
                'ip_address', 'user_agent'
            )
        }),
        ('Related Objects', {
            'fields': (
                'investment_id', 'transaction_id', 'support_ticket_id'
            )
        }),
        ('Page Tracking', {
            'fields': (
                'page_url', 'page_title', 'referrer'
            )
        }),
        ('Metadata', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(InvestmentPerformance)
class InvestmentPerformanceAdmin(admin.ModelAdmin):
    """Admin configuration for Investment Performance"""
    list_display = [
        'date', 'package_name', 'total_invested', 'current_value',
        'total_returns', 'return_rate_percentage', 'active_investors',
        'funding_progress'
    ]
    list_filter = ['date']
    search_fields = ['package_name', 'package_id']
    readonly_fields = [
        'id', 'created_at', 'updated_at'
    ]
    ordering = ['-date']

    def return_rate_percentage(self, obj):
        """Display return rate with color coding"""
        rate = float(obj.return_rate * 100) if obj.return_rate else 0
        if rate > 0:
            color = 'green'
        elif rate < 0:
            color = 'red'
        else:
            color = 'gray'
        return format_html(
            '<span style="color: {}">{:.2f}%</span>',
            color, rate
        )
    return_rate_percentage.short_description = 'Return Rate'

    fieldsets = (
        ('Package Information', {
            'fields': (
                'package_id', 'package_name', 'date'
            )
        }),
        ('Performance Metrics', {
            'fields': (
                'total_invested', 'current_value', 'total_returns',
                'return_rate'
            )
        }),
        ('Investor Metrics', {
            'fields': (
                'active_investors', 'new_investors',
                'total_investments'
            )
        }),
        ('Funding Metrics', {
            'fields': (
                'daily_funding', 'daily_withdrawals', 'net_flow'
            )
        }),
        ('Progress Metrics', {
            'fields': (
                'funding_progress', 'days_to_maturity'
            )
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(FinancialReport)
class FinancialReportAdmin(admin.ModelAdmin):
    """Admin configuration for Financial Report"""
    list_display = [
        'title', 'report_type_display', 'period_start', 'period_end',
        'total_revenue', 'net_profit', 'status_display',
        'generated_by', 'created_at'
    ]
    list_filter = [
        'report_type', 'status', 'period_start', 'period_end',
        'created_at'
    ]
    search_fields = [
        'title', 'generated_by__email', 'generated_by__first_name',
        'generated_by__last_name'
    ]
    readonly_fields = [
        'id', 'generated_by', 'created_at', 'generated_at'
    ]
    ordering = ['-created_at']

    def report_type_display(self, obj):
        """Display report type with color coding"""
        colors = {
            'daily': 'blue',
            'weekly': 'green',
            'monthly': 'orange',
            'quarterly': 'purple',
            'yearly': 'darkblue'
        }
        color = colors.get(obj.report_type, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_report_type_display()
        )
    report_type_display.short_description = 'Type'

    def status_display(self, obj):
        """Display status with color coding"""
        colors = {
            'generating': 'orange',
            'completed': 'green',
            'failed': 'red'
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_status_display()
        )
    status_display.short_description = 'Status'

    fieldsets = (
        ('Report Information', {
            'fields': (
                'report_type', 'title', 'period_start', 'period_end'
            )
        }),
        ('Financial Data', {
            'fields': (
                'total_revenue', 'operating_expenses', 'net_profit',
                'gross_profit_margin'
            )
        }),
        ('Investment Data', {
            'fields': (
                'total_investments', 'investment_returns',
                'active_investment_value'
            )
        }),
        ('User Data', {
            'fields': (
                'total_users', 'active_investors',
                'average_investment_per_user'
            )
        }),
        ('Processing', {
            'fields': (
                'status', 'file_path', 'file_size', 'generated_by',
                'generated_at'
            )
        }),
        ('Metadata', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(ConversionFunnel)
class ConversionFunnelAdmin(admin.ModelAdmin):
    """Admin configuration for Conversion Funnel"""
    list_display = [
        'date', 'funnel_stage_display', 'users_entered',
        'users_converted', 'conversion_rate_percentage',
        'drop_off_rate_percentage'
    ]
    list_filter = [
        'funnel_stage', 'date'
    ]
    search_fields = ['funnel_stage']
    readonly_fields = [
        'id', 'created_at', 'updated_at'
    ]
    ordering = ['-date', 'funnel_stage']

    def funnel_stage_display(self, obj):
        """Display funnel stage with color coding"""
        colors = {
            'landing': 'blue',
            'registration': 'green',
            'verification': 'orange',
            'profile_complete': 'purple',
            'wallet_funded': 'darkgreen',
            'first_investment': 'gold',
            'return_investor': 'darkblue'
        }
        color = colors.get(obj.funnel_stage, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_funnel_stage_display()
        )
    funnel_stage_display.short_description = 'Stage'

    def conversion_rate_percentage(self, obj):
        """Display conversion rate"""
        rate = float(obj.conversion_rate * 100) if obj.conversion_rate else 0
        return format_html(
            '<span style="color: green; font-weight: bold;">{:.2f}%</span>',
            rate
        )
    conversion_rate_percentage.short_description = 'Conversion Rate'

    def drop_off_rate_percentage(self, obj):
        """Display drop-off rate"""
        rate = float(obj.drop_off_rate * 100) if obj.drop_off_rate else 0
        return format_html(
            '<span style="color: red; font-weight: bold;">{:.2f}%</span>',
            rate
        )
    drop_off_rate_percentage.short_description = 'Drop-off Rate'

    fieldsets = (
        ('Funnel Information', {
            'fields': (
                'date', 'funnel_stage'
            )
        }),
        ('Metrics', {
            'fields': (
                'users_entered', 'users_converted',
                'conversion_rate', 'average_time_to_convert'
            )
        }),
        ('Additional Metrics', {
            'fields': (
                'drop_off_rate', 'abandoned_sessions'
            )
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(A_BTest)
class A_BTestAdmin(admin.ModelAdmin):
    """Admin configuration for A/B Test"""
    list_display = [
        'name', 'status_display', 'test_element',
        'total_visitors', 'get_variant_a_conversion_rate_display',
        'get_variant_b_conversion_rate_display',
        'get_statistical_significance_display', 'created_at'
    ]

    def get_variant_a_conversion_rate_display(self, obj):
        """Display variant A conversion rate"""
        return float(obj.variant_a_conversion_rate)

    def get_variant_b_conversion_rate_display(self, obj):
        """Display variant B conversion rate"""
        return float(obj.variant_b_conversion_rate)

    def get_statistical_significance_display(self, obj):
        """Display statistical significance"""
        return float(obj.statistical_significance * 100) if obj.statistical_significance else 0
    list_filter = [
        'status', 'created_at', 'started_at', 'completed_at'
    ]
    search_fields = [
        'name', 'description', 'test_url', 'test_element',
        'variant_a', 'variant_b'
    ]
    readonly_fields = [
        'id', 'created_at', 'updated_at'
    ]
    ordering = ['-created_at']

    def status_display(self, obj):
        """Display status with color coding"""
        colors = {
            'draft': 'gray',
            'running': 'green',
            'completed': 'blue',
            'paused': 'orange'
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_status_display()
        )
    status_display.short_description = 'Status'

    fieldsets = (
        ('Test Information', {
            'fields': (
                'name', 'description', 'status'
            )
        }),
        ('Test Configuration', {
            'fields': (
                'test_url', 'test_element', 'variant_a', 'variant_b',
                'traffic_split'
            )
        }),
        ('Results', {
            'fields': (
                'total_visitors', 'variant_a_visitors', 'variant_b_visitors',
                'variant_a_conversions', 'variant_b_conversions',
                'variant_a_conversion_rate', 'variant_b_conversion_rate',
                'statistical_significance', 'confidence_level'
            )
        }),
        ('Timing', {
            'fields': (
                'started_at', 'completed_at'
            )
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


# Customize admin site headers
admin.site.site_header = "SurplusClaims Analytics Admin"
admin.site.site_title = "SurplusClaims Analytics"
admin.site.index_title = "Welcome to SurplusClaims Analytics Administration"