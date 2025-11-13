"""
Support views for SurplusClaims Investment Platform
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

from .models import SupportTicket, FAQ, KnowledgeBase, SupportCategory
from .serializers import (
    SupportTicketSerializer, SupportTicketDetailSerializer,
    FAQSerializer, KnowledgeBaseSerializer, SupportCategorySerializer,
    SupportTicketCreateSerializer
)


class SupportPagination(PageNumberPagination):
    """Custom pagination for support tickets"""
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class SupportTicketViewSet(viewsets.ModelViewSet):
    """
    Support ticket viewset for authenticated users
    """
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = SupportPagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'priority', 'category']
    search_fields = ['ticket_id', 'subject', 'description']
    ordering_fields = ['created_at', 'updated_at', 'priority']
    ordering = ['-created_at']

    def get_queryset(self):
        # Users can only see their own tickets unless they're staff
        if self.request.user.is_staff:
            return SupportTicket.objects.all()
        return SupportTicket.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == 'create':
            return SupportTicketCreateSerializer
        elif self.action in ['retrieve', 'update', 'partial_update']:
            return SupportTicketDetailSerializer
        return SupportTicketSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @extend_schema(
        summary="List support tickets",
        description="Get list of support tickets with filtering and pagination",
        responses={200: SupportTicketSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    @extend_schema(
        summary="Create support ticket",
        description="Create a new support ticket",
        responses={201: SupportTicketDetailSerializer}
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)


class FAQViewSet(viewsets.ReadOnlyModelViewSet):
    """
    FAQ viewset (read-only)
    """
    queryset = FAQ.objects.filter(is_published=True)
    serializer_class = FAQSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ['question', 'answer', 'category__name']

    @extend_schema(
        summary="List frequently asked questions",
        description="Get list of published FAQs with search capability",
        responses={200: FAQSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


class KnowledgeBaseViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Knowledge base viewset (read-only)
    """
    queryset = KnowledgeBase.objects.filter(is_published=True)
    serializer_class = KnowledgeBaseSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    filterset_fields = ['category', 'difficulty_level']
    search_fields = ['title', 'content', 'summary']

    @extend_schema(
        summary="List knowledge base articles",
        description="Get list of published knowledge base articles",
        responses={200: KnowledgeBaseSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


class SupportCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Support category viewset (read-only)
    """
    queryset = SupportCategory.objects.filter(is_active=True)
    serializer_class = SupportCategorySerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        summary="List support categories",
        description="Get list of available support categories",
        responses={200: SupportCategorySerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@cache_page(60 * 15)  # Cache for 15 minutes
def support_summary(request):
    """
    Get support summary statistics
    """
    user = request.user
    tickets = SupportTicket.objects.filter(user=user)

    # Calculate summary statistics
    total_tickets = tickets.count()
    open_tickets = tickets.filter(status__in=['open', 'in_progress']).count()
    closed_tickets = tickets.filter(status='closed').count()

    # Get recent tickets
    recent_tickets = tickets.order_by('-created_at')[:5]
    recent_data = SupportTicketSerializer(recent_tickets, many=True).data

    summary = {
        'total_tickets': total_tickets,
        'open_tickets': open_tickets,
        'closed_tickets': closed_tickets,
        'recent_tickets': recent_data,
        'ticket_breakdown': {
            status: {
                'count': tickets.filter(status=status).count(),
                'label': dict(SupportTicket.STATUS_CHOICES).get(status, status)
            }
            for status in tickets.values_list('status', flat=True).distinct()
        },
        'priority_breakdown': {
            priority: {
                'count': tickets.filter(priority=priority).count(),
                'label': dict(SupportTicket.PRIORITY_CHOICES).get(priority, priority)
            }
            for priority in tickets.values_list('priority', flat=True).distinct()
        }
    }

    return Response(summary)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_ticket(request):
    """
    Create a new support ticket
    """
    serializer = SupportTicketCreateSerializer(data=request.data)
    if serializer.is_valid():
        ticket = serializer.save(user=request.user)

        # Send notification email (simplified)
        # send_support_ticket_notification(ticket)

        return Response(
            SupportTicketDetailSerializer(ticket).data,
            status=status.HTTP_201_CREATED
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def search_support(request):
    """
    Search across FAQs and knowledge base
    """
    query = request.GET.get('q', '').strip()
    if not query:
        return Response({'error': 'Search query is required'}, status=status.HTTP_400_BAD_REQUEST)

    # Search FAQs
    faqs = FAQ.objects.filter(
        Q(question__icontains=query) | Q(answer__icontains=query),
        is_published=True
    )

    # Search knowledge base
    articles = KnowledgeBase.objects.filter(
        Q(title__icontains=query) | Q(content__icontains=query) | Q(summary__icontains=query),
        is_published=True
    )

    results = {
        'faqs': FAQSerializer(faqs, many=True).data,
        'knowledge_base': KnowledgeBaseSerializer(articles, many=True).data,
        'query': query,
        'total_results': faqs.count() + articles.count()
    }

    return Response(results)


class SupportDashboardView(APIView):
    """
    Support dashboard data
    """
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        summary="Get support dashboard data",
        description="Get comprehensive support data for dashboard",
        responses={200: dict}
    )
    def get(self, request):
        user = request.user
        tickets = SupportTicket.objects.filter(user=user)

        # Recent tickets
        recent_tickets = tickets.order_by('-created_at')[:5]
        recent_data = SupportTicketSerializer(recent_tickets, many=True).data

        # Open tickets
        open_tickets = tickets.filter(status__in=['open', 'in_progress']).order_by('-created_at')[:5]
        open_data = SupportTicketSerializer(open_tickets, many=True).data

        # Quick stats
        stats = {
            'total_tickets': tickets.count(),
            'open_tickets': tickets.filter(status__in=['open', 'in_progress']).count(),
            'closed_tickets': tickets.filter(status='closed').count(),
            'average_response_time': 2.5  # Placeholder - would calculate from actual data
        }

        return Response({
            'recent_tickets': recent_data,
            'open_tickets': open_data,
            'stats': stats
        })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def submit_feedback(request):
    """
    Submit feedback for a support ticket
    """
    ticket_id = request.data.get('ticket_id')
    rating = request.data.get('rating')
    comments = request.data.get('comments', '')

    if not ticket_id or rating is None:
        return Response(
            {'error': 'Ticket ID and rating are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        ticket = SupportTicket.objects.get(
            ticket_id=ticket_id,
            user=request.user,
            status='closed'
        )

        # Create or update feedback
        from .models import TicketFeedback
        feedback, created = TicketFeedback.objects.update_or_create(
            ticket=ticket,
            defaults={
                'rating': rating,
                'comments': comments,
                'user': request.user
            }
        )

        return Response({'message': 'Feedback submitted successfully'})

    except SupportTicket.DoesNotExist:
        return Response(
            {'error': 'Closed ticket not found'},
            status=status.HTTP_404_NOT_FOUND
        )