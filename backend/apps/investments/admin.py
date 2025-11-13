"""
Investment admin configuration for SurplusClaims Investment Platform
"""

from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum, Avg, Count
from django.urls import reverse
from django.utils.safestring import mark_safe

from .models import Investment, InvestmentReturn, InvestmentStrategy


@admin.register(InvestmentStrategy)
class InvestmentStrategyAdmin(admin.ModelAdmin):
    """Admin configuration for Investment Strategy"""
    list_display = [
        'name', 'risk_level', 'min_amount', 'projected_roi_min',
        'projected_roi_max', 'is_active', 'created_at'
    ]
    list_filter = ['risk_level', 'is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['name']

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'risk_level')
        }),
        ('Financial Details', {
            'fields': (
                'min_amount', 'max_amount', 'projected_roi_min',
                'projected_roi_max', 'duration_months'
            )
        }),
        ('Settings', {
            'fields': ('is_active',)
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


class InvestmentReturnInline(admin.TabularInline):
    """Inline for Investment Returns"""
    model = InvestmentReturn
    extra = 0
    readonly_fields = ['id', 'created_at']
    fields = [
        'amount', 'return_type', 'status', 'created_at'
    ]


@admin.register(Investment)
class InvestmentAdmin(admin.ModelAdmin):
    """Admin configuration for Investment"""
    list_display = [
        'investment_id', 'user_email', 'investment_type', 'amount',
        'projected_return', 'status', 'roi_display', 'created_at'
    ]
    list_filter = [
        'status', 'investment_type', 'strategy', 'created_at', 'auto_renew'
    ]
    search_fields = [
        'investment_id', 'user__email', 'user__first_name', 'user__last_name'
    ]
    readonly_fields = [
        'id', 'investment_id', 'created_at', 'updated_at',
        'current_value', 'total_returns', 'net_profit', 'roi_percentage'
    ]
    ordering = ['-created_at']
    inlines = [InvestmentReturnInline]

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

    def roi_display(self, obj):
        """Display ROI with color coding"""
        roi = obj.roi_percentage
        if roi > 0:
            color = 'green'
        elif roi < 0:
            color = 'red'
        else:
            color = 'gray'

        return format_html(
            '<span style="color: {}">{:.2f}%</span>',
            color, roi
        )
    roi_display.short_description = 'ROI'

    fieldsets = (
        ('Investment Information', {
            'fields': (
                'user', 'investment_id', 'investment_type',
                'strategy', 'status'
            )
        }),
        ('Financial Details', {
            'fields': (
                'amount', 'projected_return', 'current_value',
                'total_returns', 'net_profit', 'roi_percentage'
            )
        }),
        ('Settings & Terms', {
            'fields': (
                'duration_months', 'interest_rate', 'auto_renew',
                'notes'
            )
        }),
        ('Metadata', {
            'fields': (
                'id', 'created_at', 'updated_at', 'matures_at'
            ),
            'classes': ('collapse',)
        })
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'user', 'strategy'
        ).annotate(
            total_returns_amount=Sum('returns__amount')
        )

    def has_change_permission(self, request, obj=None):
        """Only allow changing investments if user is staff"""
        return request.user.is_staff

    def has_delete_permission(self, request, obj=None):
        """Only allow deleting investments if user is superuser"""
        return request.user.is_superuser


@admin.register(InvestmentReturn)
class InvestmentReturnAdmin(admin.ModelAdmin):
    """Admin configuration for Investment Returns"""
    list_display = [
        'id', 'investment_info', 'amount', 'return_type',
        'status', 'created_at'
    ]
    list_filter = [
        'return_type', 'status', 'created_at'
    ]
    search_fields = [
        'investment__investment_id', 'investment__user__email'
    ]
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-created_at']

    def investment_info(self, obj):
        """Display investment info with link"""
        if obj.investment:
            return format_html(
                '<a href="/admin/investments/investment/{}/change/">{} - {}</a>',
                obj.investment.id,
                obj.investment.investment_id,
                obj.investment.user.email
            )
        return '-'
    investment_info.short_description = 'Investment'

    fieldsets = (
        ('Return Information', {
            'fields': (
                'investment', 'amount', 'return_type',
                'status'
            )
        }),
        ('Details', {
            'fields': ('notes',)
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'investment', 'investment__user'
        )

    def has_add_permission(self, request):
        """Only allow adding returns if user is staff"""
        return request.user.is_staff

    def has_change_permission(self, request, obj=None):
        """Only allow changing returns if user is staff"""
        return request.user.is_staff


# Customize admin site headers
admin.site.site_header = "SurplusClaims Investment Platform Admin"
admin.site.site_title = "SurplusClaims Admin"
admin.site.index_title = "Welcome to SurplusClaims Investment Platform Administration"


# Admin actions
@admin.action(description='Mark selected investments as completed')
def mark_as_completed(modeladmin, request, queryset):
    """Mark selected investments as completed"""
    updated = queryset.update(status='completed')
    modeladmin.message_user(
        request,
        f'{updated} investments were successfully marked as completed.'
    )


@admin.action(description='Recalculate current values')
def recalculate_values(modeladmin, request, queryset):
    """Recalculate current values for selected investments"""
    updated = 0
    for investment in queryset:
        investment.calculate_current_value()
        investment.save()
        updated += 1

    modeladmin.message_user(
        request,
        f'Current values recalculated for {updated} investments.'
    )


# Add actions to Investment admin
InvestmentAdmin.actions = [mark_as_completed, recalculate_values]