"""
Partner admin configuration for SurplusClaims Investment Platform
"""

from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum, Count, Avg
from django.urls import reverse
from django.utils.safestring import mark_safe

from .models import (
    Partner, PartnerProgram, PartnerCommission, Referral,
    CommissionPayment, PartnerPerformance, PartnerDocument
)


@admin.register(PartnerProgram)
class PartnerProgramAdmin(admin.ModelAdmin):
    """Admin configuration for Partner Program"""
    list_display = [
        'name', 'commission_rate', 'is_active', 'partner_count', 'created_at'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['name']

    def partner_count(self, obj):
        """Display number of partners in this program"""
        count = obj.partners.count()
        url = reverse('admin:partners_partner_changelist') + f'?program__id__exact={obj.id}'
        return format_html('<a href="{}">{}</a>', url, count)
    partner_count.short_description = 'Partners'

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'is_active')
        }),
        ('Commission Details', {
            'fields': ('commission_rate',)
        }),
        ('Program Details', {
            'fields': ('requirements', 'benefits')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


class PartnerCommissionInline(admin.TabularInline):
    """Inline for Partner Commissions"""
    model = PartnerCommission
    extra = 0
    readonly_fields = [
        'id', 'commission_type', 'amount', 'status',
        'created_at', 'paid_at'
    ]
    fields = [
        'id', 'commission_type', 'amount', 'status',
        'description', 'created_at', 'paid_at'
    ]


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    """Admin configuration for Partner"""
    list_display = [
        'partner_id', 'user_email', 'company_name', 'program_name',
        'partner_type_display', 'status_display', 'tier_display',
        'total_referrals', 'commission_owed', 'created_at'
    ]
    list_filter = [
        'status', 'tier', 'partner_type', 'program', 'is_verified', 'created_at'
    ]
    search_fields = [
        'partner_id', 'user__email', 'user__first_name', 'user__last_name',
        'company_name', 'business_name'
    ]
    readonly_fields = [
        'id', 'partner_id', 'partner_code', 'user', 'total_referrals',
        'active_referrals', 'total_commission', 'paid_commission',
        'pending_commission', 'created_at', 'updated_at', 'last_activity'
    ]
    ordering = ['-created_at']
    inlines = [PartnerCommissionInline]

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

    def program_name(self, obj):
        """Display program name"""
        return obj.program.name if obj.program else '-'
    program_name.short_description = 'Program'

    def partner_type_display(self, obj):
        """Display partner type with icon"""
        return obj.get_partner_type_display()
    partner_type_display.short_description = 'Type'

    def status_display(self, obj):
        """Display status with color coding"""
        colors = {
            'pending': 'orange',
            'active': 'green',
            'suspended': 'red',
            'inactive': 'gray',
            'terminated': 'darkred'
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_status_display()
        )
    status_display.short_description = 'Status'

    def tier_display(self, obj):
        """Display tier with color coding"""
        colors = {
            'bronze': '#CD7F32',
            'silver': '#C0C0C0',
            'gold': '#FFD700',
            'platinum': '#E5E4E2',
            'diamond': '#B9F2FF'
        }
        color = colors.get(obj.tier, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_tier_display()
        )
    tier_display.short_description = 'Tier'

    def commission_owed(self, obj):
        """Display commission owed with color coding"""
        owed = obj.total_commission - obj.paid_commission
        if owed > 0:
            return format_html(
                '<span style="color: green; font-weight: bold;">${}</span>',
                owed
            )
        return '$0'
    commission_owed.short_description = 'Commission Owed'

    fieldsets = (
        ('Partner Information', {
            'fields': (
                'user', 'partner_id', 'partner_code', 'company_name',
                'business_name', 'partner_type', 'program'
            )
        }),
        ('Status and Tier', {
            'fields': ('status', 'tier', 'is_verified')
        }),
        ('Contact Information', {
            'fields': ('phone_number', 'website', 'address')
        }),
        ('Commission Structure', {
            'fields': (
                'commission_rate', 'base_commission_rate',
                'performance_bonus_rate'
            )
        }),
        ('Performance Tracking', {
            'fields': (
                'total_referrals', 'active_referrals',
                'total_commission', 'paid_commission', 'pending_commission'
            )
        }),
        ('Limits and Permissions', {
            'fields': (
                'monthly_referral_limit', 'can_create_sub_partners',
                'parent_partner'
            )
        }),
        ('Verification', {
            'fields': (
                'verification_documents', 'verified_at',
                'verified_by'
            )
        }),
        ('Metadata', {
            'fields': (
                'created_at', 'updated_at', 'last_activity', 'notes'
            ),
            'classes': ('collapse',)
        })
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'user', 'program', 'parent_partner', 'verified_by'
        )

    def has_change_permission(self, request, obj=None):
        """Only allow changing partners if user is staff"""
        return request.user.is_staff


@admin.register(PartnerCommission)
class PartnerCommissionAdmin(admin.ModelAdmin):
    """Admin configuration for Partner Commission"""
    list_display = [
        'id', 'partner_name', 'amount', 'commission_type_display',
        'status_display', 'created_at', 'paid_at'
    ]
    list_filter = [
        'commission_type', 'status', 'created_at', 'paid_at'
    ]
    search_fields = [
        'partner__company_name', 'partner__partner_code',
        'partner__user__email', 'description'
    ]
    readonly_fields = [
        'id', 'created_at', 'updated_at'
    ]
    ordering = ['-created_at']

    def partner_name(self, obj):
        """Display partner name with link to partner admin"""
        if obj.partner:
            return format_html(
                '<a href="/admin/partners/partner/{}/change/">{}</a>',
                obj.partner.id, obj.partner.company_name or obj.partner.partner_code
            )
        return '-'
    partner_name.short_description = 'Partner'

    def commission_type_display(self, obj):
        """Display commission type with color coding"""
        colors = {
            'referral': 'blue',
            'performance': 'green',
            'recurring': 'purple',
            'bonus': 'orange'
        }
        color = colors.get(obj.commission_type, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_commission_type_display()
        )
    commission_type_display.short_description = 'Type'

    def status_display(self, obj):
        """Display status with color coding"""
        colors = {
            'pending': 'orange',
            'approved': 'blue',
            'paid': 'green',
            'cancelled': 'red'
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_status_display()
        )
    status_display.short_description = 'Status'

    fieldsets = (
        ('Commission Information', {
            'fields': (
                'partner', 'amount', 'commission_type', 'status'
            )
        }),
        ('Details', {
            'fields': ('description', 'referral')
        }),
        ('Payment Information', {
            'fields': ('paid_at',)
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(Referral)
class ReferralAdmin(admin.ModelAdmin):
    """Admin configuration for Referral"""
    list_display = [
        'referral_code', 'partner_name', 'email', 'name',
        'referral_type_display', 'status_display',
        'commission_amount', 'created_at'
    ]
    list_filter = [
        'referral_type', 'status', 'created_at', 'converted_at'
    ]
    search_fields = [
        'referral_code', 'partner__company_name', 'partner__partner_code',
        'email', 'name'
    ]
    readonly_fields = [
        'id', 'created_at', 'updated_at'
    ]
    ordering = ['-created_at']

    def partner_name(self, obj):
        """Display partner name with link to partner admin"""
        if obj.partner:
            return format_html(
                '<a href="/admin/partners/partner/{}/change/">{}</a>',
                obj.partner.id, obj.partner.company_name or obj.partner.partner_code
            )
        return '-'
    partner_name.short_description = 'Partner'

    def referral_type_display(self, obj):
        """Display referral type with color coding"""
        colors = {
            'registration': 'blue',
            'investment': 'green',
            'partner': 'purple'
        }
        color = colors.get(obj.referral_type, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_referral_type_display()
        )
    referral_type_display.short_description = 'Type'

    def status_display(self, obj):
        """Display status with color coding"""
        colors = {
            'pending': 'orange',
            'confirmed': 'blue',
            'converted': 'green',
            'cancelled': 'red',
            'expired': 'gray'
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_status_display()
        )
    status_display.short_description = 'Status'

    fieldsets = (
        ('Referral Information', {
            'fields': (
                'partner', 'referral_code', 'email', 'name',
                'referral_type', 'status'
            )
        }),
        ('Commission Details', {
            'fields': (
                'commission_amount', 'commission_rate',
                'commission_paid', 'commission_paid_at'
            )
        }),
        ('Conversion Details', {
            'fields': (
                'converted_at', 'conversion_value', 'conversion_type'
            )
        }),
        ('Metadata', {
            'fields': (
                'created_at', 'updated_at', 'expires_at',
                'ip_address', 'user_agent'
            ),
            'classes': ('collapse',)
        })
    )


@admin.register(CommissionPayment)
class CommissionPaymentAdmin(admin.ModelAdmin):
    """Admin configuration for Commission Payment"""
    list_display = [
        'payment_reference', 'partner_name', 'amount',
        'payment_method_display', 'status_display',
        'period_start', 'period_end', 'created_at'
    ]
    list_filter = [
        'payment_method', 'status', 'created_at', 'paid_at'
    ]
    search_fields = [
        'payment_reference', 'transaction_id',
        'partner__company_name', 'partner__partner_code'
    ]
    readonly_fields = [
        'id', 'payment_reference', 'created_at', 'updated_at'
    ]
    ordering = ['-created_at']

    def partner_name(self, obj):
        """Display partner name with link to partner admin"""
        if obj.partner:
            return format_html(
                '<a href="/admin/partners/partner/{}/change/">{}</a>',
                obj.partner.id, obj.partner.company_name or obj.partner.partner_code
            )
        return '-'
    partner_name.short_description = 'Partner'

    def payment_method_display(self, obj):
        """Display payment method"""
        return obj.get_payment_method_display()
    payment_method_display.short_description = 'Payment Method'

    def status_display(self, obj):
        """Display status with color coding"""
        colors = {
            'pending': 'orange',
            'processing': 'blue',
            'paid': 'green',
            'failed': 'red',
            'cancelled': 'gray'
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_status_display()
        )
    status_display.short_description = 'Status'

    fieldsets = (
        ('Payment Information', {
            'fields': (
                'partner', 'amount', 'payment_method', 'status'
            )
        }),
        ('Reference Information', {
            'fields': (
                'payment_reference', 'transaction_id'
            )
        }),
        ('Period Covered', {
            'fields': ('period_start', 'period_end')
        }),
        ('Processing Information', {
            'fields': (
                'processed_by', 'processed_at', 'paid_at'
            )
        }),
        ('Bank Details', {
            'fields': (
                'bank_name', 'account_name', 'account_number',
                'routing_number'
            )
        }),
        ('Notes', {
            'fields': ('notes', 'admin_notes')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


# Admin actions
@admin.action(description='Approve selected partners')
def approve_partners(modeladmin, request, queryset):
    """Approve selected partners"""
    updated = queryset.filter(status='pending').update(status='active')
    modeladmin.message_user(
        request,
        f'{updated} partners were approved.'
    )


@admin.action(description='Suspend selected partners')
def suspend_partners(modeladmin, request, queryset):
    """Suspend selected partners"""
    updated = queryset.filter(status__in=['active', 'active']).update(status='suspended')
    modeladmin.message_user(
        request,
        f'{updated} partners were suspended.'
    )


@admin.action(description='Mark selected commissions as paid')
def mark_commissions_paid(modeladmin, request, queryset):
    """Mark selected commissions as paid"""
    updated = queryset.filter(status__in=['pending', 'approved']).update(
        status='paid',
        paid_at=timezone.now()
    )
    modeladmin.message_user(
        request,
        f'{updated} commissions were marked as paid.'
    )


# Add actions to admin classes
PartnerAdmin.actions = [approve_partners, suspend_partners]
PartnerCommissionAdmin.actions = [mark_commissions_paid]


# Customize admin site headers
admin.site.site_header = "SurplusClaims Partners Admin"
admin.site.site_title = "SurplusClaims Partners"
admin.site.index_title = "Welcome to SurplusClaims Partners Administration"