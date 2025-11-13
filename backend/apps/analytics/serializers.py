"""
Analytics serializers for SurplusClaims Investment Platform
"""

from rest_framework import serializers
from decimal import Decimal

from .models import (
    PlatformMetrics, UserActivity, InvestmentPerformance,
    FinancialReport, UserAnalytics, ConversionFunnel, A_BTest
)


class PlatformMetricsSerializer(serializers.ModelSerializer):
    """Serializer for Platform Metrics"""

    class Meta:
        model = PlatformMetrics
        fields = [
            'id', 'date', 'new_users', 'active_users', 'verified_users',
            'total_users', 'new_investments', 'active_investments',
            'total_investment_amount', 'daily_investment_volume',
            'total_transactions', 'successful_transactions', 'failed_transactions',
            'transaction_volume', 'total_deposits', 'total_withdrawals',
            'net_funds_flow', 'platform_revenue', 'new_support_tickets',
            'resolved_tickets', 'customer_satisfaction_score', 'new_partners',
            'active_partners', 'total_commissions_paid', 'page_views',
            'unique_visitors', 'bounce_rate', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserActivitySerializer(serializers.ModelSerializer):
    """Serializer for User Activity"""
    user_email = serializers.EmailField(source='user.email', read_only=True)
    activity_type_display = serializers.CharField(source='get_activity_type_display', read_only=True)

    class Meta:
        model = UserActivity
        fields = [
            'id', 'user', 'user_email', 'activity_type', 'activity_type_display',
            'description', 'ip_address', 'user_agent', 'investment_id',
            'transaction_id', 'support_ticket_id', 'page_url', 'page_title',
            'referrer', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class InvestmentPerformanceSerializer(serializers.ModelSerializer):
    """Serializer for Investment Performance"""
    return_rate_percentage = serializers.SerializerMethodField()

    class Meta:
        model = InvestmentPerformance
        fields = [
            'id', 'package_id', 'package_name', 'date', 'total_invested',
            'current_value', 'total_returns', 'return_rate',
            'return_rate_percentage', 'active_investors', 'new_investors',
            'total_investments', 'daily_funding', 'daily_withdrawals',
            'net_flow', 'funding_progress', 'days_to_maturity',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_return_rate_percentage(self, obj):
        """Convert return rate to percentage"""
        return float(obj.return_rate * 100) if obj.return_rate else 0


class FinancialReportSerializer(serializers.ModelSerializer):
    """Serializer for Financial Report"""
    report_type_display = serializers.CharField(source='get_report_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    generated_by_email = serializers.EmailField(source='generated_by.email', read_only=True)

    class Meta:
        model = FinancialReport
        fields = [
            'id', 'report_type', 'report_type_display', 'title',
            'period_start', 'period_end', 'total_revenue', 'operating_expenses',
            'net_profit', 'gross_profit_margin', 'total_investments',
            'investment_returns', 'active_investment_value', 'total_users',
            'active_investors', 'average_investment_per_user', 'status',
            'status_display', 'file_path', 'file_size', 'generated_by',
            'generated_by_email', 'created_at', 'generated_at'
        ]
        read_only_fields = [
            'id', 'generated_by', 'created_at', 'generated_at'
        ]


class UserAnalyticsSerializer(serializers.ModelSerializer):
    """Serializer for User Analytics"""
    user_email = serializers.EmailField(source='user.email', read_only=True)
    email_open_rate_percentage = serializers.SerializerMethodField()

    class Meta:
        model = UserAnalytics
        fields = [
            'id', 'user', 'user_email', 'date', 'login_count',
            'page_views', 'session_duration', 'investments_viewed',
            'investment_inquiries', 'investments_created', 'deposit_attempts',
            'successful_deposits', 'deposit_amount', 'withdrawal_attempts',
            'successful_withdrawals', 'withdrawal_amount',
            'support_tickets_created', 'support_messages_sent',
            'email_open_rate', 'email_open_rate_percentage',
            'feature_usage', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_email_open_rate_percentage(self, obj):
        """Convert email open rate to percentage"""
        return float(obj.email_open_rate * 100) if obj.email_open_rate else 0


class ConversionFunnelSerializer(serializers.ModelSerializer):
    """Serializer for Conversion Funnel"""
    funnel_stage_display = serializers.CharField(source='get_funnel_stage_display', read_only=True)
    conversion_rate_percentage = serializers.SerializerMethodField()
    drop_off_rate_percentage = serializers.SerializerMethodField()

    class Meta:
        model = ConversionFunnel
        fields = [
            'id', 'date', 'funnel_stage', 'funnel_stage_display',
            'users_entered', 'users_converted', 'conversion_rate',
            'conversion_rate_percentage', 'average_time_to_convert',
            'drop_off_rate', 'drop_off_rate_percentage',
            'abandoned_sessions', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_conversion_rate_percentage(self, obj):
        """Convert conversion rate to percentage"""
        return float(obj.conversion_rate * 100) if obj.conversion_rate else 0

    def get_drop_off_rate_percentage(self, obj):
        """Convert drop-off rate to percentage"""
        return float(obj.drop_off_rate * 100) if obj.drop_off_rate else 0


class ABTestSerializer(serializers.ModelSerializer):
    """Serializer for A/B Test"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    variant_a_conversion_rate_percentage = serializers.SerializerMethodField()
    variant_b_conversion_rate_percentage = serializers.SerializerMethodField()
    statistical_significance_percentage = serializers.SerializerMethodField()

    class Meta:
        model = A_BTest
        fields = [
            'id', 'name', 'description', 'status', 'status_display',
            'test_url', 'test_element', 'variant_a', 'variant_b',
            'traffic_split', 'total_visitors', 'variant_a_visitors',
            'variant_b_visitors', 'variant_a_conversions', 'variant_b_conversions',
            'variant_a_conversion_rate', 'variant_a_conversion_rate_percentage',
            'variant_b_conversion_rate', 'variant_b_conversion_rate_percentage',
            'statistical_significance', 'statistical_significance_percentage',
            'confidence_level', 'created_at', 'updated_at', 'started_at',
            'completed_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'started_at', 'completed_at'
        ]

    def get_variant_a_conversion_rate_percentage(self, obj):
        """Convert variant A conversion rate to percentage"""
        return float(obj.variant_a_conversion_rate)

    def get_variant_b_conversion_rate_percentage(self, obj):
        """Convert variant B conversion rate to percentage"""
        return float(obj.variant_b_conversion_rate)

    def get_statistical_significance_percentage(self, obj):
        """Convert statistical significance to percentage"""
        return float(obj.statistical_significance * 100) if obj.statistical_significance else 0


class PlatformOverviewSerializer(serializers.Serializer):
    """Serializer for platform overview analytics"""
    user_stats = serializers.DictField()
    investment_stats = serializers.DictField()
    transaction_stats = serializers.DictField()
    support_stats = serializers.DictField()
    partner_stats = serializers.DictField()
    monthly_growth = serializers.ListField()


class InvestmentAnalyticsSerializer(serializers.Serializer):
    """Serializer for investment analytics"""
    investment_types = serializers.ListField()
    status_breakdown = serializers.ListField()
    monthly_trends = serializers.ListField()
    total_investments = serializers.IntegerField()
    total_amount = serializers.FloatField()
    top_performers = serializers.ListField()


class TransactionAnalyticsSerializer(serializers.Serializer):
    """Serializer for transaction analytics"""
    transaction_types = serializers.ListField()
    status_breakdown = serializers.ListField()
    payment_methods = serializers.ListField()
    monthly_trends = serializers.ListField()
    total_transactions = serializers.IntegerField()
    total_volume = serializers.FloatField()
    success_rate = serializers.FloatField()


class UserAnalyticsSummarySerializer(serializers.Serializer):
    """Serializer for user analytics summary"""
    registration_trends = serializers.ListField()
    user_status = serializers.DictField()
    user_activity = serializers.DictField()


class RevenueAnalyticsSerializer(serializers.Serializer):
    """Serializer for revenue analytics"""
    monthly_revenue = serializers.ListField()
    revenue_breakdown = serializers.ListField()
    total_fees = serializers.FloatField()
    total_commissions = serializers.FloatField()
    total_revenue = serializers.FloatField()


class DashboardAnalyticsSerializer(serializers.Serializer):
    """Serializer for dashboard analytics"""
    investment_summary = serializers.DictField()
    recent_investments = serializers.ListField()
    recent_transactions = serializers.ListField()


class AnalyticsFilterSerializer(serializers.Serializer):
    """Serializer for analytics filtering"""
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    period = serializers.ChoiceField(
        choices=[
            ('today', 'Today'),
            ('yesterday', 'Yesterday'),
            ('this_week', 'This Week'),
            ('last_week', 'Last Week'),
            ('this_month', 'This Month'),
            ('last_month', 'Last Month'),
            ('this_quarter', 'This Quarter'),
            ('last_quarter', 'Last Quarter'),
            ('this_year', 'This Year'),
            ('last_year', 'Last Year'),
            ('custom', 'Custom Range')
        ],
        required=False
    )
    user_type = serializers.ChoiceField(
        choices=[
            ('all', 'All Users'),
            ('active', 'Active Users'),
            ('verified', 'Verified Users'),
            ('investors', 'Investors Only'),
            ('partners', 'Partners Only')
        ],
        required=False
    )
    group_by = serializers.ChoiceField(
        choices=[
            ('day', 'Day'),
            ('week', 'Week'),
            ('month', 'Month'),
            ('quarter', 'Quarter'),
            ('year', 'Year')
        ],
        required=False
    )