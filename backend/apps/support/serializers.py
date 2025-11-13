"""
Support serializers for SurplusClaims Investment Platform
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    SupportTicket, TicketMessage, FAQ, KnowledgeBase,
    SupportCategory, TicketFeedback
)

User = get_user_model()


class SupportCategorySerializer(serializers.ModelSerializer):
    """Serializer for Support Category"""

    class Meta:
        model = SupportCategory
        fields = [
            'id', 'name', 'description', 'icon', 'color',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class FAQSerializer(serializers.ModelSerializer):
    """Serializer for FAQ"""
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = FAQ
        fields = [
            'id', 'category', 'category_name', 'question', 'answer',
            'order', 'is_published', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class KnowledgeBaseSerializer(serializers.ModelSerializer):
    """Serializer for Knowledge Base articles"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    difficulty_level_display = serializers.CharField(source='get_difficulty_level_display', read_only=True)

    class Meta:
        model = KnowledgeBase
        fields = [
            'id', 'category', 'category_name', 'title', 'slug', 'content',
            'summary', 'difficulty_level', 'difficulty_level_display',
            'is_published', 'view_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'view_count', 'created_at', 'updated_at']


class TicketMessageSerializer(serializers.ModelSerializer):
    """Serializer for Ticket Messages"""
    sender_name = serializers.CharField(source='sender_name', read_only=True)
    sender_email = serializers.EmailField(source='sender.email', read_only=True)

    class Meta:
        model = TicketMessage
        fields = [
            'id', 'sender', 'sender_name', 'sender_email', 'message_type',
            'content', 'has_attachments', 'is_internal', 'is_visible_to_user',
            'created_at', 'updated_at', 'edited_at'
        ]
        read_only_fields = [
            'id', 'sender', 'created_at', 'updated_at', 'edited_at'
        ]


class SupportTicketSerializer(serializers.ModelSerializer):
    """Basic serializer for Support Ticket"""
    user_email = serializers.EmailField(source='user.email', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    message_count = serializers.SerializerMethodField()

    class Meta:
        model = SupportTicket
        fields = [
            'id', 'ticket_id', 'user', 'user_email', 'subject',
            'category', 'category_name', 'priority', 'priority_display',
            'status', 'status_display', 'assigned_to', 'assigned_to_name',
            'created_at', 'updated_at', 'resolved_at', 'closed_at',
            'last_response_at', 'message_count'
        ]
        read_only_fields = [
            'id', 'ticket_id', 'user', 'assigned_to',
            'created_at', 'updated_at', 'resolved_at', 'closed_at',
            'last_response_at'
        ]

    def get_message_count(self, obj):
        """Get total message count for the ticket"""
        return obj.messages.filter(is_visible_to_user=True).count()


class SupportTicketDetailSerializer(SupportTicketSerializer):
    """Detailed serializer for Support Ticket with messages"""
    messages = TicketMessageSerializer(many=True, read_only=True)
    attachments = serializers.SerializerMethodField()
    feedback = serializers.SerializerMethodField()

    class Meta(SupportTicketSerializer.Meta):
        fields = SupportTicketSerializer.Meta.fields + [
            'description', 'resolution', 'satisfaction_rating',
            'resolution_notes', 'tags', 'messages', 'attachments', 'feedback'
        ]

    def get_attachments(self, obj):
        """Get attachments for the ticket"""
        attachments = []
        for message in obj.messages.filter(is_visible_to_user=True):
            for attachment in message.attachments.all():
                attachments.append({
                    'id': attachment.id,
                    'filename': attachment.original_filename,
                    'file_size': attachment.file_size,
                    'mime_type': attachment.mime_type,
                    'uploaded_at': attachment.created_at
                })
        return attachments

    def get_feedback(self, obj):
        """Get feedback for the ticket"""
        try:
            feedback = obj.feedback
            return {
                'rating': feedback.rating,
                'comments': feedback.comments,
                'created_at': feedback.created_at
            }
        except TicketFeedback.DoesNotExist:
            return None


class SupportTicketCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new support tickets"""

    class Meta:
        model = SupportTicket
        fields = [
            'subject', 'description', 'category', 'priority', 'tags'
        ]

    def validate_subject(self, value):
        """Validate subject"""
        if len(value.strip()) < 3:
            raise serializers.ValidationError("Subject must be at least 3 characters long.")
        return value.strip()

    def validate_description(self, value):
        """Validate description"""
        if len(value.strip()) < 10:
            raise serializers.ValidationError("Description must be at least 10 characters long.")
        return value.strip()

    def validate_priority(self, value):
        """Validate priority - non-staff users cannot set urgent priority"""
        if value == 'urgent' and not self.context['request'].user.is_staff:
            raise serializers.ValidationError("Only staff can set urgent priority.")
        return value

    def create(self, validated_data):
        """Create support ticket with user and generated fields"""
        user = self.context['request'].user

        ticket = SupportTicket.objects.create(
            user=user,
            **validated_data
        )

        # Create initial message
        TicketMessage.objects.create(
            ticket=ticket,
            sender=user,
            message_type='user',
            content=validated_data['description']
        )

        return ticket


class TicketFeedbackSerializer(serializers.ModelSerializer):
    """Serializer for ticket feedback"""

    class Meta:
        model = TicketFeedback
        fields = ['ticket', 'rating', 'comments']
        read_only_fields = ['ticket']

    def validate_rating(self, value):
        """Validate rating"""
        if not 1 <= value <= 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value

    def validate_comments(self, value):
        """Validate comments"""
        if value and len(value.strip()) > 1000:
            raise serializers.ValidationError("Comments cannot exceed 1000 characters.")
        return value.strip() if value else ""


class SupportSearchSerializer(serializers.Serializer):
    """Serializer for support search results"""
    query = serializers.CharField(max_length=200)
    faqs = FAQSerializer(many=True, read_only=True)
    knowledge_base = KnowledgeBaseSerializer(many=True, read_only=True)
    total_results = serializers.IntegerField(read_only=True)


class SupportStatsSerializer(serializers.Serializer):
    """Serializer for support statistics"""
    total_tickets = serializers.IntegerField()
    open_tickets = serializers.IntegerField()
    closed_tickets = serializers.IntegerField()
    average_response_time = serializers.FloatField()
    ticket_breakdown = serializers.DictField()
    priority_breakdown = serializers.DictField()


class DashboardTicketSerializer(serializers.ModelSerializer):
    """Lightweight serializer for dashboard tickets"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)

    class Meta:
        model = SupportTicket
        fields = [
            'id', 'ticket_id', 'subject', 'status', 'status_display',
            'priority', 'priority_display', 'created_at', 'updated_at'
        ]


class QuickCreateTicketSerializer(serializers.Serializer):
    """Quick ticket creation serializer for common issues"""
    issue_type = serializers.ChoiceField(choices=[
        ('investment_question', 'Investment Question'),
        ('transaction_issue', 'Transaction Issue'),
        ('account_help', 'Account Help'),
        ('technical_support', 'Technical Support'),
    ])
    subject = serializers.CharField(max_length=200)
    description = serializers.CharField(max_length=1000)
    priority = serializers.ChoiceField(choices=SupportTicket.PRIORITY_CHOICES, default='medium')

    def create(self, validated_data):
        """Create ticket with predefined category based on issue type"""
        user = self.context['request'].user

        # Map issue types to categories
        category_mapping = {
            'investment_question': 'investment',
            'transaction_issue': 'transaction',
            'account_help': 'account',
            'technical_support': 'technical',
        }

        # Get or create category
        from .models import SupportCategory
        category_name = category_mapping.get(validated_data['issue_type'], 'general')
        category, _ = SupportCategory.objects.get_or_create(
            name=category_name.title(),
            defaults={'description': f'{category_name.title()} related issues'}
        )

        ticket = SupportTicket.objects.create(
            user=user,
            subject=validated_data['subject'],
            description=validated_data['description'],
            category=category,
            priority=validated_data['priority']
        )

        # Create initial message
        TicketMessage.objects.create(
            ticket=ticket,
            sender=user,
            message_type='user',
            content=validated_data['description']
        )

        return ticket