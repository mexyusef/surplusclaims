"""
Analytics views for SurplusClaims Investment Platform
"""

from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import timedelta, datetime

from drf_spectacular.utils import extend_schema, OpenApiResponse

from apps.investments.models import Investment
from apps.transactions.models import Transaction
from apps.support.models import SupportTicket
from apps.partners.models import Partner


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@cache_page(60 * 15)  # Cache for 15 minutes
def platform_overview(request):
    """
    Get platform overview analytics
    """
    # Only allow staff to see platform overview
    if not request.user.is_staff:
        return Response(
            {'error': 'Permission denied'},
            status=status.HTTP_403_FORBIDDEN
        )

    now = timezone.now()

    # User statistics
    from apps.authentication.models import User
    total_users = User.objects.count()
    active_users = User.objects.filter(
        last_login__gte=now - timedelta(days=30)
    ).count()
    verified_users = User.objects.filter(email_verified=True).count()

    # Investment statistics
    total_investments = Investment.objects.count()
    active_investments = Investment.objects.filter(status='active').count()
    total_invested_amount = Investment.objects.aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Transaction statistics
    total_transactions = Transaction.objects.count()
    total_transaction_volume = Transaction.objects.aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Support statistics
    total_tickets = SupportTicket.objects.count()
    open_tickets = SupportTicket.objects.filter(
        status__in=['open', 'in_progress']
    ).count()

    # Partner statistics
    total_partners = Partner.objects.count()
    active_partners = Partner.objects.filter(status='active').count()

    # Monthly growth data
    monthly_data = []
    for i in range(12):
        month_start = now.replace(day=1) - timedelta(days=30*i)
        month_end = month_start + timedelta(days=30)

        monthly_users = User.objects.filter(
            date_joined__gte=month_start,
            date_joined__lt=month_end
        ).count()

        monthly_investments = Investment.objects.filter(
            created_at__gte=month_start,
            created_at__lt=month_end
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0

        monthly_transactions = Transaction.objects.filter(
            created_at__gte=month_start,
            created_at__lt=month_end
        ).count()

        monthly_data.append({
            'month': month_start.strftime('%Y-%m'),
            'new_users': monthly_users,
            'investment_volume': float(monthly_investments),
            'transaction_count': monthly_transactions
        })

    monthly_data.reverse()  # Most recent last

    return Response({
        'user_stats': {
            'total_users': total_users,
            'active_users': active_users,
            'verified_users': verified_users,
            'activation_rate': (active_users / total_users * 100) if total_users > 0 else 0
        },
        'investment_stats': {
            'total_investments': total_investments,
            'active_investments': active_investments,
            'total_invested_amount': float(total_invested_amount),
            'average_investment': float(total_invested_amount / total_investments) if total_investments > 0 else 0
        },
        'transaction_stats': {
            'total_transactions': total_transactions,
            'total_transaction_volume': float(total_transaction_volume),
            'average_transaction': float(total_transaction_volume / total_transactions) if total_transactions > 0 else 0
        },
        'support_stats': {
            'total_tickets': total_tickets,
            'open_tickets': open_tickets,
            'resolution_rate': ((total_tickets - open_tickets) / total_tickets * 100) if total_tickets > 0 else 0
        },
        'partner_stats': {
            'total_partners': total_partners,
            'active_partners': active_partners,
            'partner_activity_rate': (active_partners / total_partners * 100) if total_partners > 0 else 0
        },
        'monthly_growth': monthly_data
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def investment_analytics(request):
    """
    Get investment analytics data
    """
    user = request.user

    # Filter by user if not staff
    if not user.is_staff:
        investments = Investment.objects.filter(user=user)
        transactions = Transaction.objects.filter(user=user)
    else:
        investments = Investment.objects.all()
        transactions = Transaction.objects.all()

    now = timezone.now()

    # Investment performance metrics
    investment_types = investments.values('investment_type').annotate(
        count=Count('id'),
        total_amount=Sum('amount'),
        avg_amount=Avg('amount')
    )

    # Status breakdown
    status_breakdown = investments.values('status').annotate(
        count=Count('id'),
        total_amount=Sum('amount')
    )

    # Monthly investment trends
    monthly_trends = []
    for i in range(12):
        month_start = now.replace(day=1) - timedelta(days=30*i)
        month_end = month_start + timedelta(days=30)

        month_investments = investments.filter(
            created_at__gte=month_start,
            created_at__lt=month_end
        )

        monthly_trends.append({
            'month': month_start.strftime('%Y-%m'),
            'count': month_investments.count(),
            'amount': float(month_investments.aggregate(
                total=Sum('amount')
            )['total'] or 0)
        })

    monthly_trends.reverse()

    # Top performing investments
    top_investments = investments.annotate(
        return_amount=Sum('returns__amount')
    ).order_by('-return_amount')[:10]

    return Response({
        'investment_types': list(investment_types),
        'status_breakdown': list(status_breakdown),
        'monthly_trends': monthly_trends,
        'total_investments': investments.count(),
        'total_amount': float(investments.aggregate(
            total=Sum('amount')
        )['total'] or 0),
        'top_performers': [
            {
                'id': inv.id,
                'investment_id': inv.investment_id,
                'amount': float(inv.amount),
                'return_amount': float(inv.returns.aggregate(
                    total=Sum('amount')
                )['total'] or 0),
                'roi': float(((inv.returns.aggregate(
                    total=Sum('amount')
                )['total'] or 0) - inv.amount) / inv.amount * 100) if inv.amount > 0 else 0
            }
            for inv in top_investments
        ]
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def transaction_analytics(request):
    """
    Get transaction analytics data
    """
    user = request.user

    # Filter by user if not staff
    if not user.is_staff:
        transactions = Transaction.objects.filter(user=user)
    else:
        transactions = Transaction.objects.all()

    now = timezone.now()

    # Transaction type breakdown
    transaction_types = transactions.values('transaction_type').annotate(
        count=Count('id'),
        total_amount=Sum('amount'),
        avg_amount=Avg('amount')
    )

    # Status breakdown
    status_breakdown = transactions.values('status').annotate(
        count=Count('id'),
        total_amount=Sum('amount')
    )

    # Payment method breakdown
    payment_methods = transactions.values('payment_method').annotate(
        count=Count('id'),
        total_amount=Sum('amount')
    )

    # Monthly transaction trends
    monthly_trends = []
    for i in range(12):
        month_start = now.replace(day=1) - timedelta(days=30*i)
        month_end = month_start + timedelta(days=30)

        month_transactions = transactions.filter(
            created_at__gte=month_start,
            created_at__lt=month_end
        )

        monthly_trends.append({
            'month': month_start.strftime('%Y-%m'),
            'count': month_transactions.count(),
            'amount': float(month_transactions.aggregate(
                total=Sum('amount')
            )['total'] or 0),
            'success_rate': float(
                month_transactions.filter(status='completed').count() /
                month_transactions.count() * 100
            ) if month_transactions.count() > 0 else 0
        })

    monthly_trends.reverse()

    return Response({
        'transaction_types': list(transaction_types),
        'status_breakdown': list(status_breakdown),
        'payment_methods': list(payment_methods),
        'monthly_trends': monthly_trends,
        'total_transactions': transactions.count(),
        'total_volume': float(transactions.aggregate(
            total=Sum('amount')
        )['total'] or 0),
        'success_rate': float(
            transactions.filter(status='completed').count() /
            transactions.count() * 100
        ) if transactions.count() > 0 else 0
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_analytics(request):
    """
    Get user analytics data (staff only)
    """
    if not request.user.is_staff:
        return Response(
            {'error': 'Permission denied'},
            status=status.HTTP_403_FORBIDDEN
        )

    from apps.authentication.models import User

    now = timezone.now()

    # User registration trends
    registration_trends = []
    for i in range(12):
        month_start = now.replace(day=1) - timedelta(days=30*i)
        month_end = month_start + timedelta(days=30)

        month_users = User.objects.filter(
            date_joined__gte=month_start,
            date_joined__lt=month_end
        ).count()

        registration_trends.append({
            'month': month_start.strftime('%Y-%m'),
            'new_users': month_users
        })

    registration_trends.reverse()

    # User status breakdown
    verified_users = User.objects.filter(email_verified=True).count()
    active_users = User.objects.filter(
        last_login__gte=now - timedelta(days=30)
    ).count()
    total_users = User.objects.count()

    # User activity by type
    users_with_investments = User.objects.filter(
        investments__isnull=False
    ).distinct().count()

    users_with_transactions = User.objects.filter(
        transactions__isnull=False
    ).distinct().count()

    return Response({
        'registration_trends': registration_trends,
        'user_status': {
            'total_users': total_users,
            'verified_users': verified_users,
            'active_users': active_users,
            'verification_rate': (verified_users / total_users * 100) if total_users > 0 else 0,
            'activity_rate': (active_users / total_users * 100) if total_users > 0 else 0
        },
        'user_activity': {
            'users_with_investments': users_with_investments,
            'users_with_transactions': users_with_transactions,
            'investment_participation': (users_with_investments / total_users * 100) if total_users > 0 else 0,
            'transaction_participation': (users_with_transactions / total_users * 100) if total_users > 0 else 0
        }
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def revenue_analytics(request):
    """
    Get revenue analytics data (staff only)
    """
    if not request.user.is_staff:
        return Response(
            {'error': 'Permission denied'},
            status=status.HTTP_403_FORBIDDEN
        )

    now = timezone.now()

    # Monthly revenue from transactions
    monthly_revenue = []
    for i in range(12):
        month_start = now.replace(day=1) - timedelta(days=30*i)
        month_end = month_start + timedelta(days=30)

        month_fees = Transaction.objects.filter(
            created_at__gte=month_start,
            created_at__lt=month_end
        ).aggregate(
            total_fees=Sum('fee')
        )['total_fees'] or 0

        monthly_revenue.append({
            'month': month_start.strftime('%Y-%m'),
            'fees': float(month_fees)
        })

    monthly_revenue.reverse()

    # Revenue breakdown by type
    transaction_revenue = Transaction.objects.values('transaction_type').annotate(
        count=Count('id'),
        total_fees=Sum('fee')
    )

    # Commission data (simplified)
    from apps.partners.models import CommissionPayment
    commission_payments = CommissionPayment.objects.filter(
        status='paid'
    ).aggregate(
        total_commissions=Sum('amount')
    )['total_commissions'] or 0

    return Response({
        'monthly_revenue': monthly_revenue,
        'revenue_breakdown': list(transaction_revenue),
        'total_fees': float(Transaction.objects.aggregate(
            total=Sum('fee')
        )['total'] or 0),
        'total_commissions': float(commission_payments),
        'total_revenue': float(
            (Transaction.objects.aggregate(total=Sum('fee'))['total'] or 0) +
            commission_payments
        )
    })


class DashboardAnalyticsView(APIView):
    """
    Dashboard analytics data for authenticated users
    """
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        summary="Get dashboard analytics",
        description="Get analytics data for user dashboard",
        responses={200: dict}
    )
    def get(self, request):
        user = request.user

        # User's personal analytics
        investments = Investment.objects.filter(user=user)
        transactions = Transaction.objects.filter(user=user)

        # Investment summary
        investment_summary = {
            'total_investments': investments.count(),
            'active_investments': investments.filter(status='active').count(),
            'total_invested': float(investments.aggregate(
                total=Sum('amount')
            )['total'] or 0),
            'total_returns': float(
                Transaction.objects.filter(
                    user=user,
                    transaction_type='return'
                ).aggregate(total=Sum('amount'))['total'] or 0
            )
        }

        # Recent activity
        recent_investments = investments.order_by('-created_at')[:5]
        recent_transactions = transactions.order_by('-created_at')[:5]

        return Response({
            'investment_summary': investment_summary,
            'recent_investments': [
                {
                    'id': inv.id,
                    'investment_id': inv.investment_id,
                    'amount': float(inv.amount),
                    'status': inv.status,
                    'created_at': inv.created_at
                }
                for inv in recent_investments
            ],
            'recent_transactions': [
                {
                    'id': trans.id,
                    'transaction_id': trans.transaction_id,
                    'transaction_type': trans.transaction_type,
                    'amount': float(trans.amount),
                    'status': trans.status,
                    'created_at': trans.created_at
                }
                for trans in recent_transactions
            ]
        })