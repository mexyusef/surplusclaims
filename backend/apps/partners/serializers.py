"""
Partner serializers for SurplusClaims Investment Platform
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from decimal import Decimal
from datetime import datetime, timedelta

from .models import (
    Partner, PartnerCommission, PartnerProgram, Referral,
    CommissionPayment, PartnerPerformance
)

User = get_user_model()


class PartnerProgramSerializer(serializers.ModelSerializer):
    """Serializer for Partner Program"""

    class Meta:
        model = PartnerProgram
        fields = [
            'id', 'name', 'description', 'commission_rate',
            'requirements', 'benefits', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PartnerCommissionSerializer(serializers.ModelSerializer):
    """Serializer for Partner Commission"""
    partner_name = serializers.CharField(source='partner.company_name', read_only=True)
    commission_type_display = serializers.CharField(source='get_commission_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = PartnerCommission
        fields = [
            'id', 'partner', 'partner_name', 'amount', 'commission_type',
            'commission_type_display', 'status', 'status_display',
            'description', 'referral', 'created_at', 'updated_at', 'paid_at'
        ]
        read_only_fields = [
            'id', 'partner', 'created_at', 'updated_at', 'paid_at'
        ]


class PartnerSerializer(serializers.ModelSerializer):
    """Basic serializer for Partner"""
    user_email = serializers.EmailField(source='user.email', read_only=True)
    program_name = serializers.CharField(source='program.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    tier_display = serializers.CharField(source='get_tier_display', read_only=True)
    partner_type_display = serializers.CharField(source='get_partner_type_display', read_only=True)
    commission_owed = serializers.SerializerMethodField()

    class Meta:
        model = Partner
        fields = [
            'id', 'partner_id', 'user', 'user_email', 'partner_code',
            'company_name', 'program', 'program_name', 'partner_type',
            'partner_type_display', 'status', 'status_display', 'tier',
            'tier_display', 'commission_rate', 'total_referrals',
            'active_referrals', 'total_commission', 'paid_commission',
            'pending_commission', 'commission_owed', 'is_verified',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'partner_id', 'user', 'partner_code',
            'total_referrals', 'active_referrals', 'total_commission',
            'paid_commission', 'pending_commission', 'created_at', 'updated_at'
        ]

    def get_commission_owed(self, obj):
        """Calculate commission owed"""
        return float(obj.total_commission - obj.paid_commission)


class PartnerDetailSerializer(PartnerSerializer):
    """Detailed serializer for Partner with additional fields"""
    commissions = PartnerCommissionSerializer(many=True, read_only=True)
    referral_stats = serializers.SerializerMethodField()
    performance_summary = serializers.SerializerMethodField()

    class Meta(PartnerSerializer.Meta):
        fields = PartnerSerializer.Meta.fields + [
            'business_name', 'phone_number', 'website', 'address',
            'base_commission_rate', 'performance_bonus_rate',
            'monthly_referral_limit', 'can_create_sub_partners',
            'parent_partner', 'verification_documents',
            'verified_at', 'verified_by', 'last_activity', 'notes',
            'commissions', 'referral_stats', 'performance_summary'
        ]

    def get_referral_stats(self, obj):
        """Get referral statistics"""
        referrals = obj.referrals.all()
        return {
            'total_referrals': referrals.count(),
            'pending_referrals': referrals.filter(status='pending').count(),
            'confirmed_referrals': referrals.filter(status='confirmed').count(),
            'converted_referrals': referrals.filter(status='converted').count(),
            'conversion_rate': (
                referrals.filter(status='converted').count() / referrals.count() * 100
                if referrals.count() > 0 else 0
            )
        }

    def get_performance_summary(self, obj):
        """Get performance summary"""
        performance_records = obj.performance_records.all()
        if performance_records.exists():
            latest = performance_records.first()
            return {
                'period_type': latest.period_type,
                'period_start': latest.period_start,
                'period_end': latest.period_end,
                'new_referrals': latest.new_referrals,
                'converted_referrals': latest.converted_referrals,
                'conversion_rate': float(latest.conversion_rate),
                'total_investment_value': float(latest.total_investment_value),
                'commission_earned': float(latest.commission_earned)
            }
        return None


class PartnerCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new partner profiles"""

    class Meta:
        model = Partner
        fields = [
            'company_name', 'partner_type', 'phone_number', 'website',
            'address', 'program'
        ]

    def validate_company_name(self, value):
        """Validate company name"""
        if len(value.strip()) < 2:
            raise serializers.ValidationError("Company name must be at least 2 characters long.")
        return value.strip()

    def validate_phone_number(self, value):
        """Validate phone number"""
        if value and len(value.strip()) < 10:
            raise serializers.ValidationError("Phone number must be at least 10 digits long.")
        return value.strip() if value else ""

    def validate_program(self, value):
        """Validate program is active"""
        if value and not value.is_active:
            raise serializers.ValidationError("Selected partner program is not active.")
        return value

    def create(self, validated_data):
        """Create partner profile with user and generated fields"""
        user = self.context['request'].user

        # Check if user already has a partner profile
        if Partner.objects.filter(user=user).exists():
            raise serializers.ValidationError(
                "You already have a partner profile."
            )

        partner = Partner.objects.create(
            user=user,
            **validated_data
        )

        return partner


class ReferralSerializer(serializers.ModelSerializer):
    """Serializer for Referral"""
    partner_name = serializers.CharField(source='partner.company_name', read_only=True)
    referral_type_display = serializers.CharField(source='get_referral_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Referral
        fields = [
            'id', 'partner', 'partner_name', 'referral_code', 'user',
            'email', 'name', 'referral_type', 'referral_type_display',
            'status', 'status_display', 'commission_amount',
            'commission_rate', 'commission_paid', 'commission_paid_at',
            'converted_at', 'conversion_value', 'conversion_type',
            'created_at', 'updated_at', 'expires_at'
        ]
        read_only_fields = [
            'id', 'partner', 'referral_code', 'user', 'commission_amount',
            'commission_rate', 'commission_paid', 'commission_paid_at',
            'converted_at', 'conversion_value', 'conversion_type',
            'created_at', 'updated_at', 'expires_at'
        ]


class CommissionPaymentSerializer(serializers.ModelSerializer):
    """Serializer for Commission Payment"""
    partner_name = serializers.CharField(source='partner.company_name', read_only=True)
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = CommissionPayment
        fields = [
            'id', 'partner', 'partner_name', 'amount', 'payment_method',
            'payment_method_display', 'status', 'status_display',
            'payment_reference', 'transaction_id', 'period_start',
            'period_end', 'processed_by', 'processed_at', 'paid_at',
            'bank_name', 'account_name', 'account_number', 'routing_number',
            'notes', 'admin_notes', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'partner', 'payment_reference', 'processed_by',
            'processed_at', 'paid_at', 'created_at', 'updated_at'
        ]


class PartnerPerformanceSerializer(serializers.ModelSerializer):
    """Serializer for Partner Performance"""
    partner_name = serializers.CharField(source='partner.company_name', read_only=True)

    class Meta:
        model = PartnerPerformance
        fields = [
            'id', 'partner', 'partner_name', 'period_type', 'period_start',
            'period_end', 'new_referrals', 'converted_referrals',
            'conversion_rate', 'total_investment_value', 'commission_earned',
            'referral_rank', 'commission_rank', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'partner', 'created_at', 'updated_at'
        ]


class PartnerStatsSerializer(serializers.Serializer):
    """Serializer for partner statistics"""
    partner_id = serializers.CharField()
    company_name = serializers.CharField()
    status = serializers.CharField()
    program = serializers.CharField()
    commission_rate = serializers.FloatField()
    total_commissions = serializers.FloatField()
    paid_commissions = serializers.FloatField()
    pending_commissions = serializers.FloatField()
    total_referrals = serializers.IntegerField()
    active_referrals = serializers.IntegerField()
    commission_breakdown = serializers.DictField()


class PartnerAnalyticsSerializer(serializers.Serializer):
    """Serializer for partner analytics data"""
    monthly_analytics = serializers.ListField()
    referral_data = serializers.DictField()
    commission_types = serializers.ListField()
    performance_metrics = serializers.DictField()


class DashboardPartnerSerializer(serializers.ModelSerializer):
    """Lightweight serializer for partner dashboard"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    tier_display = serializers.CharField(source='get_tier_display', read_only=True)

    class Meta:
        model = Partner
        fields = [
            'id', 'partner_id', 'company_name', 'status', 'status_display',
            'tier', 'tier_display', 'commission_rate', 'total_referrals',
            'total_commission', 'created_at', 'updated_at'
        ]


class ReferralCreateSerializer(serializers.Serializer):
    """Serializer for creating referrals"""
    email = serializers.EmailField()
    name = serializers.CharField(max_length=100)
    referral_type = serializers.ChoiceField(choices=Referral.REFERRAL_TYPES)
    custom_message = serializers.CharField(max_length=500, required=False)

    def validate_email(self, value):
        """Validate email is not already referred"""
        user = self.context['request'].user
        try:
            partner = Partner.objects.get(user=user)
        except Partner.DoesNotExist:
            raise serializers.ValidationError("Partner profile not found.")

        if Referral.objects.filter(email=value, partner=partner).exists():
            raise serializers.ValidationError("This email has already been referred.")

        return value

    def create(self, validated_data):
        """Create referral"""
        user = self.context['request'].user
        partner = Partner.objects.get(user=user)

        # Generate referral code
        import secrets
        import string
        referral_code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(12))

        referral = Referral.objects.create(
            partner=partner,
            referral_code=referral_code,
            email=validated_data['email'],
            name=validated_data['name'],
            referral_type=validated_data['referral_type'],
            expires_at=timezone.now() + timedelta(days=90)
        )

        return referral


class CommissionEstimateSerializer(serializers.Serializer):
    """Serializer for commission estimates"""
    referral_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    referral_type = serializers.ChoiceField(choices=Referral.REFERRAL_TYPES)
    commission_rate = serializers.DecimalField(max_digits=5, decimal_places=4, required=False)

    def validate_referral_amount(self, value):
        """Validate referral amount"""
        if value <= 0:
            raise serializers.ValidationError("Referral amount must be greater than 0.")
        return value

    def calculate_commission(self, validated_data):
        """Calculate estimated commission"""
        referral_amount = validated_data['referral_amount']
        commission_rate = validated_data.get('commission_rate', Decimal('0.05'))  # 5% default

        commission_amount = referral_amount * commission_rate

        return {
            'referral_amount': float(referral_amount),
            'commission_rate': float(commission_rate),
            'estimated_commission': float(commission_amount),
            'net_payout': float(commission_amount * Decimal('0.9'))  # 90% after fees
        }