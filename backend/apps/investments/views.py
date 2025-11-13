"""
Investment views for SurplusClaims Investment Platform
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

from .models import Investment, InvestmentReturn, InvestmentStrategy
from .serializers import (
    InvestmentSerializer, InvestmentDetailSerializer, InvestmentReturnSerializer,
    InvestmentStrategySerializer, InvestmentCreateSerializer
)


class InvestmentPagination(PageNumberPagination):
    """Custom pagination for investments"""
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class InvestmentViewSet(viewsets.ModelViewSet):
    """
    Investment viewset for authenticated users
    """
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = InvestmentPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'investment_type', 'strategy']
    search_fields = ['investment_id', 'investment_type']
    ordering_fields = ['created_at', 'amount', 'projected_return', 'status']
    ordering = ['-created_at']

    def get_queryset(self):
        return Investment.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == 'create':
            return InvestmentCreateSerializer
        elif self.action in ['retrieve', 'update', 'partial_update']:
            return InvestmentDetailSerializer
        return InvestmentSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @extend_schema(
        summary="List user investments",
        description="Get list of user's investments with filtering and pagination",
        responses={200: InvestmentSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        summary="Create investment",
        description="Create a new investment",
        responses={201: InvestmentDetailSerializer}
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)

    @extend_schema(
        summary="Get investment details",
        description="Get detailed information about a specific investment",
        responses={200: InvestmentDetailSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)


class InvestmentStrategyViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Investment strategy viewset (read-only)
    """
    queryset = InvestmentStrategy.objects.filter(is_active=True)
    serializer_class = InvestmentStrategySerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description', 'risk_level']

    @extend_schema(
        summary="List investment strategies",
        description="Get list of available investment strategies",
        responses={200: InvestmentStrategySerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


class InvestmentReturnView(ListCreateAPIView):
    """
    Investment returns view
    """
    serializer_class = InvestmentReturnSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = InvestmentPagination

    def get_queryset(self):
        investment_id = self.kwargs.get('investment_id')
        if investment_id:
            return InvestmentReturn.objects.filter(
                investment__user=self.request.user,
                investment_id=investment_id
            )
        return InvestmentReturn.objects.filter(investment__user=self.request.user)

    def perform_create(self, serializer):
        # Only allow admin to create returns manually
        if not self.request.user.is_staff:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only administrators can create investment returns.")

    @extend_schema(
        summary="List investment returns",
        description="Get list of investment returns with optional filtering by investment",
        responses={200: InvestmentReturnSerializer(many=True)}
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@cache_page(60 * 15)  # Cache for 15 minutes
def investment_summary(request):
    """
    Get investment summary statistics
    """
    user = request.user
    investments = Investment.objects.filter(user=user)

    # Calculate summary statistics
    total_invested = investments.aggregate(
        total=Sum('amount')
    )['total'] or 0

    active_investments = investments.filter(status='active').aggregate(
        total=Sum('amount')
    )['total'] or 0

    total_returns = InvestmentReturn.objects.filter(
        investment__user=user
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    projected_returns = investments.aggregate(
        total=Sum('projected_return')
    )['total'] or 0

    # Calculate performance metrics
    completed_investments = investments.filter(status='completed')
    avg_roi = 0
    if completed_investments.exists():
        total_invested_completed = completed_investments.aggregate(
            total=Sum('amount')
        )['total'] or 0
        total_returned = InvestmentReturn.objects.filter(
            investment__in=completed_investments
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0
        if total_invested_completed > 0:
            avg_roi = ((total_returned - total_invested_completed) / total_invested_completed) * 100

    summary = {
        'total_invested': float(total_invested),
        'active_investments': float(active_investments),
        'total_returns': float(total_returns),
        'projected_returns': float(projected_returns),
        'net_profit': float(total_returns - total_invested),
        'total_investments': investments.count(),
        'active_investments_count': investments.filter(status='active').count(),
        'completed_investments_count': investments.filter(status='completed').count(),
        'average_roi': float(avg_roi),
        'portfolio_diversification': {
            investment_type: {
                'count': investments.filter(investment_type=investment_type).count(),
                'amount': float(investments.filter(investment_type=investment_type).aggregate(
                    total=Sum('amount')
                )['total'] or 0)
            }
            for investment_type in investments.values_list('investment_type', flat=True).distinct()
        }
    }

    return Response(summary)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def investment_performance(request):
    """
    Get investment performance analytics
    """
    user = request.user
    investments = Investment.objects.filter(user=user)

    # Monthly performance data
    from django.db.models import F
    from datetime import timedelta
    from django.utils import timezone

    monthly_data = []
    for i in range(12):
        month_start = timezone.now().replace(day=1) - timedelta(days=30*i)
        month_end = month_start + timedelta(days=30)

        month_investments = investments.filter(
            created_at__gte=month_start,
            created_at__lt=month_end
        )

        month_returns = InvestmentReturn.objects.filter(
            investment__user=user,
            created_at__gte=month_start,
            created_at__lt=month_end
        )

        monthly_data.append({
            'month': month_start.strftime('%Y-%m'),
            'invested': float(month_investments.aggregate(
                total=Sum('amount')
            )['total'] or 0),
            'returns': float(month_returns.aggregate(
                total=Sum('amount')
            )['total'] or 0),
            'investments_count': month_investments.count()
        })

    monthly_data.reverse()  # Most recent last

    # Strategy performance
    strategy_performance = []
    for strategy in InvestmentStrategy.objects.filter(is_active=True):
        strategy_investments = investments.filter(strategy=strategy)
        strategy_returns = InvestmentReturn.objects.filter(
            investment__strategy=strategy
        )

        if strategy_investments.exists():
            invested = strategy_investments.aggregate(
                total=Sum('amount')
            )['total'] or 0
            returned = strategy_returns.aggregate(
                total=Sum('amount')
            )['total'] or 0
            roi = ((returned - invested) / invested * 100) if invested > 0 else 0

            strategy_performance.append({
                'strategy': strategy.name,
                'invested': float(invested),
                'returned': float(returned),
                'roi': float(roi),
                'investments_count': strategy_investments.count()
            })

    return Response({
        'monthly_performance': monthly_data,
        'strategy_performance': strategy_performance,
        'top_performing_investments': [
            {
                'investment_id': inv.investment_id,
                'investment_type': inv.investment_type,
                'roi': float((inv.returns.aggregate(
                    total=Sum('amount')
                )['total'] or 0) - inv.amount),
                'created_at': inv.created_at
            }
            for inv in investments.annotate(
                return_amount=Sum('returns__amount')
            ).order_by('-return_amount')[:5]
        ]
    })


class InvestmentDashboardView(APIView):
    """
    Investment dashboard data
    """
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        summary="Get investment dashboard data",
        description="Get comprehensive investment data for dashboard",
        responses={200: dict}
    )
    def get(self, request):
        user = request.user
        investments = Investment.objects.filter(user=user)

        # Recent investments
        recent_investments = investments.order_by('-created_at')[:5]
        recent_data = InvestmentSerializer(recent_investments, many=True).data

        # Active investments
        active_investments = investments.filter(status='active').order_by('-created_at')[:5]
        active_data = InvestmentSerializer(active_investments, many=True).data

        # Quick stats
        stats = {
            'total_investments': investments.count(),
            'active_investments': investments.filter(status='active').count(),
            'total_invested': float(investments.aggregate(
                total=Sum('amount')
            )['total'] or 0),
            'pending_investments': investments.filter(status='pending').count()
        }

        return Response({
            'recent_investments': recent_data,
            'active_investments': active_data,
            'stats': stats
        })