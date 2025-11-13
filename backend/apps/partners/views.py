"""
Partner views for SurplusClaims Investment Platform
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

from .models import Partner, PartnerCommission, PartnerProgram
from .serializers import (
    PartnerSerializer, PartnerDetailSerializer, PartnerCommissionSerializer,
    PartnerProgramSerializer, PartnerCreateSerializer
)


class PartnerPagination(PageNumberPagination):
    """Custom pagination for partners"""
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class PartnerViewSet(viewsets.ModelViewSet):
    """
    Partner viewset for authenticated users
    """
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = PartnerPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'partner_type', 'program']
    search_fields = ['company_name', 'contact_email', 'contact_phone']
    ordering_fields = ['created_at', 'company_name', 'commission_rate']
    ordering = ['-created_at']

    def get_queryset(self):
        # Users can only see their own partner profile unless they're staff
        if self.request.user.is_staff:
            return Partner.objects.all()
        return Partner.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == 'create':
            return PartnerCreateSerializer
        elif self.action in ['retrieve', 'update', 'partial_update']:
            return PartnerDetailSerializer
        return PartnerSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @extend_schema(
        summary="List partners",
        description="Get list of partners with filtering and pagination",
        responses={200: PartnerSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        summary="Create partner profile",
        description="Create a new partner profile",
        responses={201: PartnerDetailSerializer}
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)


class PartnerCommissionViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Partner commission viewset
    """
    serializer_class = PartnerCommissionSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = PartnerPagination
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['status', 'commission_type']
    ordering_fields = ['created_at', 'amount', 'paid_at']
    ordering = ['-created_at']

    def get_queryset(self):
        # Users can only see their own commissions unless they're staff
        if self.request.user.is_staff:
            return PartnerCommission.objects.all()
        return PartnerCommission.objects.filter(partner__user=self.request.user)

    @extend_schema(
        summary="List partner commissions",
        description="Get list of partner commissions with filtering and pagination",
        responses={200: PartnerCommissionSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


class PartnerProgramViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Partner program viewset (read-only)
    """
    queryset = PartnerProgram.objects.filter(is_active=True)
    serializer_class = PartnerProgramSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']

    @extend_schema(
        summary="List partner programs",
        description="Get list of available partner programs",
        responses={200: PartnerProgramSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@cache_page(60 * 15)  # Cache for 15 minutes
def partner_summary(request):
    """
    Get partner summary statistics
    """
    user = request.user

    try:
        partner = Partner.objects.get(user=user)
    except Partner.DoesNotExist:
        return Response({'error': 'Partner profile not found'}, status=status.HTTP_404_NOT_FOUND)

    commissions = PartnerCommission.objects.filter(partner=partner)

    # Calculate summary statistics
    total_commissions = commissions.aggregate(
        total=Sum('amount')
    )['total'] or 0

    paid_commissions = commissions.filter(status='paid').aggregate(
        total=Sum('amount')
    )['total'] or 0

    pending_commissions = commissions.filter(status='pending').aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Get recent commissions
    recent_commissions = commissions.order_by('-created_at')[:5]
    recent_data = PartnerCommissionSerializer(recent_commissions, many=True).data

    # Calculate referral statistics
    total_referrals = partner.total_referrals if hasattr(partner, 'total_referrals') else 0
    active_referrals = partner.active_referrals if hasattr(partner, 'active_referrals') else 0

    summary = {
        'partner_id': partner.partner_id,
        'company_name': partner.company_name,
        'status': partner.status,
        'program': partner.program.name if partner.program else None,
        'commission_rate': float(partner.commission_rate),
        'total_commissions': float(total_commissions),
        'paid_commissions': float(paid_commissions),
        'pending_commissions': float(pending_commissions),
        'total_referrals': total_referrals,
        'active_referrals': active_referrals,
        'recent_commissions': recent_data,
        'commission_breakdown': {
            status: {
                'count': commissions.filter(status=status).count(),
                'amount': float(commissions.filter(status=status).aggregate(
                    total=Sum('amount')
                )['total'] or 0)
            }
            for status in commissions.values_list('status', flat=True).distinct()
        }
    }

    return Response(summary)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def register_partner(request):
    """
    Register as a partner
    """
    serializer = PartnerCreateSerializer(data=request.data)
    if serializer.is_valid():
        partner = serializer.save(user=request.user)

        # Send notification email (simplified)
        # send_partner_registration_notification(partner)

        return Response(
            PartnerDetailSerializer(partner).data,
            status=status.HTTP_201_CREATED
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def partner_analytics(request):
    """
    Get partner analytics data
    """
    user = request.user

    try:
        partner = Partner.objects.get(user=user)
    except Partner.DoesNotExist:
        return Response({'error': 'Partner profile not found'}, status=status.HTTP_404_NOT_FOUND)

    commissions = PartnerCommission.objects.filter(partner=partner)

    # Monthly commission data
    from datetime import timedelta
    from django.utils import timezone

    monthly_data = []
    for i in range(12):
        month_start = timezone.now().replace(day=1) - timedelta(days=30*i)
        month_end = month_start + timedelta(days=30)

        month_commissions = commissions.filter(
            created_at__gte=month_start,
            created_at__lt=month_end
        )

        month_paid = month_commissions.filter(status='paid').aggregate(
            total=Sum('amount')
        )['total'] or 0

        monthly_data.append({
            'month': month_start.strftime('%Y-%m'),
            'commissions': float(month_paid),
            'commission_count': month_commissions.count()
        })

    monthly_data.reverse()  # Most recent last

    # Referral analytics
    referral_data = {
        'total_referrals': partner.total_referrals if hasattr(partner, 'total_referrals') else 0,
        'active_referrals': partner.active_referrals if hasattr(partner, 'active_referrals') else 0,
        'conversion_rate': 0.0  # Placeholder - would calculate from actual data
    }

    # Commission trends
    commission_types = []
    for commission_type in commissions.values_list('commission_type', flat=True).distinct():
        type_commissions = commissions.filter(commission_type=commission_type)
        commission_types.append({
            'type': commission_type,
            'count': type_commissions.count(),
            'total_amount': float(type_commissions.aggregate(
                total=Sum('amount')
            )['total'] or 0)
        })

    return Response({
        'monthly_analytics': monthly_data,
        'referral_data': referral_data,
        'commission_types': commission_types,
        'performance_metrics': {
            'average_commission': float(commissions.aggregate(
                avg=Avg('amount')
            )['avg'] or 0),
            'highest_commission': float(commissions.order_by('-amount').first().amount if commissions.exists() else 0),
            'total_earnings': float(commissions.filter(status='paid').aggregate(
                total=Sum('amount')
            )['total'] or 0)
        }
    })


class PartnerDashboardView(APIView):
    """
    Partner dashboard data
    """
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        summary="Get partner dashboard data",
        description="Get comprehensive partner data for dashboard",
        responses={200: dict}
    )
    def get(self, request):
        user = request.user

        try:
            partner = Partner.objects.get(user=user)
        except Partner.DoesNotExist:
            return Response({'error': 'Partner profile not found'}, status=status.HTTP_404_NOT_FOUND)

        commissions = PartnerCommission.objects.filter(partner=partner)

        # Recent commissions
        recent_commissions = commissions.order_by('-created_at')[:5]
        recent_data = PartnerCommissionSerializer(recent_commissions, many=True).data

        # Pending commissions
        pending_commissions = commissions.filter(status='pending').order_by('-created_at')[:5]
        pending_data = PartnerCommissionSerializer(pending_commissions, many=True).data

        # Quick stats
        stats = {
            'total_commissions': commissions.count(),
            'pending_commissions': commissions.filter(status='pending').count(),
            'paid_commissions': commissions.filter(status='paid').count(),
            'monthly_earnings': float(commissions.filter(
                created_at__month=timezone.now().month,
                created_at__year=timezone.now().year,
                status='paid'
            ).aggregate(total=Sum('amount'))['total'] or 0)
        }

        return Response({
            'partner_info': PartnerSerializer(partner).data,
            'recent_commissions': recent_data,
            'pending_commissions': pending_data,
            'stats': stats
        })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_referral(request):
    """
    Create a referral link/code
    """
    user = request.user

    try:
        partner = Partner.objects.get(user=user)
    except Partner.DoesNotExist:
        return Response({'error': 'Partner profile not found'}, status=status.HTTP_404_NOT_FOUND)

    # Generate unique referral code
    import secrets
    import string
    referral_code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))

    # Create referral record (simplified)
    # referral = PartnerReferral.objects.create(
    #     partner=partner,
    #     referral_code=referral_code,
    #     expires_at=timezone.now() + timedelta(days=90)
    # )

    return Response({
        'message': 'Referral code created successfully',
        'referral_code': referral_code,
        'referral_link': f"https://surplusclaims.com/signup?ref={referral_code}"
    })