"""
Transaction models for SurplusClaims Investment Platform
"""

from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal
import uuid


class TransactionCategory(models.Model):
    """
    Transaction categories for organizing transactions
    """

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)
    color = models.CharField(max_length=7, default='#000000')  # Hex color
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'transaction_categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class Wallet(models.Model):
    """
    User digital wallet for managing funds
    """
    user = models.OneToOneField(
        'authentication.User',
        on_delete=models.CASCADE,
        related_name='wallet'
    )
    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    
    # Security
    is_frozen = models.BooleanField(default=False)
    freeze_reason = models.CharField(max_length=200, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'wallets'
    
    def __str__(self):
        return f"{self.user.full_name} Wallet (${self.balance})"
    
    def can_withdraw(self, amount):
        """Check if user can withdraw specified amount"""
        return not self.is_frozen and self.balance >= amount
    
    def add_funds(self, amount, description=""):
        """Add funds to wallet"""
        if amount > 0:
            self.balance += amount
            self.save()
            
            # Create transaction record
            Transaction.objects.create(
                user=self.user,
                transaction_type='deposit',
                amount=amount,
                status='completed',
                description=description
            )
    
    def deduct_funds(self, amount, description=""):
        """Deduct funds from wallet"""
        if self.can_withdraw(amount):
            self.balance -= amount
            self.save()
            
            # Create transaction record
            Transaction.objects.create(
                user=self.user,
                transaction_type='withdrawal',
                amount=amount,
                status='completed',
                description=description
            )
            return True
        return False


class Transaction(models.Model):
    """
    All financial transactions on the platform
    """
    
    TRANSACTION_TYPES = [
        ('deposit', 'Deposit'),
        ('withdrawal', 'Withdrawal'),
        ('investment', 'Investment'),
        ('return', 'Return Payment'),
        ('fee', 'Fee'),
        ('refund', 'Refund'),
        ('transfer', 'Transfer'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]
    
    PAYMENT_METHODS = [
        ('bank_transfer', 'Bank Transfer'),
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('paypal', 'PayPal'),
        ('stripe', 'Stripe'),
        ('wallet', 'Wallet Balance'),
        ('check', 'Check'),
        ('wire', 'Wire Transfer'),
    ]
    
    # Basic Information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    transaction_id = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(
        'authentication.User',
        on_delete=models.PROTECT,
        related_name='transactions'
    )

    # Transaction Details
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    net_amount = models.DecimalField(max_digits=12, decimal_places=2)

    # Classification
    category = models.ForeignKey(
        TransactionCategory,
        on_delete=models.PROTECT,
        related_name='transactions',
        null=True,
        blank=True
    )

    # Status and Processing
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS, null=True, blank=True)

    # Additional fields expected by views
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    external_transaction_id = models.CharField(max_length=100, blank=True)
    
    # References
    investment = models.ForeignKey(
        'investments.Investment',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='transactions'
    )
    reference_number = models.CharField(max_length=50, unique=True)
    external_reference = models.CharField(max_length=100, blank=True)
    
    # Payment Gateway Information
    gateway_transaction_id = models.CharField(max_length=100, blank=True)
    gateway_response = models.JSONField(default=dict, blank=True)
    
    # Description and Notes
    description = models.TextField()
    admin_notes = models.TextField(blank=True)
    
    # Dates
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    # Approval Workflow
    requires_approval = models.BooleanField(default=False)
    approved_by = models.ForeignKey(
        'authentication.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_transactions'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'transactions'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['transaction_type', 'status']),
            models.Index(fields=['reference_number']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.get_transaction_type_display()} - ${self.amount} ({self.status})"
    
    def save(self, *args, **kwargs):
        # Generate transaction_id if not provided
        if not self.transaction_id:
            import secrets
            import string
            prefixes = {
                'deposit': 'DEP',
                'withdrawal': 'WIT',
                'investment': 'INV',
                'return': 'RET',
                'fee': 'FEE',
                'refund': 'REF',
                'transfer': 'TRF'
            }
            prefix = prefixes.get(self.transaction_type, 'TXN')
            random_part = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(12))
            self.transaction_id = f"{prefix}{random_part}"

        # Calculate net amount
        if self.transaction_type in ['withdrawal', 'investment']:
            self.net_amount = self.amount - self.fee
        else:
            self.net_amount = self.amount + self.fee

        # Generate reference number if not provided
        if not self.reference_number:
            self.reference_number = self.generate_reference_number()

        # Set processed timestamp when status changes from pending
        if self.status != 'pending' and not self.processed_at:
            self.processed_at = timezone.now()

        # Set completed timestamp when status becomes completed
        if self.status == 'completed' and not self.completed_at:
            self.completed_at = timezone.now()

        super().save(*args, **kwargs)
    
    def generate_reference_number(self):
        """Generate unique reference number"""
        import random
        import string
        
        prefix = self.transaction_type[:3].upper()
        timestamp = timezone.now().strftime('%Y%m%d')
        random_suffix = ''.join(random.choices(string.digits, k=6))
        
        return f"{prefix}{timestamp}{random_suffix}"
    
    def approve(self, approved_by):
        """Approve transaction"""
        if self.requires_approval and self.status == 'pending':
            self.approved_by = approved_by
            self.approved_at = timezone.now()
            self.status = 'processing'
            self.save()
            return True
        return False


class BankAccount(models.Model):
    """
    User bank accounts for deposits and withdrawals
    """
    
    ACCOUNT_TYPES = [
        ('checking', 'Checking'),
        ('savings', 'Savings'),
        ('business', 'Business'),
    ]
    
    user = models.ForeignKey(
        'authentication.User',
        on_delete=models.CASCADE,
        related_name='bank_accounts'
    )
    
    # Account Information
    account_name = models.CharField(max_length=100)
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPES)
    bank_name = models.CharField(max_length=100)
    account_number = models.CharField(max_length=50)  # Encrypted in production
    routing_number = models.CharField(max_length=20)
    
    # Verification
    is_verified = models.BooleanField(default=False)
    verification_amounts = models.JSONField(default=list, blank=True)
    verification_attempts = models.PositiveIntegerField(default=0)
    
    # Status
    is_primary = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'bank_accounts'
        ordering = ['-is_primary', '-created_at']
    
    def __str__(self):
        return f"{self.account_name} - {self.bank_name} (...{self.account_number[-4:]})"


class PaymentMethod(models.Model):
    """
    User payment methods (credit cards, etc.)
    """
    
    METHOD_TYPES = [
        ('credit_card', 'Credit Card'),
        ('debit_card', 'Debit Card'),
        ('paypal', 'PayPal'),
        ('bank_account', 'Bank Account'),
    ]
    
    CARD_TYPES = [
        ('visa', 'Visa'),
        ('mastercard', 'Mastercard'),
        ('amex', 'American Express'),
        ('discover', 'Discover'),
    ]
    
    user = models.ForeignKey(
        'authentication.User',
        on_delete=models.CASCADE,
        related_name='payment_methods'
    )
    
    # Method Information
    method_type = models.CharField(max_length=20, choices=METHOD_TYPES)
    card_type = models.CharField(max_length=20, choices=CARD_TYPES, blank=True)
    last_four = models.CharField(max_length=4)
    expiry_month = models.PositiveIntegerField(null=True, blank=True)
    expiry_year = models.PositiveIntegerField(null=True, blank=True)
    
    # Gateway Information
    gateway_customer_id = models.CharField(max_length=100, blank=True)
    gateway_payment_method_id = models.CharField(max_length=100, blank=True)
    
    # Status
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payment_methods'
        ordering = ['-is_default', '-created_at']
    
    def __str__(self):
        if self.method_type in ['credit_card', 'debit_card']:
            return f"{self.get_card_type_display()} ending in {self.last_four}"
        return f"{self.get_method_type_display()}"
    
    @property
    def is_expired(self):
        if self.expiry_month and self.expiry_year:
            from datetime import date
            today = date.today()
            return (self.expiry_year < today.year or 
                   (self.expiry_year == today.year and self.expiry_month < today.month))
        return False


class TransactionFee(models.Model):
    """
    Fee structure for different transaction types
    """
    
    FEE_TYPES = [
        ('percentage', 'Percentage'),
        ('fixed', 'Fixed Amount'),
        ('tiered', 'Tiered'),
    ]
    
    transaction_type = models.CharField(max_length=20, choices=Transaction.TRANSACTION_TYPES)
    payment_method = models.CharField(max_length=20, choices=Transaction.PAYMENT_METHODS)
    
    # Fee Structure
    fee_type = models.CharField(max_length=20, choices=FEE_TYPES)
    percentage = models.DecimalField(max_digits=5, decimal_places=4, default=0)
    fixed_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    minimum_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    maximum_fee = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    
    # Conditions
    min_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    max_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'transaction_fees'
        unique_together = ['transaction_type', 'payment_method']
    
    def __str__(self):
        return f"{self.get_transaction_type_display()} - {self.get_payment_method_display()}"
    
    def calculate_fee(self, amount):
        """Calculate fee for given amount"""
        if self.fee_type == 'percentage':
            fee = amount * (self.percentage / 100)
        elif self.fee_type == 'fixed':
            fee = self.fixed_amount
        else:  # tiered - simplified implementation
            fee = max(self.fixed_amount, amount * (self.percentage / 100))
        
        # Apply minimum and maximum limits
        fee = max(fee, self.minimum_fee)
        if self.maximum_fee:
            fee = min(fee, self.maximum_fee)
        
        return fee
