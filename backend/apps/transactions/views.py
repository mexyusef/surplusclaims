"""
Transaction views for SurplusClaims Investment Platform
"""

from rest_framework import status, permissions, viewsets, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListCreateAPIView, RetrieveUpdateAPIView
from rest_framework.pagination import PageNumberPagination
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, Q, Count, Avg
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page

from drf_spectacular.utils import extend_schema, OpenApiResponse

from .models import Transaction, TransactionCategory, PaymentMethod
from .serializers import (
    TransactionSerializer, TransactionDetailSerializer,
    TransactionCategorySerializer, PaymentMethodSerializer,
    TransactionCreateSerializer
)


class TransactionPagination(PageNumberPagination):
    """Custom pagination for transactions"""
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class TransactionViewSet(viewsets.ModelViewSet):
    """
    Transaction viewset for authenticated users
    """
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = TransactionPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'transaction_type', 'category', 'payment_method']
    search_fields = ['transaction_id', 'description', 'reference']
    ordering_fields = ['created_at', 'amount', 'status']
    ordering = ['-created_at']

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == 'create':
            return TransactionCreateSerializer
        elif self.action in ['retrieve', 'update', 'partial_update']:
            return TransactionDetailSerializer
        return TransactionSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @extend_schema(
        summary="List user transactions",
        description="Get list of user's transactions with filtering and pagination",
        responses={200: TransactionSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        summary="Create transaction",
        description="Create a new transaction",
        responses={201: TransactionDetailSerializer}
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)


class TransactionCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Transaction category viewset (read-only)
    """
    queryset = TransactionCategory.objects.filter(is_active=True)
    serializer_class = TransactionCategorySerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']

    @extend_schema(
        summary="List transaction categories",
        description="Get list of available transaction categories",
        responses={200: TransactionCategorySerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


class PaymentMethodViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Payment method viewset (read-only)
    """
    queryset = PaymentMethod.objects.filter(is_active=True)
    serializer_class = PaymentMethodSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']

    @extend_schema(
        summary="List payment methods",
        description="Get list of available payment methods",
        responses={200: PaymentMethodSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@cache_page(60 * 15)  # Cache for 15 minutes
def transaction_summary(request):
    """
    Get transaction summary statistics
    """
    user = request.user
    transactions = Transaction.objects.filter(user=user)

    # Calculate summary statistics
    total_deposits = transactions.filter(
        transaction_type='deposit'
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    total_withdrawals = transactions.filter(
        transaction_type='withdrawal'
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    total_investments = transactions.filter(
        transaction_type='investment'
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    total_returns = transactions.filter(
        transaction_type='return'
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Get recent transactions
    recent_transactions = transactions.order_by('-created_at')[:5]
    recent_data = TransactionSerializer(recent_transactions, many=True).data

    summary = {
        'total_deposits': float(total_deposits),
        'total_withdrawals': float(total_withdrawals),
        'total_investments': float(total_investments),
        'total_returns': float(total_returns),
        'net_flow': float(total_deposits - total_withdrawals),
        'total_transactions': transactions.count(),
        'pending_transactions': transactions.filter(status='pending').count(),
        'completed_transactions': transactions.filter(status='completed').count(),
        'failed_transactions': transactions.filter(status='failed').count(),
        'recent_transactions': recent_data,
        'transaction_breakdown': {
            transaction_type: {
                'count': transactions.filter(transaction_type=transaction_type).count(),
                'amount': float(transactions.filter(transaction_type=transaction_type).aggregate(
                    total=Sum('amount')
                )['total'] or 0)
            }
            for transaction_type in transactions.values_list('transaction_type', flat=True).distinct()
        }
    }

    return Response(summary)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def transaction_analytics(request):
    """
    Get transaction analytics data
    """
    user = request.user
    transactions = Transaction.objects.filter(user=user)

    # Monthly transaction data
    from datetime import timedelta
    from django.utils import timezone

    monthly_data = []
    for i in range(12):
        month_start = timezone.now().replace(day=1) - timedelta(days=30*i)
        month_end = month_start + timedelta(days=30)

        month_transactions = transactions.filter(
            created_at__gte=month_start,
            created_at__lt=month_end
        )

        deposits = month_transactions.filter(transaction_type='deposit').aggregate(
            total=Sum('amount')
        )['total'] or 0

        withdrawals = month_transactions.filter(transaction_type='withdrawal').aggregate(
            total=Sum('amount')
        )['total'] or 0

        monthly_data.append({
            'month': month_start.strftime('%Y-%m'),
            'deposits': float(deposits),
            'withdrawals': float(withdrawals),
            'net_flow': float(deposits - withdrawals),
            'transaction_count': month_transactions.count()
        })

    monthly_data.reverse()  # Most recent last

    # Category breakdown
    category_breakdown = []
    for category in TransactionCategory.objects.filter(is_active=True):
        category_transactions = transactions.filter(category=category)
        if category_transactions.exists():
            total_amount = category_transactions.aggregate(
                total=Sum('amount')
            )['total'] or 0

            category_breakdown.append({
                'category': category.name,
                'amount': float(total_amount),
                'count': category_transactions.count(),
                'transaction_types': list(
                    category_transactions.values_list('transaction_type', flat=True).distinct()
                )
            })

    return Response({
        'monthly_analytics': monthly_data,
        'category_breakdown': category_breakdown,
        'payment_method_usage': [
            {
                'method': method.name,
                'count': transactions.filter(payment_method=method).count(),
                'total_amount': float(transactions.filter(payment_method=method).aggregate(
                    total=Sum('amount')
                )['total'] or 0)
            }
            for method in PaymentMethod.objects.filter(is_active=True)
        ]
    })


class TransactionDashboardView(APIView):
    """
    Transaction dashboard data
    """
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        summary="Get transaction dashboard data",
        description="Get comprehensive transaction data for dashboard",
        responses={200: dict}
    )
    def get(self, request):
        user = request.user
        transactions = Transaction.objects.filter(user=user)

        # Recent transactions
        recent_transactions = transactions.order_by('-created_at')[:5]
        recent_data = TransactionSerializer(recent_transactions, many=True).data

        # Pending transactions
        pending_transactions = transactions.filter(status='pending').order_by('-created_at')[:5]
        pending_data = TransactionSerializer(pending_transactions, many=True).data

        # Quick stats
        stats = {
            'total_transactions': transactions.count(),
            'pending_transactions': transactions.filter(status='pending').count(),
            'monthly_total': float(transactions.filter(
                created_at__month=timezone.now().month,
                created_at__year=timezone.now().year
            ).aggregate(total=Sum('amount'))['total'] or 0)
        }

        return Response({
            'recent_transactions': recent_data,
            'pending_transactions': pending_data,
            'stats': stats
        })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_deposit(request):
    """
    Create a deposit transaction
    """
    serializer = TransactionCreateSerializer(data=request.data)
    if serializer.is_valid():
        # Ensure transaction_type is deposit
        validated_data = serializer.validated_data
        validated_data['transaction_type'] = 'deposit'
        validated_data['user'] = request.user

        # Generate transaction ID
        import secrets
        import string
        random_part = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(12))
        validated_data['transaction_id'] = f"DEP{random_part}"

        transaction = Transaction.objects.create(**validated_data)
        return Response(
            TransactionDetailSerializer(transaction).data,
            status=status.HTTP_201_CREATED
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_withdrawal(request):
    """
    Create a withdrawal transaction
    """
    serializer = TransactionCreateSerializer(data=request.data)
    if serializer.is_valid():
        # Ensure transaction_type is withdrawal
        validated_data = serializer.validated_data
        validated_data['transaction_type'] = 'withdrawal'
        validated_data['user'] = request.user

        # Generate transaction ID
        import secrets
        import string
        random_part = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(12))
        validated_data['transaction_id'] = f"WIT{random_part}"

        transaction = Transaction.objects.create(**validated_data)
        return Response(
            TransactionDetailSerializer(transaction).data,
            status=status.HTTP_201_CREATED
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)