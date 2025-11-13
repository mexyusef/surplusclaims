"""
Partner management models for SurplusClaims Investment Platform
"""

from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal
import uuid

from apps.authentication.models import User


class PartnerProgram(models.Model):
    """
    Partner programs available on the platform
    """

    name = models.CharField(max_length=200)
    description = models.TextField()
    commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        validators=[MinValueValidator(Decimal('0.0000'))]
    )
    requirements = models.TextField(blank=True)
    benefits = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'partner_programs'
        ordering = ['name']

    def __str__(self):
        return self.name


class PartnerCommission(models.Model):
    """
    Individual commission records for partners
    """

    COMMISSION_TYPES = [
        ('referral', 'Referral Commission'),
        ('performance', 'Performance Bonus'),
        ('recurring', 'Recurring Commission'),
        ('bonus', 'Special Bonus'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ]

    partner = models.ForeignKey(
        'Partner',
        on_delete=models.CASCADE,
        related_name='commissions'
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    commission_type = models.CharField(max_length=20, choices=COMMISSION_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    description = models.TextField(blank=True)
    referral = models.ForeignKey(
        'Referral',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='commissions'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'partner_commissions'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.partner.partner_code} - {self.get_commission_type_display()}: ${self.amount}"


class Partner(models.Model):
    """
    Partner accounts for referral and commission tracking
    """

    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('active', 'Active'),
        ('suspended', 'Suspended'),
        ('inactive', 'Inactive'),
        ('terminated', 'Terminated'),
    ]

    PARTNER_TYPES = [
        ('individual', 'Individual'),
        ('business', 'Business'),
        ('organization', 'Organization'),
        ('affiliate', 'Affiliate'),
    ]

    TIER_CHOICES = [
        ('bronze', 'Bronze'),
        ('silver', 'Silver'),
        ('gold', 'Gold'),
        ('platinum', 'Platinum'),
        ('diamond', 'Diamond'),
    ]

    # Basic Information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    partner_id = models.CharField(max_length=20, unique=True, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='partner_profile')
    partner_code = models.CharField(max_length=20, unique=True)  # Legacy field
    company_name = models.CharField(max_length=200, blank=True)
    business_name = models.CharField(max_length=200, blank=True)  # Legacy field
    partner_type = models.CharField(max_length=20, choices=PARTNER_TYPES, default='individual')

    # Program association
    program = models.ForeignKey(
        PartnerProgram,
        on_delete=models.PROTECT,
        related_name='partners',
        null=True,
        blank=True
    )

    # Status and Tier
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    tier = models.CharField(max_length=20, choices=TIER_CHOICES, default='bronze')

    # Contact Information
    phone_number = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    address = models.TextField(blank=True)

    # Commission Structure
    commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        validators=[MinValueValidator(Decimal('0.0000'))],
        default=Decimal('0.0500')  # 5% default
    )
    base_commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        validators=[MinValueValidator(Decimal('0.0000'))],
        default=Decimal('0.0500')  # 5% default
    )
    performance_bonus_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=Decimal('0.0000')
    )

    # Performance Tracking
    total_referrals = models.PositiveIntegerField(default=0)
    active_referrals = models.PositiveIntegerField(default=0)
    total_commission = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00')
    )
    paid_commission = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00')
    )
    pending_commission = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00')
    )

    # Limits and Permissions
    monthly_referral_limit = models.PositiveIntegerField(null=True, blank=True)
    can_create_sub_partners = models.BooleanField(default=False)
    parent_partner = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sub_partners'
    )

    # Verification
    is_verified = models.BooleanField(default=False)
    verification_documents = models.TextField(blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_partners'
    )

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_activity = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'partners'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'tier']),
            models.Index(fields=['partner_code']),
            models.Index(fields=['user']),
            models.Index(fields=['parent_partner']),
        ]

    def __str__(self):
        return f"{self.user.full_name} ({self.partner_code})"

    def save(self, *args, **kwargs):
        if not self.partner_id:
            self.partner_id = self.generate_partner_code()
        if not self.partner_code:
            self.partner_code = self.partner_id
        super().save(*args, **kwargs)

    def generate_partner_code(self):
        """Generate unique partner code"""
        import random
        import string
        while True:
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            if not Partner.objects.filter(partner_code=code).exists():
                return code

    @property
    def total_users_referred(self):
        """Get total number of users referred by this partner"""
        return self.referrals.filter(user__isnull=False).count()

    @property
    def commission_owed(self):
        """Calculate total commission owed"""
        return self.total_commission - self.paid_commission

    @property
    def is_active(self):
        return self.status == 'active'

    def update_tier(self):
        """Update partner tier based on performance"""
        referral_count = self.total_referrals

        if referral_count >= 100:
            self.tier = 'diamond'
        elif referral_count >= 50:
            self.tier = 'platinum'
        elif referral_count >= 25:
            self.tier = 'gold'
        elif referral_count >= 10:
            self.tier = 'silver'
        else:
            self.tier = 'bronze'

        self.save(update_fields=['tier'])

    def calculate_commission_rate(self):
        """Calculate effective commission rate including bonuses"""
        base_rate = self.base_commission_rate

        # Add tier bonus
        tier_bonuses = {
            'bronze': Decimal('0.0000'),
            'silver': Decimal('0.0050'),
            'gold': Decimal('0.0100'),
            'platinum': Decimal('0.0150'),
            'diamond': Decimal('0.0200'),
        }

        effective_rate = base_rate + tier_bonuses.get(self.tier, Decimal('0.0000'))
        return effective_rate


class Referral(models.Model):
    """
    Referral tracking for partners
    """

    REFERRAL_TYPES = [
        ('registration', 'User Registration'),
        ('investment', 'Investment'),
        ('partner', 'Partner Signup'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('converted', 'Converted'),
        ('cancelled', 'Cancelled'),
        ('expired', 'Expired'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    partner = models.ForeignKey(Partner, on_delete=models.CASCADE, related_name='referrals')
    referral_code = models.CharField(max_length=20)

    # Referred User
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='referrals'
    )
    email = models.EmailField()
    name = models.CharField(max_length=100, blank=True)

    # Referral Details
    referral_type = models.CharField(max_length=20, choices=REFERRAL_TYPES, default='registration')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Commission
    commission_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00')
    )
    commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=Decimal('0.0000')
    )
    commission_paid = models.BooleanField(default=False)
    commission_paid_at = models.DateTimeField(null=True, blank=True)

    # Conversion Tracking
    converted_at = models.DateTimeField(null=True, blank=True)
    conversion_value = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00')
    )
    conversion_type = models.CharField(max_length=50, blank=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    class Meta:
        db_table = 'referrals'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['partner', 'status']),
            models.Index(fields=['referral_code']),
            models.Index(fields=['user']),
            models.Index(fields=['status', 'created_at']),
        ]

    def __str__(self):
        return f"Referral: {self.email} by {self.partner.partner_code}"

    @property
    def is_expired(self):
        """Check if referral has expired"""
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False

    @property
    def is_convertible(self):
        """Check if referral can be converted"""
        return (
            self.status == 'confirmed' and
            self.user and
            not self.is_expired
        )

    def confirm_referral(self, user=None):
        """Confirm referral when user registers"""
        self.status = 'confirmed'
        if user:
            self.user = user
        self.save()

    def convert_referral(self, conversion_value, conversion_type="investment"):
        """Convert referral and calculate commission"""
        if self.is_convertible:
            self.status = 'converted'
            self.converted_at = timezone.now()
            self.conversion_value = conversion_value
            self.conversion_type = conversion_type

            # Calculate commission
            commission_rate = self.partner.calculate_commission_rate()
            self.commission_amount = conversion_value * commission_rate
            self.commission_rate = commission_rate

            # Update partner totals
            partner = self.partner
            partner.total_referrals += 1
            partner.active_referrals += 1
            partner.total_commission += self.commission_amount
            partner.pending_commission += self.commission_amount
            partner.last_activity = timezone.now()
            partner.save()

            self.save()
            return True
        return False


class CommissionPayment(models.Model):
    """
    Commission payments to partners
    """

    PAYMENT_STATUS = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    PAYMENT_METHODS = [
        ('bank_transfer', 'Bank Transfer'),
        ('paypal', 'PayPal'),
        ('check', 'Check'),
        ('crypto', 'Cryptocurrency'),
        ('wallet_credit', 'Wallet Credit'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    partner = models.ForeignKey(Partner, on_delete=models.CASCADE, related_name='commission_payments')

    # Payment Details
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default='pending')

    # Reference Information
    payment_reference = models.CharField(max_length=100, unique=True, blank=True)
    transaction_id = models.CharField(max_length=100, blank=True)

    # Period Covered
    period_start = models.DateField()
    period_end = models.DateField()

    # Processing Information
    processed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='processed_commission_payments'
    )
    processed_at = models.DateTimeField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    # Bank Details (for bank transfers)
    bank_name = models.CharField(max_length=100, blank=True)
    account_name = models.CharField(max_length=100, blank=True)
    account_number = models.CharField(max_length=50, blank=True)
    routing_number = models.CharField(max_length=50, blank=True)

    # Notes
    notes = models.TextField(blank=True)
    admin_notes = models.TextField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'commission_payments'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['partner', 'status']),
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['period_start', 'period_end']),
        ]

    def __str__(self):
        return f"Commission Payment: ${self.amount} to {self.partner.partner_code}"

    def save(self, *args, **kwargs):
        if not self.payment_reference:
            self.payment_reference = self.generate_payment_reference()
        super().save(*args, **kwargs)

    def generate_payment_reference(self):
        """Generate unique payment reference"""
        import random
        import string
        timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
        random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        return f"COM{timestamp}{random_str}"

    def mark_paid(self, transaction_id="", processed_by=None):
        """Mark commission as paid"""
        self.status = 'paid'
        self.paid_at = timezone.now()
        if transaction_id:
            self.transaction_id = transaction_id
        if processed_by:
            self.processed_by = processed_by
            self.processed_at = timezone.now()

        # Update partner totals
        partner = self.partner
        partner.paid_commission += self.amount
        partner.pending_commission -= self.amount
        partner.save()

        self.save()


class PartnerPerformance(models.Model):
    """
    Track partner performance metrics
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    partner = models.ForeignKey(Partner, on_delete=models.CASCADE, related_name='performance_records')

    # Period
    period_type = models.CharField(
        max_length=10,
        choices=[('daily', 'Daily'), ('weekly', 'Weekly'), ('monthly', 'Monthly')],
        default='monthly'
    )
    period_start = models.DateField()
    period_end = models.DateField()

    # Metrics
    new_referrals = models.PositiveIntegerField(default=0)
    converted_referrals = models.PositiveIntegerField(default=0)
    conversion_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=Decimal('0.0000')
    )
    total_investment_value = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00')
    )
    commission_earned = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00')
    )

    # Ranking
    referral_rank = models.PositiveIntegerField(null=True, blank=True)
    commission_rank = models.PositiveIntegerField(null=True, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'partner_performance'
        ordering = ['-period_start']
        unique_together = ['partner', 'period_type', 'period_start', 'period_end']

    def __str__(self):
        return f"{self.partner.partner_code} - {self.period_start} to {self.period_end}"


class PartnerDocument(models.Model):
    """
    Documents uploaded by partners for verification
    """

    DOCUMENT_TYPES = [
        ('id_document', 'ID Document'),
        ('business_license', 'Business License'),
        ('tax_certificate', 'Tax Certificate'),
        ('bank_statement', 'Bank Statement'),
        ('address_proof', 'Address Proof'),
        ('agreement', 'Partner Agreement'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    partner = models.ForeignKey(Partner, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES)
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='partner_documents/%Y/%m/')
    original_filename = models.CharField(max_length=255)

    # Metadata
    file_size = models.PositiveIntegerField()
    mime_type = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    # Verification
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_partner_documents'
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    verification_notes = models.TextField(blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'partner_documents'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.partner.partner_code}"