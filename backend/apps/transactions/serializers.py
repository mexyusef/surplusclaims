"""
Transaction serializers for SurplusClaims Investment Platform
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from decimal import Decimal
from datetime import datetime, timedelta

from .models import Transaction, TransactionCategory, PaymentMethod, Wallet, BankAccount

User = get_user_model()


class TransactionCategorySerializer(serializers.ModelSerializer):
    """Serializer for Transaction Category"""

    class Meta:
        model = TransactionCategory
        fields = [
            'id', 'name', 'description', 'icon', 'color',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PaymentMethodSerializer(serializers.ModelSerializer):
    """Serializer for Payment Method (simplified for views)"""

    class Meta:
        model = PaymentMethod
        fields = [
            'id', 'method_type', 'card_type', 'last_four',
            'expiry_month', 'expiry_year', 'is_default', 'is_active'
        ]
        read_only_fields = ['id']


class TransactionSerializer(serializers.ModelSerializer):
    """Basic serializer for Transaction"""
    user_email = serializers.EmailField(source='user.email', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    transaction_type_display = serializers.CharField(source='get_transaction_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Transaction
        fields = [
            'id', 'transaction_id', 'user', 'user_email', 'transaction_type',
            'transaction_type_display', 'amount', 'fee', 'net_amount',
            'status', 'status_display', 'category', 'category_name',
            'payment_method', 'reference', 'description', 'notes',
            'created_at', 'updated_at', 'processed_at', 'completed_at'
        ]
        read_only_fields = [
            'id', 'transaction_id', 'user', 'net_amount',
            'created_at', 'updated_at', 'processed_at', 'completed_at'
        ]


class TransactionDetailSerializer(TransactionSerializer):
    """Detailed serializer for Transaction with related objects"""
    investment_details = serializers.SerializerMethodField()
    payment_method_details = serializers.SerializerMethodField()

    class Meta(TransactionSerializer.Meta):
        fields = TransactionSerializer.Meta.fields + [
            'investment_details', 'payment_method_details',
            'external_transaction_id', 'admin_notes', 'requires_approval',
            'approved_by', 'approved_at', 'gateway_transaction_id',
            'gateway_response'
        ]

    def get_investment_details(self, obj):
        """Get investment details if transaction is related to an investment"""
        if obj.investment:
            return {
                'investment_id': obj.investment.investment_id,
                'strategy': obj.investment.strategy.name if obj.investment.strategy else None,
                'amount': obj.investment.amount,
                'status': obj.investment.status
            }
        return None

    def get_payment_method_details(self, obj):
        """Get payment method details"""
        if obj.payment_method:
            return {
                'type': obj.get_payment_method_display(),
                'details': obj.payment_method
            }
        return None


class TransactionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new transactions"""

    class Meta:
        model = Transaction
        fields = [
            'transaction_type', 'amount', 'payment_method',
            'category', 'reference', 'description', 'notes'
        ]

    def validate_amount(self, value):
        """Validate transaction amount"""
        if value <= 0:
            raise serializers.ValidationError("Transaction amount must be greater than 0.")

        # Add additional validation based on transaction type
        transaction_type = self.initial_data.get('transaction_type')
        if transaction_type == 'withdrawal':
            # Check if user has sufficient balance (simplified)
            pass  # Would integrate with wallet/balance system

        return value

    def validate_payment_method(self, value):
        """Validate payment method"""
        # Add validation to ensure payment method is available for the transaction type
        return value

    def create(self, validated_data):
        """Create transaction with user and generated fields"""
        user = self.context['request']. user

        # Calculate fee (simplified - would use TransactionFee model)
        fee = Decimal('0.00')
        if validated_data.get('transaction_type') in ['withdrawal', 'investment']:
            fee = validated_data['amount'] * Decimal('0.025')  # 2.5% fee
            fee = max(fee, Decimal('1.00'))  # Minimum $1 fee

        transaction = Transaction.objects.create(
            user=user,
            fee=fee,
            **validated_data
        )

        return transaction


class WalletSerializer(serializers.ModelSerializer):
    """Serializer for User Wallet"""
    user_email = serializers.EmailField(source='user.email', read_only=True)
    transaction_count = serializers.SerializerMethodField()

    class Meta:
        model = Wallet
        fields = [
            'id', 'user', 'user_email', 'balance', 'is_frozen',
            'freeze_reason', 'created_at', 'updated_at', 'transaction_count'
        ]
        read_only_fields = ['id', 'user', 'balance', 'created_at', 'updated_at']

    def get_transaction_count(self, obj):
        """Get total transaction count for the user"""
        return obj.user.transactions.count()


class BankAccountSerializer(serializers.ModelSerializer):
    """Serializer for User Bank Accounts"""
    masked_account_number = serializers.SerializerMethodField()

    class Meta:
        model = BankAccount
        fields = [
            'id', 'account_name', 'account_type', 'bank_name',
            'masked_account_number', 'routing_number', 'is_verified',
            'is_primary', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'is_verified'
        ]

    def get_masked_account_number(self, obj):
        """Return masked account number"""
        if obj.account_number:
            return f"****{obj.account_number[-4:]}"
        return ""

    def validate(self, data):
        """Validate bank account data"""
        # Ensure only one primary account
        if data.get('is_primary', False):
            existing_primary = BankAccount.objects.filter(
                user=self.context['request'].user,
                is_primary=True
            ).exclude(id=self.instance.id if self.instance else None)

            if existing_primary.exists():
                raise serializers.ValidationError(
                    "You already have a primary bank account."
                )

        return data


class TransactionFeeSerializer(serializers.Serializer):
    """Serializer for transaction fee calculation"""
    transaction_type = serializers.ChoiceField(choices=Transaction.TRANSACTION_TYPES)
    payment_method = serializers.CharField(max_length=20)
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)

    def validate(self, data):
        """Calculate transaction fee"""
        transaction_type = data['transaction_type']
        payment_method = data['payment_method']
        amount = data['amount']

        # Simplified fee calculation
        fee = Decimal('0.00')

        if transaction_type in ['withdrawal', 'investment']:
            if payment_method in ['credit_card', 'debit_card']:
                fee = amount * Decimal('0.029') + Decimal('0.30')  # 2.9% + $0.30
            elif payment_method == 'bank_transfer':
                fee = Decimal('5.00')  # Fixed $5 fee
            else:
                fee = amount * Decimal('0.025')  # 2.5% for other methods

        data['calculated_fee'] = fee.quantize(Decimal('0.01'))
        data['net_amount'] = (amount - fee).quantize(Decimal('0.01'))

        return data


class TransactionAnalyticsSerializer(serializers.Serializer):
    """Serializer for transaction analytics data"""
    period = serializers.CharField()
    total_transactions = serializers.IntegerField()
    total_amount = serializers.DecimalField(max_digits=15, decimal_places=2)
    transaction_types = serializers.DictField()
    payment_methods = serializers.DictField()
    success_rate = serializers.FloatField()


class DashboardStatsSerializer(serializers.Serializer):
    """Serializer for dashboard statistics"""
    total_transactions = serializers.IntegerField()
    pending_transactions = serializers.IntegerField()
    completed_transactions = serializers.IntegerField()
    total_volume = serializers.DecimalField(max_digits=15, decimal_places=2)
    monthly_total = serializers.DecimalField(max_digits=15, decimal_places=2)
    success_rate = serializers.FloatField()
    average_transaction_value = serializers.DecimalField(max_digits=12, decimal_places=2)