"""
Investment serializers for SurplusClaims Investment Platform
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.db import models
from decimal import Decimal
from datetime import datetime, timedelta

from .models import Investment, InvestmentReturn, InvestmentStrategy

User = get_user_model()


class InvestmentStrategySerializer(serializers.ModelSerializer):
    """Serializer for Investment Strategy"""

    class Meta:
        model = InvestmentStrategy
        fields = [
            'id', 'name', 'description', 'risk_level', 'min_amount',
            'max_amount', 'projected_roi_min', 'projected_roi_max',
            'duration_months', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class InvestmentReturnSerializer(serializers.ModelSerializer):
    """Serializer for Investment Returns"""

    class Meta:
        model = InvestmentReturn
        fields = [
            'id', 'investment', 'amount', 'return_type', 'status',
            'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class InvestmentSerializer(serializers.ModelSerializer):
    """Basic serializer for Investment"""
    user_email = serializers.EmailField(source='user.email', read_only=True)
    strategy_name = serializers.CharField(source='strategy.name', read_only=True)
    roi_percentage = serializers.SerializerMethodField()

    class Meta:
        model = Investment
        fields = [
            'id', 'investment_id', 'user', 'user_email', 'investment_type',
            'strategy', 'strategy_name', 'amount', 'projected_return',
            'current_value', 'status', 'roi_percentage', 'duration_months',
            'interest_rate', 'auto_renew', 'created_at', 'updated_at', 'matures_at'
        ]
        read_only_fields = [
            'id', 'investment_id', 'user', 'current_value',
            'created_at', 'updated_at', 'matures_at'
        ]

    def get_roi_percentage(self, obj):
        """Calculate ROI percentage"""
        if obj.amount > 0:
            return float(((obj.current_value - obj.amount) / obj.amount) * 100)
        return 0.0


class InvestmentDetailSerializer(InvestmentSerializer):
    """Detailed serializer for Investment with returns"""
    returns = InvestmentReturnSerializer(many=True, read_only=True)
    total_returns_amount = serializers.SerializerMethodField()
    net_profit = serializers.SerializerMethodField()

    class Meta(InvestmentSerializer.Meta):
        fields = InvestmentSerializer.Meta.fields + [
            'returns', 'total_returns_amount', 'net_profit', 'notes'
        ]

    def get_total_returns_amount(self, obj):
        """Calculate total returns amount"""
        total = obj.returns.aggregate(
            total=models.Sum('amount')
        )['total'] or Decimal('0.00')
        return float(total)

    def get_net_profit(self, obj):
        """Calculate net profit"""
        total_returns = self.get_total_returns_amount(obj)
        return float(total_returns - obj.amount)


class InvestmentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating new investments"""

    class Meta:
        model = Investment
        fields = [
            'investment_type', 'strategy', 'amount', 'duration_months',
            'interest_rate', 'auto_renew', 'notes'
        ]

    def validate_amount(self, value):
        """Validate investment amount"""
        if value <= 0:
            raise serializers.ValidationError("Investment amount must be greater than 0.")

        # Check against strategy limits if strategy is provided
        strategy_id = self.initial_data.get('strategy')
        if strategy_id:
            try:
                strategy = InvestmentStrategy.objects.get(id=strategy_id, is_active=True)
                if value < strategy.min_amount:
                    raise serializers.ValidationError(
                        f"Minimum investment amount for this strategy is ${strategy.min_amount}."
                    )
                if strategy.max_amount and value > strategy.max_amount:
                    raise serializers.ValidationError(
                        f"Maximum investment amount for this strategy is ${strategy.max_amount}."
                    )
            except InvestmentStrategy.DoesNotExist:
                raise serializers.ValidationError("Invalid investment strategy.")

        return value

    def validate_strategy(self, value):
        """Validate investment strategy"""
        if value and not value.is_active:
            raise serializers.ValidationError("This investment strategy is not active.")
        return value

    def create(self, validated_data):
        """Create investment with user and generated fields"""
        user = self.context['request'].user

        # Generate unique investment ID
        from apps.utils.utils import generate_unique_id
        investment_id = generate_unique_id(prefix='INV', length=12)

        # Calculate projected return based on strategy or custom rate
        amount = validated_data['amount']
        strategy = validated_data.get('strategy')
        duration_months = validated_data.get('duration_months', 12)

        if strategy:
            # Use strategy's projected ROI
            projected_roi = (strategy.projected_roi_min + strategy.projected_roi_max) / 2
            projected_return = amount * (1 + (projected_roi / 100) * (duration_months / 12))
        else:
            # Use custom interest rate
            interest_rate = validated_data.get('interest_rate', 5.0)
            projected_return = amount * (1 + (interest_rate / 100) * (duration_months / 12))

        # Set maturity date
        matures_at = datetime.now() + timedelta(days=duration_months * 30)

        investment = Investment.objects.create(
            user=user,
            investment_id=investment_id,
            projected_return=projected_return,
            current_value=amount,
            matures_at=matures_at,
            **validated_data
        )

        return investment


class InvestmentUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating investments (limited fields)"""

    class Meta:
        model = Investment
        fields = ['auto_renew', 'notes']

    def validate(self, data):
        """Validate that user can only update certain fields"""
        instance = self.instance

        # Don't allow updates to completed or failed investments
        if instance.status in ['completed', 'failed']:
            raise serializers.ValidationError(
                "Cannot update completed or failed investments."
            )

        return data


class BulkInvestmentCreateSerializer(serializers.Serializer):
    """Serializer for bulk investment creation"""
    investments = InvestmentCreateSerializer(many=True)

    def validate_investments(self, value):
        """Validate bulk investments"""
        if len(value) > 10:
            raise serializers.ValidationError("Cannot create more than 10 investments at once.")

        total_amount = sum(inv['amount'] for inv in value)
        user = self.context['request'].user

        # Check user's available balance (would need integration with payment system)
        # For now, just implement basic validation
        if total_amount > 100000:  # Example limit
            raise serializers.ValidationError(
                f"Total investment amount ${total_amount} exceeds maximum limit."
            )

        return value

    def create(self, validated_data):
        """Create multiple investments"""
        user = self.context['request'].user
        investments_data = validated_data['investments']
        created_investments = []

        for investment_data in investments_data:
            serializer = InvestmentCreateSerializer(
                data=investment_data,
                context=self.context
            )
            serializer.is_valid(raise_exception=True)
            investment = serializer.save()
            created_investments.append(investment)

        return created_investments


class InvestmentPerformanceSerializer(serializers.Serializer):
    """Serializer for investment performance data"""
    period = serializers.CharField()
    invested_amount = serializers.DecimalField(max_digits=15, decimal_places=2)
    returned_amount = serializers.DecimalField(max_digits=15, decimal_places=2)
    roi_percentage = serializers.FloatField()
    investments_count = serializers.IntegerField()


class InvestmentDashboardSerializer(serializers.Serializer):
    """Serializer for investment dashboard data"""
    total_investments = serializers.IntegerField()
    active_investments = serializers.IntegerField()
    total_invested = serializers.DecimalField(max_digits=15, decimal_places=2)
    pending_investments = serializers.IntegerField()
    portfolio_value = serializers.DecimalField(max_digits=15, decimal_places=2)
    total_returns = serializers.DecimalField(max_digits=15, decimal_places=2)
    average_roi = serializers.FloatField()
    recent_investments = InvestmentSerializer(many=True)
    top_performing_strategies = InvestmentStrategySerializer(many=True)