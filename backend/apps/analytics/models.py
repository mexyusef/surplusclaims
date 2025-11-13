"""
Analytics and reporting models for SurplusClaims Investment Platform
"""

from django.db import models
from django.utils import timezone
from django.db.models import Sum, Count, Avg
from decimal import Decimal
import uuid

from apps.authentication.models import User


class PlatformMetrics(models.Model):
    """
    Daily platform-level metrics and KPIs
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField(unique=True)

    # User Metrics
    new_users = models.PositiveIntegerField(default=0)
    active_users = models.PositiveIntegerField(default=0)
    verified_users = models.PositiveIntegerField(default=0)
    total_users = models.PositiveIntegerField(default=0)

    # Investment Metrics
    new_investments = models.PositiveIntegerField(default=0)
    active_investments = models.PositiveIntegerField(default=0)
    total_investment_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    daily_investment_volume = models.DecimalField(max_digits=15, decimal_places=2, default=0)

    # Transaction Metrics
    total_transactions = models.PositiveIntegerField(default=0)
    successful_transactions = models.PositiveIntegerField(default=0)
    failed_transactions = models.PositiveIntegerField(default=0)
    transaction_volume = models.DecimalField(max_digits=15, decimal_places=2, default=0)

    # Financial Metrics
    total_deposits = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_withdrawals = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    net_funds_flow = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    platform_revenue = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    # Support Metrics
    new_support_tickets = models.PositiveIntegerField(default=0)
    resolved_tickets = models.PositiveIntegerField(default=0)
    average_response_time = models.DurationField(null=True, blank=True)
    customer_satisfaction_score = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True
    )

    # Partner Metrics
    new_partners = models.PositiveIntegerField(default=0)
    active_partners = models.PositiveIntegerField(default=0)
    total_commissions_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    # Performance Metrics
    page_views = models.PositiveBigIntegerField(default=0)
    unique_visitors = models.PositiveIntegerField(default=0)
    bounce_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=Decimal('0.0000')
    )
    average_session_duration = models.DurationField(null=True, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'platform_metrics'
        ordering = ['-date']
        indexes = [
            models.Index(fields=['date']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"Platform Metrics for {self.date}"


class UserActivity(models.Model):
    """
    Track user activities and behaviors
    """

    ACTIVITY_TYPES = [
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('profile_update', 'Profile Update'),
        ('investment_created', 'Investment Created'),
        ('deposit', 'Deposit'),
        ('withdrawal', 'Withdrawal'),
        ('support_ticket', 'Support Ticket Created'),
        ('document_upload', 'Document Uploaded'),
        ('page_view', 'Page View'),
        ('investment_viewed', 'Investment Viewed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=30, choices=ACTIVITY_TYPES)

    # Activity Details
    description = models.CharField(max_length=200, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    # Related Objects
    investment_id = models.UUIDField(null=True, blank=True)
    transaction_id = models.UUIDField(null=True, blank=True)
    support_ticket_id = models.UUIDField(null=True, blank=True)

    # Page tracking (for page views)
    page_url = models.URLField(blank=True)
    page_title = models.CharField(max_length=200, blank=True)
    referrer = models.URLField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'user_activities'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['activity_type', 'created_at']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.get_activity_type_display()} at {self.created_at}"


class InvestmentPerformance(models.Model):
    """
    Track investment package performance metrics
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    package_id = models.UUIDField()
    package_name = models.CharField(max_length=200)
    date = models.DateField()

    # Performance Metrics
    total_invested = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    current_value = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_returns = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    return_rate = models.DecimalField(max_digits=8, decimal_places=4, default=0)

    # Investor Metrics
    active_investors = models.PositiveIntegerField(default=0)
    new_investors = models.PositiveIntegerField(default=0)
    total_investments = models.PositiveIntegerField(default=0)

    # Funding Metrics
    daily_funding = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    daily_withdrawals = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    net_flow = models.DecimalField(max_digits=15, decimal_places=2, default=0)

    # Progress Metrics
    funding_progress = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0
    )  # Percentage of target funded
    days_to_maturity = models.PositiveIntegerField(null=True, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'investment_performance'
        ordering = ['-date']
        unique_together = ['package_id', 'date']
        indexes = [
            models.Index(fields=['package_id', 'date']),
            models.Index(fields=['date']),
        ]

    def __str__(self):
        return f"{self.package_name} Performance - {self.date}"


class FinancialReport(models.Model):
    """
    Financial reports and summaries
    """

    REPORT_TYPES = [
        ('daily', 'Daily Report'),
        ('weekly', 'Weekly Report'),
        ('monthly', 'Monthly Report'),
        ('quarterly', 'Quarterly Report'),
        ('yearly', 'Yearly Report'),
        ('custom', 'Custom Report'),
    ]

    STATUS_CHOICES = [
        ('generating', 'Generating'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    title = models.CharField(max_length=200)

    # Period
    period_start = models.DateField()
    period_end = models.DateField()

    # Financial Data
    total_revenue = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    operating_expenses = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    net_profit = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    gross_profit_margin = models.DecimalField(max_digits=5, decimal_places=4, default=0)

    # Investment Data
    total_investments = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    investment_returns = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    active_investment_value = models.DecimalField(max_digits=15, decimal_places=2, default=0)

    # User Data
    total_users = models.PositiveIntegerField(default=0)
    active_investors = models.PositiveIntegerField(default=0)
    average_investment_per_user = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    # Status and Processing
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='generating')
    file_path = models.CharField(max_length=500, blank=True)
    file_size = models.PositiveIntegerField(null=True, blank=True)

    # Metadata
    generated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='generated_reports'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    generated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'financial_reports'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['report_type', 'period_start']),
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.title} ({self.period_start} to {self.period_end})"


class UserAnalytics(models.Model):
    """
    Individual user analytics and behavior tracking
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='analytics')
    date = models.DateField()

    # Activity Metrics
    login_count = models.PositiveIntegerField(default=0)
    page_views = models.PositiveIntegerField(default=0)
    session_duration = models.DurationField(null=True, blank=True)

    # Investment Activity
    investments_viewed = models.PositiveIntegerField(default=0)
    investment_inquiries = models.PositiveIntegerField(default=0)
    investments_created = models.PositiveIntegerField(default=0)

    # Financial Activity
    deposit_attempts = models.PositiveIntegerField(default=0)
    successful_deposits = models.PositiveIntegerField(default=0)
    deposit_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    withdrawal_attempts = models.PositiveIntegerField(default=0)
    successful_withdrawals = models.PositiveIntegerField(default=0)
    withdrawal_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    # Support Activity
    support_tickets_created = models.PositiveIntegerField(default=0)
    support_messages_sent = models.PositiveIntegerField(default=0)

    # Engagement Metrics
    email_open_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=Decimal('0.0000')
    )
    feature_usage = models.JSONField(default=dict, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_analytics'
        ordering = ['-date']
        unique_together = ['user', 'date']
        indexes = [
            models.Index(fields=['user', 'date']),
            models.Index(fields=['date']),
        ]

    def __str__(self):
        return f"{self.user.email} Analytics - {self.date}"


class ConversionFunnel(models.Model):
    """
    Track conversion funnel metrics
    """

    FUNNEL_STAGES = [
        ('landing', 'Landing Page Visit'),
        ('registration', 'Registration Started'),
        ('verification', 'Email Verified'),
        ('profile_complete', 'Profile Completed'),
        ('wallet_funded', 'Wallet Funded'),
        ('first_investment', 'First Investment'),
        ('return_investor', 'Return Investor'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField()
    funnel_stage = models.CharField(max_length=30, choices=FUNNEL_STAGES)

    # Metrics
    users_entered = models.PositiveIntegerField(default=0)
    users_converted = models.PositiveIntegerField(default=0)
    conversion_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=Decimal('0.0000')
    )
    average_time_to_convert = models.DurationField(null=True, blank=True)

    # Additional Metrics
    drop_off_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=Decimal('0.0000')
    )
    abandoned_sessions = models.PositiveIntegerField(default=0)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'conversion_funnel'
        ordering = ['-date', 'funnel_stage']
        unique_together = ['date', 'funnel_stage']
        indexes = [
            models.Index(fields=['date', 'funnel_stage']),
            models.Index(fields=['funnel_stage']),
        ]

    def __str__(self):
        return f"{self.get_funnel_stage_display()} - {self.date}"


class A_BTest(models.Model):
    """
    A/B testing results and analytics
    """

    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('paused', 'Paused'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')

    # Test Configuration
    test_url = models.URLField()
    test_element = models.CharField(max_length=100)
    variant_a = models.CharField(max_length=200, help_text="Control version")
    variant_b = models.CharField(max_length=200, help_text="Test version")

    # Traffic Distribution
    traffic_split = models.PositiveIntegerField(default=50)  # Percentage for variant B

    # Results
    total_visitors = models.PositiveIntegerField(default=0)
    variant_a_visitors = models.PositiveIntegerField(default=0)
    variant_b_visitors = models.PositiveIntegerField(default=0)

    # Conversions
    variant_a_conversions = models.PositiveIntegerField(default=0)
    variant_b_conversions = models.PositiveIntegerField(default=0)

    # Calculated Metrics
    variant_a_conversion_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=Decimal('0.0000')
    )
    variant_b_conversion_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=Decimal('0.0000')
    )
    statistical_significance = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=Decimal('0.0000')
    )
    confidence_level = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('95.00')
    )

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'ab_tests'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"A/B Test: {self.name}"

    def calculate_results(self):
        """Calculate test results and statistical significance"""
        if self.variant_a_visitors > 0:
            self.variant_a_conversion_rate = (self.variant_a_conversions / self.variant_a_visitors) * 100

        if self.variant_b_visitors > 0:
            self.variant_b_conversion_rate = (self.variant_b_conversions / self.variant_b_visitors) * 100

        # Simple statistical calculation (in production, use proper statistical tests)
        self.total_visitors = self.variant_a_visitors + self.variant_b_visitors
        self.save()