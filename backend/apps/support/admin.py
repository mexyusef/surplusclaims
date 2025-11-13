"""
Support admin configuration for SurplusClaims Investment Platform
"""

from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count, Avg
from django.urls import reverse
from django.utils.safestring import mark_safe

from .models import (
    SupportTicket, TicketMessage, TicketAttachment, SupportCategory,
    SupportResponseTemplate, SupportKnowledgeBase, FAQ, KnowledgeBase,
    TicketFeedback
)


@admin.register(SupportCategory)
class SupportCategoryAdmin(admin.ModelAdmin):
    """Admin configuration for Support Category"""
    list_display = [
        'name', 'description', 'icon', 'color_display', 'is_active', 'ticket_count'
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

    def ticket_count(self, obj):
        """Display number of tickets in this category"""
        count = obj.tickets.count()
        url = reverse('admin:support_supportticket_changelist') + f'?category__id__exact={obj.id}'
        return format_html('<a href="{}">{}</a>', url, count)
    ticket_count.short_description = 'Tickets'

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


class TicketAttachmentInline(admin.TabularInline):
    """Inline for Ticket Attachments"""
    model = TicketAttachment
    extra = 0
    readonly_fields = [
        'id', 'original_filename', 'file_size', 'mime_type',
        'uploaded_by', 'created_at'
    ]


class TicketMessageInline(admin.TabularInline):
    """Inline for Ticket Messages"""
    model = TicketMessage
    extra = 0
    readonly_fields = [
        'id', 'sender', 'message_type', 'created_at', 'edited_at'
    ]
    fields = [
        'id', 'sender', 'message_type', 'content', 'is_internal',
        'is_visible_to_user', 'created_at'
    ]


@admin.register(SupportTicket)
class SupportTicketAdmin(admin.ModelAdmin):
    """Admin configuration for Support Ticket"""
    list_display = [
        'ticket_id', 'user_email', 'subject', 'category_display',
        'priority_display', 'status_display', 'assigned_to',
        'created_at', 'last_response_at'
    ]
    list_filter = [
        'status', 'priority', 'category', 'assigned_to', 'created_at'
    ]
    search_fields = [
        'ticket_id', 'user__email', 'user__first_name', 'user__last_name',
        'subject', 'description'
    ]
    readonly_fields = [
        'id', 'ticket_id', 'user', 'created_at', 'updated_at',
        'resolved_at', 'closed_at', 'last_response_at'
    ]
    ordering = ['-created_at']
    inlines = [TicketMessageInline]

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

    def category_display(self, obj):
        """Display category with color coding"""
        if obj.category:
            return obj.category.name
        return obj.legacy_category or '-'
    category_display.short_description = 'Category'

    def priority_display(self, obj):
        """Display priority with color coding"""
        colors = {
            'low': 'green',
            'medium': 'orange',
            'high': 'red',
            'urgent': 'darkred'
        }
        color = colors.get(obj.priority, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_priority_display()
        )
    priority_display.short_description = 'Priority'

    def status_display(self, obj):
        """Display status with color coding"""
        colors = {
            'open': 'blue',
            'in_progress': 'orange',
            'pending_user': 'purple',
            'resolved': 'green',
            'closed': 'gray'
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_status_display()
        )
    status_display.short_description = 'Status'

    fieldsets = (
        ('Ticket Information', {
            'fields': (
                'user', 'ticket_id', 'subject', 'description'
            )
        }),
        ('Classification', {
            'fields': (
                'category', 'legacy_category', 'priority', 'status'
            )
        }),
        ('Assignment', {
            'fields': ('assigned_to',)
        }),
        ('Resolution', {
            'fields': (
                'resolution', 'satisfaction_rating', 'resolution_notes'
            )
        }),
        ('Metadata', {
            'fields': (
                'tags', 'created_at', 'updated_at', 'resolved_at',
                'closed_at', 'last_response_at'
            ),
            'classes': ('collapse',)
        })
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'user', 'category', 'assigned_to'
        )

    def has_change_permission(self, request, obj=None):
        """Only allow changing tickets if user is staff"""
        return request.user.is_staff


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    """Admin configuration for FAQ"""
    list_display = [
        'question', 'category', 'order', 'is_published', 'created_at'
    ]
    list_filter = ['category', 'is_published', 'created_at']
    search_fields = ['question', 'answer']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['category', 'order', 'created_at']

    fieldsets = (
        ('Basic Information', {
            'fields': ('category', 'question', 'answer')
        }),
        ('Settings', {
            'fields': ('order', 'is_published')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(KnowledgeBase)
class KnowledgeBaseAdmin(admin.ModelAdmin):
    """Admin configuration for Knowledge Base"""
    list_display = [
        'title', 'category', 'difficulty_level_display',
        'is_published', 'view_count', 'created_at'
    ]
    list_filter = [
        'category', 'difficulty_level', 'is_published', 'created_at'
    ]
    search_fields = ['title', 'content', 'summary']
    readonly_fields = ['id', 'view_count', 'created_at', 'updated_at']
    ordering = ['-created_at']

    def difficulty_level_display(self, obj):
        """Display difficulty level with color coding"""
        colors = {
            'beginner': 'green',
            'intermediate': 'orange',
            'advanced': 'red'
        }
        color = colors.get(obj.difficulty_level, 'black')
        return format_html(
            '<span style="color: {}">{}</span>',
            color, obj.get_difficulty_level_display()
        )
    difficulty_level_display.short_description = 'Difficulty'

    fieldsets = (
        ('Basic Information', {
            'fields': (
                'title', 'slug', 'category', 'summary', 'content'
            )
        }),
        ('Settings', {
            'fields': (
                'difficulty_level', 'is_published'
            )
        }),
        ('Analytics', {
            'fields': ('view_count',),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(TicketFeedback)
class TicketFeedbackAdmin(admin.ModelAdmin):
    """Admin configuration for Ticket Feedback"""
    list_display = [
        'ticket_id', 'user_email', 'rating', 'rating_stars',
        'comments_preview', 'created_at'
    ]
    list_filter = ['rating', 'created_at']
    search_fields = [
        'ticket__ticket_id', 'user__email', 'comments'
    ]
    readonly_fields = ['id', 'ticket', 'user', 'created_at', 'updated_at']
    ordering = ['-created_at']

    def ticket_id(self, obj):
        """Display ticket ID with link to ticket admin"""
        if obj.ticket:
            return format_html(
                '<a href="/admin/support/supportticket/{}/change/">{}</a>',
                obj.ticket.id, obj.ticket.ticket_id
            )
        return '-'
    ticket_id.short_description = 'Ticket'

    def user_email(self, obj):
        """Display user email with link to user admin"""
        if obj.user:
            return format_html(
                '<a href="/admin/authentication/user/{}/change/">{}</a>',
                obj.user.id, obj.user.email
            )
        return '-'
    user_email.short_description = 'User'

    def rating_stars(self, obj):
        """Display rating as stars"""
        stars = '★' * obj.rating + '☆' * (5 - obj.rating)
        return format_html(
            '<span style="color: gold; font-size: 16px;">{}</span>', stars
        )
    rating_stars.short_description = 'Rating'

    def comments_preview(self, obj):
        """Display preview of comments"""
        if obj.comments:
            preview = obj.comments[:100]
            if len(obj.comments) > 100:
                preview += '...'
            return preview
        return '-'
    comments_preview.short_description = 'Comments'

    fieldsets = (
        ('Feedback Information', {
            'fields': ('ticket', 'user', 'rating', 'comments')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def has_add_permission(self, request):
        """Prevent manual feedback creation"""
        return False


# Admin actions
@admin.action(description='Mark selected tickets as resolved')
def mark_tickets_resolved(modeladmin, request, queryset):
    """Mark selected tickets as resolved"""
    updated = queryset.filter(status__in=['open', 'in_progress']).update(
        status='resolved',
        resolved_at=timezone.now()
    )
    modeladmin.message_user(
        request,
        f'{updated} tickets were marked as resolved.'
    )


@admin.action(description='Assign selected tickets to me')
def assign_tickets_to_me(modeladmin, request, queryset):
    """Assign selected tickets to current user"""
    updated = queryset.filter(assigned_to__isnull=True).update(
        assigned_to=request.user
    )
    modeladmin.message_user(
        request,
        f'{updated} tickets were assigned to you.'
    )


# Add actions to SupportTicket admin
SupportTicketAdmin.actions = [mark_tickets_resolved, assign_tickets_to_me]


# Customize admin site headers
admin.site.site_header = "SurplusClaims Support Admin"
admin.site.site_title = "SurplusClaims Support"
admin.site.index_title = "Welcome to SurplusClaims Support Administration"