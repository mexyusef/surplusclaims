"""
Transaction admin configuration for SurplusClaims Investment Platform
"""

from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum, Count
from django.urls import reverse
from django.utils.safestring import mark_safe

from .models import (
    Transaction, TransactionCategory, Wallet, BankAccount,
    PaymentMethod, TransactionFee
)


@admin.register(TransactionCategory)
class TransactionCategoryAdmin(admin.ModelAdmin):
    """Admin configuration for Transaction Category"""
    list_display = [
        'name', 'description', 'icon', 'color_display', 'is_active', 'created_at'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['name']

    def color_display(self, obj):
        """Display color as a colored box"""
        if obj.color:
            return format_html(
                '<span style="display: inline-block; width: 20px; height: 20px; '
                'background-color: {}; border: 1px solid #ccc;"></span> {}',
                obj.color, obj.color
            )
        return '-'
    color_display.short_description = 'Color'

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'icon', 'color')
        }),
        ('Settings', {
            'fields': ('is_active',)
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    """Admin configuration for User Wallet"""
    list_display = [
        'user_email', 'balance', 'is_frozen', 'freeze_reason', 'created_at'
    ]
    list_filter = ['is_frozen', 'created_at']
    search_fields = ['user__email', 'user__first_name', 'user__last_name']
    readonly_fields = ['id', 'created_at', 'updated_at']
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

    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Balance Information', {
            'fields': ('balance',)
        }),
        ('Status', {
            'fields': ('is_frozen', 'freeze_reason')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def has_add_permission(self, request):
        """Prevent manual wallet creation"""
        return False


class TransactionInline(admin.TabularInline):
    """Inline for Transaction attachments"""
    model = Transaction
    extra = 0
    readonly_fields = [
        'transaction_id', 'transaction_type', 'amount', 'status', 'created_at'
    ]
    fields = [
        'transaction_id', 'transaction_type', 'amount', 'status', 'created_at'
    ]

    def get_queryset(self, request):
        return super().get_queryset(request).order_by('-created_at')


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    """Admin configuration for Bank Account"""
    list_display = [
        'user_email', 'account_name', 'bank_name', 'masked_account_number',
        'account_type', 'is_primary', 'is_verified', 'created_at'
    ]
    list_filter = [
        'account_type', 'is_primary', 'is_verified', 'is_active', 'created_at'
    ]
    search_fields = [
        'user__email', 'user__first_name', 'user__last_name',
        'account_name', 'bank_name'
    ]
    readonly_fields = ['id', 'created_at', 'updated_at']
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

    def masked_account_number(self, obj):
        """Display masked account number"""
        if obj.account_number:
            return f"****{obj.account_number[-4:]}"
        return '-'
    masked_account_number.short_description = 'Account Number'

    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Account Information', {
            'fields': (
                'account_name', 'account_type', 'bank_name',
                'account_number', 'routing_number'
            )
        }),
        ('Verification', {
            'fields': (
                'is_verified', 'verification_amounts',
                'verification_attempts'
            )
        }),
        ('Settings', {
            'fields': ('is_primary', 'is_active')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    """Admin configuration for Payment Method"""
    list_display = [
        'user_email', 'method_type_display', 'card_type_display',
        'masked_details', 'is_default', 'is_active', 'created_at'
    ]
    list_filter = [
        'method_type', 'card_type', 'is_default', 'is_active', 'created_at'
    ]
    search_fields = [
        'user__email', 'user__first_name', 'user__last_name',
        'gateway_payment_method_id'
    ]
    readonly_fields = ['id', 'created_at', 'updated_at']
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

    def method_type_display(self, obj):
        """Display method type with icon"""
        return obj.get_method_type_display()
    method_type_display.short_description = 'Method Type'

    def card_type_display(self, obj):
        """Display card type with icon"""
        if obj.card_type:
            return obj.get_card_type_display()
        return '-'
    card_type_display.short_description = 'Card Type'

    def masked_details(self, obj):
        """Display masked payment method details"""
        if obj.method_type in ['credit_card', 'debit_card']:
            if obj.card_type:
                return f"{obj.get_card_type_display()} ending in {obj.last_four}"
            return f"Card ending in {obj.last_four}"
        return obj.get_method_type_display()
    masked_details.short_description = 'Details'

    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Method Information', {
            'fields': (
                'method_type', 'card_type', 'last_four',
                'expiry_month', 'expiry_year'
            )
        }),
        ('Gateway Information', {
            'fields': (
                'gateway_customer_id', 'gateway_payment_method_id'
            )
        }),
        ('Settings', {
            'fields': ('is_default', 'is_active')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    """Admin configuration for Transaction"""
    list_display = [
        'transaction_id', 'user_email', 'transaction_type_display',
        'amount', 'fee', 'net_amount', 'status_display',
        'payment_method_display', 'created_at'
    ]
    list_filter = [
        'transaction_type', 'status', 'payment_method', 'created_at'
    ]
    search_fields = [
        'transaction_id', 'user__email', 'user__first_name',
        'user__last_name', 'reference', 'external_transaction_id'
    ]
    readonly_fields = [
        'id', 'transaction_id', 'reference_number', 'net_amount',
        'created_at', 'updated_at', 'processed_at', 'completed_at'
    ]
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

    def transaction_type_display(self, obj):
        """Display transaction type with color coding"""
        colors = {
            'deposit': 'green',
            'withdrawal': 'red',
            'investment': 'blue',
            'return': 'purple',
            'fee': 'orange',
            'refund': 'gray',
        }
        color = colors.get(obj.transaction_type, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_transaction_type_display()
        )
    transaction_type_display.short_description = 'Type'

    def status_display(self, obj):
        """Display status with color coding"""
        colors = {
            'pending': 'orange',
            'processing': 'blue',
            'completed': 'green',
            'failed': 'red',
            'cancelled': 'gray',
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_status_display()
        )
    status_display.short_description = 'Status'

    def payment_method_display(self, obj):
        """Display payment method"""
        if obj.payment_method:
            return obj.get_payment_method_display()
        return '-'
    payment_method_display.short_description = 'Payment Method'

    fieldsets = (
        ('Transaction Information', {
            'fields': (
                'user', 'transaction_id', 'transaction_type',
                'amount', 'fee', 'net_amount'
            )
        }),
        ('Classification', {
            'fields': ('category', 'payment_method')
        }),
        ('Status Processing', {
            'fields': (
                'status', 'reference', 'external_transaction_id',
                'processed_at', 'completed_at'
            )
        }),
        ('Related Objects', {
            'fields': ('investment',)
        }),
        ('Gateway Information', {
            'fields': (
                'gateway_transaction_id', 'gateway_response'
            )
        }),
        ('Description Notes', {
            'fields': ('description', 'admin_notes', 'notes')
        }),
        ('Approval Workflow', {
            'fields': (
                'requires_approval', 'approved_by', 'approved_at'
            )
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'user', 'category', 'investment', 'approved_by'
        )

    def has_change_permission(self, request, obj=None):
        """Only allow changing transactions if user is staff"""
        return request.user.is_staff

    def has_delete_permission(self, request, obj=None):
        """Only allow deleting transactions if user is superuser"""
        return request.user.is_superuser


@admin.register(TransactionFee)
class TransactionFeeAdmin(admin.ModelAdmin):
    """Admin configuration for Transaction Fee"""
    list_display = [
        'transaction_type', 'payment_method', 'fee_type',
        'percentage', 'fixed_amount', 'is_active', 'created_at'
    ]
    list_filter = [
        'transaction_type', 'payment_method', 'fee_type', 'is_active'
    ]
    search_fields = ['transaction_type', 'payment_method']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['transaction_type', 'payment_method']

    fieldsets = (
        ('Fee Configuration', {
            'fields': (
                'transaction_type', 'payment_method', 'fee_type',
                'percentage', 'fixed_amount', 'minimum_fee', 'maximum_fee'
            )
        }),
        ('Conditions', {
            'fields': ('min_amount', 'max_amount')
        }),
        ('Settings', {
            'fields': ('is_active',)
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


# Admin actions
@admin.action(description='Mark selected transactions as completed')
def mark_transactions_completed(modeladmin, request, queryset):
    """Mark selected transactions as completed"""
    updated = 0
    for transaction in queryset:
        if transaction.status != 'completed':
            transaction.mark_as_completed()
            updated += 1

    modeladmin.message_user(
        request,
        f'{updated} transactions were successfully marked as completed.'
    )


@admin.action(description='Mark selected transactions as failed')
def mark_transactions_failed(modeladmin, request, queryset):
    """Mark selected transactions as failed"""
    updated = queryset.filter(status__in=['pending', 'processing']).update(
        status='failed'
    )
    modeladmin.message_user(
        request,
        f'{updated} transactions were marked as failed.'
    )


# Add actions to Transaction admin
TransactionAdmin.actions = [mark_transactions_completed, mark_transactions_failed]