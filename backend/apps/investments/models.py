"""
Investment models for SurplusClaims Investment Platform
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal
import uuid


class InvestmentStrategy(models.Model):
    """
    Investment strategies available on the platform
    """

    RISK_LEVELS = [
        ('low', 'Low Risk'),
        ('medium', 'Medium Risk'),
        ('high', 'High Risk'),
    ]

    name = models.CharField(max_length=200)
    description = models.TextField()
    risk_level = models.CharField(max_length=10, choices=RISK_LEVELS)
    min_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('100.00'))]
    )
    max_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )
    projected_roi_min = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    projected_roi_max = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    duration_months = models.PositiveIntegerField(default=12)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'investment_strategies'
        ordering = ['name']

    def __str__(self):
        return self.name


class InvestmentPackage(models.Model):
    """
    Investment opportunities/packages available on the platform
    """
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('closed', 'Closed'),
        ('completed', 'Completed'),
    ]
    
    RISK_LEVELS = [
        ('low', 'Low Risk'),
        ('medium', 'Medium Risk'),
        ('high', 'High Risk'),
    ]
    
    # Basic Information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField()
    short_description = models.CharField(max_length=500)
    
    # Investment Details
    minimum_investment = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('100.00'))]
    )
    maximum_investment = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True
    )
    target_amount = models.DecimalField(max_digits=15, decimal_places=2)
    current_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    
    # Returns and Risk
    expected_return_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    risk_level = models.CharField(max_length=10, choices=RISK_LEVELS)
    investment_term_months = models.PositiveIntegerField()
    
    # Status and Timing
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    maturity_date = models.DateTimeField()
    
    # Media and Documentation
    featured_image = models.ImageField(upload_to='investments/images/', null=True, blank=True)
    prospectus = models.FileField(upload_to='investments/documents/', null=True, blank=True)
    
    # SEO and Display
    slug = models.SlugField(unique=True)
    featured = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        'authentication.User',
        on_delete=models.PROTECT,
        related_name='created_packages'
    )
    
    class Meta:
        db_table = 'investment_packages'
        ordering = ['sort_order', '-created_at']
        indexes = [
            models.Index(fields=['status', 'start_date']),
            models.Index(fields=['featured', 'sort_order']),
        ]
    
    def __str__(self):
        return self.name
    
    @property
    def is_active(self):
        now = timezone.now()
        return (
            self.status == 'active' and
            self.start_date <= now <= self.end_date and
            self.current_amount < self.target_amount
        )
    
    @property
    def funding_percentage(self):
        if self.target_amount > 0:
            return (self.current_amount / self.target_amount) * 100
        return 0
    
    @property
    def remaining_amount(self):
        return self.target_amount - self.current_amount
    
    @property
    def investor_count(self):
        return self.investments.filter(status='active').values('user').distinct().count()


class Investment(models.Model):
    """
    Individual user investments
    """

    INVESTMENT_TYPES = [
        ('fixed_income', 'Fixed Income'),
        ('equity', 'Equity'),
        ('real_estate', 'Real Estate'),
        ('commodity', 'Commodity'),
        ('mixed', 'Mixed Portfolio'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('defaulted', 'Defaulted'),
    ]

    # Basic Information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    investment_id = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(
        'authentication.User',
        on_delete=models.PROTECT,
        related_name='investments'
    )
    strategy = models.ForeignKey(
        InvestmentStrategy,
        on_delete=models.PROTECT,
        related_name='investments',
        null=True,
        blank=True
    )
    investment_type = models.CharField(max_length=20, choices=INVESTMENT_TYPES, default='fixed_income')

    # Financial Details
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    projected_return = models.DecimalField(max_digits=12, decimal_places=2)
    current_value = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    duration_months = models.PositiveIntegerField(default=12)
    interest_rate = models.DecimalField(max_digits=5, decimal_places=2, default=5.0)

    # Status and Dates
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    matures_at = models.DateTimeField()

    # Settings
    auto_renew = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    # Legacy compatibility
    package = models.ForeignKey(
        'InvestmentPackage',
        on_delete=models.PROTECT,
        related_name='legacy_investments',
        null=True,
        blank=True
    )
    shares = models.DecimalField(max_digits=12, decimal_places=4, default=0)
    price_per_share = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    investment_date = models.DateTimeField(auto_now_add=True)
    total_returns = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    last_valuation_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'investments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['strategy', 'status']),
            models.Index(fields=['package', 'status']),
        ]

    def __str__(self):
        if self.strategy:
            return f"{self.user.get_full_name() or self.user.email} - {self.strategy.name} (${self.amount})"
        elif self.package:
            return f"{self.user.get_full_name() or self.user.email} - {self.package.name} (${self.amount})"
        return f"{self.user.get_full_name() or self.user.email} - Investment ({self.investment_id})"

    def save(self, *args, **kwargs):
        if not self.investment_id:
            # Generate unique investment ID
            import secrets
            import string
            random_part = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(12))
            self.investment_id = f"INV{random_part}"

        if not self.matures_at:
            from datetime import timedelta
            self.matures_at = timezone.now() + timedelta(days=self.duration_months * 30)

        super().save(*args, **kwargs)

    @property
    def roi_percentage(self):
        """Calculate ROI percentage"""
        if self.amount > 0:
            return float(((self.current_value - self.amount) / self.amount) * 100)
        return 0.0

    @property
    def return_percentage(self):
        """Legacy compatibility"""
        return self.roi_percentage

    @property
    def is_mature(self):
        return timezone.now() >= self.matures_at

    @property
    def net_profit(self):
        """Calculate net profit"""
        total_returns = self.returns.aggregate(
            total=models.Sum('amount')
        )['total'] or Decimal('0')
        return total_returns - self.amount

    def calculate_current_value(self):
        """Calculate current value based on returns and accrued interest"""
        total_returns = self.returns.aggregate(
            total=models.Sum('amount')
        )['total'] or Decimal('0')

        # For active investments, calculate accrued interest
        if self.status == 'active' and not self.is_mature:
            days_active = (timezone.now() - self.created_at).days
            accrued_interest = self.amount * (self.interest_rate / 100) * (days_active / 365)
            self.current_value = self.amount + total_returns + accrued_interest
        else:
            self.current_value = self.amount + total_returns

        self.last_valuation_date = timezone.now()
        self.save(update_fields=['current_value', 'last_valuation_date'])


class AssetProgress(models.Model):
    """
    Track progress of investment assets through 5-stage system
    """
    
    STAGES = [
        ('acquisition', 'Asset Acquisition'),
        ('development', 'Development Phase'),
        ('marketing', 'Marketing Phase'),
        ('sale', 'Sale Process'),
        ('distribution', 'Profit Distribution'),
    ]
    
    STAGE_STATUS = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('delayed', 'Delayed'),
        ('cancelled', 'Cancelled'),
    ]
    
    package = models.ForeignKey(
        InvestmentPackage,
        on_delete=models.CASCADE,
        related_name='asset_progress'
    )
    stage = models.CharField(max_length=20, choices=STAGES)
    status = models.CharField(max_length=20, choices=STAGE_STATUS, default='not_started')
    
    # Progress Details
    progress_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    description = models.TextField()
    notes = models.TextField(blank=True)
    
    # Dates
    start_date = models.DateTimeField(null=True, blank=True)
    expected_completion_date = models.DateTimeField(null=True, blank=True)
    actual_completion_date = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(
        'authentication.User',
        on_delete=models.PROTECT,
        related_name='updated_progress'
    )
    
    class Meta:
        db_table = 'asset_progress'
        ordering = ['package', 'stage']
        unique_together = ['package', 'stage']
    
    def __str__(self):
        return f"{self.package.name} - {self.get_stage_display()}"


class InvestmentReturn(models.Model):
    """
    Track returns/dividends paid to investors
    """

    RETURN_TYPES = [
        ('dividend', 'Dividend Payment'),
        ('interest', 'Interest Payment'),
        ('capital_gain', 'Capital Gain'),
        ('bonus', 'Bonus Payment'),
        ('maturity', 'Maturity Payout'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
    ]

    investment = models.ForeignKey(
        Investment,
        on_delete=models.PROTECT,
        related_name='returns'
    )
    return_type = models.CharField(max_length=20, choices=RETURN_TYPES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Payment Details
    payment_date = models.DateTimeField()
    period_start = models.DateField()
    period_end = models.DateField()

    # Additional fields
    paid = models.BooleanField(default=False)
    paid_date = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    description = models.TextField(blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'investment_returns'
        ordering = ['-payment_date']
        indexes = [
            models.Index(fields=['investment', 'payment_date']),
            models.Index(fields=['paid', 'payment_date']),
        ]
    
    def __str__(self):
        return f"{self.investment} - {self.get_return_type_display()} (${self.amount})"


class Watchlist(models.Model):
    """
    User watchlist for investment packages
    """
    user = models.ForeignKey(
        'authentication.User',
        on_delete=models.CASCADE,
        related_name='watchlist'
    )
    package = models.ForeignKey(
        InvestmentPackage,
        on_delete=models.CASCADE,
        related_name='watchers'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'watchlist'
        unique_together = ['user', 'package']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.full_name} watching {self.package.name}"
