"""
Support system models for SurplusClaims Investment Platform
"""

from django.db import models
from django.utils import timezone
import uuid

from apps.authentication.models import User


class SupportCategory(models.Model):
    """
    Support ticket categories
    """

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)
    color = models.CharField(max_length=7, default='#000000')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'support_categories'
        ordering = ['name']

    def __str__(self):
        return self.name


class FAQ(models.Model):
    """
    Frequently Asked Questions
    """

    category = models.ForeignKey(
        SupportCategory,
        on_delete=models.PROTECT,
        related_name='faqs',
        null=True,
        blank=True
    )
    question = models.CharField(max_length=500)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'faqs'
        ordering = ['order', 'created_at']

    def __str__(self):
        return self.question


class KnowledgeBase(models.Model):
    """
    Knowledge base articles
    """

    DIFFICULTY_LEVELS = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    category = models.ForeignKey(
        SupportCategory,
        on_delete=models.PROTECT,
        related_name='knowledge_articles',
        null=True,
        blank=True
    )
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    content = models.TextField()
    summary = models.TextField()
    difficulty_level = models.CharField(
        max_length=20,
        choices=DIFFICULTY_LEVELS,
        default='beginner'
    )
    is_published = models.BooleanField(default=False)
    view_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'knowledge_base'
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class TicketFeedback(models.Model):
    """
    Feedback for support tickets
    """

    ticket = models.OneToOneField(
        'SupportTicket',
        on_delete=models.CASCADE,
        related_name='feedback'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='ticket_feedback'
    )
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comments = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'ticket_feedback'

    def __str__(self):
        return f"Feedback for {self.ticket.ticket_number}"


class SupportTicket(models.Model):
    """
    Support tickets for user inquiries and issues
    """

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]

    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('pending_user', 'Pending User Response'),
        ('pending_internal', 'Pending Internal Review'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]

    CATEGORY_CHOICES = [
        ('general', 'General Inquiry'),
        ('investment', 'Investment Related'),
        ('transaction', 'Transaction Issue'),
        ('account', 'Account Issue'),
        ('technical', 'Technical Support'),
        ('verification', 'Verification Issue'),
        ('complaint', 'Complaint'),
        ('feature_request', 'Feature Request'),
        ('other', 'Other'),
    ]

    # Basic Information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='support_tickets')
    subject = models.CharField(max_length=200)
    description = models.TextField()

    # Classification
    category = models.ForeignKey(
        SupportCategory,
        on_delete=models.PROTECT,
        related_name='tickets',
        null=True,
        blank=True
    )
    legacy_category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default='general',
        help_text="Legacy category field"
    )
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')

    # Assignment
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tickets',
        limit_choices_to={'is_staff': True}
    )

    # Resolution
    resolution = models.TextField(blank=True)
    satisfaction_rating = models.IntegerField(
        null=True,
        blank=True,
        choices=[(i, i) for i in range(1, 6)]
    )
    resolution_notes = models.TextField(blank=True)

    # Metadata
    ticket_id = models.CharField(max_length=20, unique=True, editable=False)
    ticket_number = models.CharField(max_length=20, unique=True)  # Legacy field
    tags = models.CharField(max_length=200, blank=True, help_text="Comma-separated tags")

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    last_response_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'support_tickets'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['status', 'priority']),
            models.Index(fields=['assigned_to', 'status']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"#{self.ticket_number} - {self.subject}"

    def save(self, *args, **kwargs):
        if not self.ticket_id:
            self.ticket_id = self.generate_ticket_number()
        if not self.ticket_number:
            self.ticket_number = self.ticket_id
        super().save(*args, **kwargs)

    def generate_ticket_number(self):
        """Generate unique ticket number"""
        import random
        timestamp = timezone.now().strftime('%Y%m%d')
        random_num = random.randint(1000, 9999)
        return f"SUP{timestamp}{random_num}"

    @property
    def is_open(self):
        return self.status in ['open', 'in_progress', 'pending_user', 'pending_internal']

    @property
    def is_resolved(self):
        return self.status in ['resolved', 'closed']

    @property
    def tag_list(self):
        return [tag.strip() for tag in self.tags.split(',') if tag.strip()]

    def assign_to(self, user):
        """Assign ticket to support staff"""
        self.assigned_to = user
        if self.status == 'open':
            self.status = 'in_progress'
        self.save()

    def resolve(self, resolution, resolved_by=None):
        """Mark ticket as resolved"""
        self.status = 'resolved'
        self.resolution = resolution
        self.resolved_at = timezone.now()
        if resolved_by:
            self.assigned_to = resolved_by
        self.save()

    def close(self):
        """Close ticket"""
        self.status = 'closed'
        self.closed_at = timezone.now()
        self.save()


class TicketMessage(models.Model):
    """
    Messages within support tickets
    """

    MESSAGE_TYPES = [
        ('user', 'User Message'),
        ('staff', 'Staff Response'),
        ('system', 'System Notification'),
        ('internal', 'Internal Note'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='ticket_messages',
        null=True,
        blank=True
    )
    message_type = models.CharField(max_length=20, choices=MESSAGE_TYPES)
    content = models.TextField()

    # Attachments
    has_attachments = models.BooleanField(default=False)

    # Visibility
    is_internal = models.BooleanField(default=False)
    is_visible_to_user = models.BooleanField(default=True)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    edited_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'ticket_messages'
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['ticket', 'created_at']),
            models.Index(fields=['message_type']),
            models.Index(fields=['is_visible_to_user']),
        ]

    def __str__(self):
        return f"Message in #{self.ticket.ticket_number} - {self.get_message_type_display()}"

    @property
    def sender_name(self):
        if self.sender:
            return self.sender.full_name
        elif self.message_type == 'system':
            return 'System'
        else:
            return 'Unknown'


class TicketAttachment(models.Model):
    """
    File attachments for ticket messages
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    message = models.ForeignKey(TicketMessage, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='support_attachments/%Y/%m/')
    original_filename = models.CharField(max_length=255)
    file_size = models.PositiveIntegerField()
    mime_type = models.CharField(max_length=100)

    # Security
    is_scanned = models.BooleanField(default=False)
    scan_result = models.CharField(max_length=50, blank=True)

    # Metadata
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='uploaded_attachments'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'ticket_attachments'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.original_filename} - {self.message}"


class TicketCategory(models.Model):
    """
    Support ticket categories and subcategories
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')

    # Configuration
    icon = models.CharField(max_length=50, blank=True)
    color = models.CharField(max_length=20, blank=True)

    # Assignment Rules
    default_assignee = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='default_category_tickets',
        limit_choices_to={'is_staff': True}
    )
    auto_escalate_hours = models.PositiveIntegerField(null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'ticket_categories'
        ordering = ['sort_order', 'name']
        verbose_name_plural = 'Ticket Categories'

    def __str__(self):
        return self.name

    @property
    def full_name(self):
        if self.parent:
            return f"{self.parent.name} > {self.name}"
        return self.name


class SupportResponseTemplate(models.Model):
    """
    Pre-defined response templates for common issues
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    subject = models.CharField(max_length=200)
    content = models.TextField()

    # Classification
    category = models.CharField(max_length=20, choices=SupportTicket.CATEGORY_CHOICES)
    tags = models.CharField(max_length=200, blank=True)

    # Usage
    usage_count = models.PositiveIntegerField(default=0)
    last_used = models.DateTimeField(null=True, blank=True)

    # Status
    is_active = models.BooleanField(default=True)

    # Metadata
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_templates'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'support_response_templates'
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def tag_list(self):
        return [tag.strip() for tag in self.tags.split(',') if tag.strip()]

    def increment_usage(self):
        """Increment usage count"""
        self.usage_count += 1
        self.last_used = timezone.now()
        self.save(update_fields=['usage_count', 'last_used'])


class SupportKnowledgeBase(models.Model):
    """
    Knowledge base articles for common questions and issues
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    content = models.TextField()
    summary = models.TextField()

    # Classification
    category = models.CharField(max_length=20, choices=SupportTicket.CATEGORY_CHOICES)
    tags = models.CharField(max_length=200, blank=True)

    # Visibility
    is_published = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)

    # Analytics
    view_count = models.PositiveIntegerField(default=0)
    helpful_votes = models.PositiveIntegerField(default=0)
    not_helpful_votes = models.PositiveIntegerField(default=0)

    # Metadata
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_articles'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_viewed = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'support_knowledge_base'
        ordering = ['-is_featured', '-created_at']

    def __str__(self):
        return self.title

    @property
    def tag_list(self):
        return [tag.strip() for tag in self.tags.split(',') if tag.strip()]

    @property
    def helpful_score(self):
        total = self.helpful_votes + self.not_helpful_votes
        if total == 0:
            return 0
        return (self.helpful_votes / total) * 100

    def record_view(self):
        """Record a view of this article"""
        self.view_count += 1
        self.last_viewed = timezone.now()
        self.save(update_fields=['view_count', 'last_viewed'])

    def vote_helpful(self, helpful=True):
        """Record a helpful/not helpful vote"""
        if helpful:
            self.helpful_votes += 1
        else:
            self.not_helpful_votes += 1
        self.save(update_fields=['helpful_votes', 'not_helpful_votes'])