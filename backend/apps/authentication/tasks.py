"""
Celery tasks for authentication app
"""

from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from .models import User, EmailVerification, PasswordReset


@shared_task
def send_verification_email(user_id, token):
    """
    Send email verification to user
    """
    try:
        user = User.objects.get(id=user_id)

        subject = 'Verify Your Email Address - SurplusClaims Investment Platform'

        # Create HTML email template
        html_message = render_to_string('emails/email_verification.html', {
            'user': user,
            'token': token,
            'verification_url': f"{settings.FRONTEND_URL}/verify-email/{token}",
        })

        # Plain text message
        message = f'''
        Hi {user.first_name},

        Thank you for registering with SurplusClaims Investment Platform!

        Please click the link below to verify your email address:
        {settings.FRONTEND_URL}/verify-email/{token}

        This link will expire in 24 hours.

        If you didn't create an account, please ignore this email.

        Best regards,
        The SurplusClaims Team
        '''

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )

        return f"Verification email sent to {user.email}"

    except User.DoesNotExist:
        return f"User with ID {user_id} does not exist"
    except Exception as e:
        return f"Failed to send verification email: {str(e)}"


@shared_task
def send_password_reset_email(user_id, token):
    """
    Send password reset email to user
    """
    try:
        user = User.objects.get(id=user_id)

        subject = 'Reset Your Password - SurplusClaims Investment Platform'

        # Create HTML email template
        html_message = render_to_string('emails/password_reset.html', {
            'user': user,
            'token': token,
            'reset_url': f"{settings.FRONTEND_URL}/reset-password/{token}",
        })

        # Plain text message
        message = f'''
        Hi {user.first_name},

        You requested a password reset for your SurplusClaims Investment Platform account.

        Click the link below to reset your password:
        {settings.FRONTEND_URL}/reset-password/{token}

        This link will expire in 1 hour.

        If you didn't request this password reset, please ignore this email.
        Your password will remain unchanged.

        Best regards,
        The SurplusClaims Team
        '''

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )

        return f"Password reset email sent to {user.email}"

    except User.DoesNotExist:
        return f"User with ID {user_id} does not exist"
    except Exception as e:
        return f"Failed to send password reset email: {str(e)}"


@shared_task
def send_welcome_email(user_id):
    """
    Send welcome email to newly verified user
    """
    try:
        user = User.objects.get(id=user_id)

        subject = 'Welcome to SurplusClaims Investment Platform!'

        # Create HTML email template
        html_message = render_to_string('emails/welcome.html', {
            'user': user,
            'dashboard_url': f"{settings.FRONTEND_URL}/dashboard",
        })

        # Plain text message
        message = f'''
        Hi {user.first_name},

        Welcome to SurplusClaims Investment Platform!

        Your email has been successfully verified and your account is now active.

        You can now:
        - Browse investment opportunities
        - Invest in promising projects
        - Track your portfolio performance
        - Manage your account settings

        Get started by visiting your dashboard:
        {settings.FRONTEND_URL}/dashboard

        If you have any questions, please don't hesitate to contact our support team.

        Best regards,
        The SurplusClaims Team
        '''

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )

        return f"Welcome email sent to {user.email}"

    except User.DoesNotExist:
        return f"User with ID {user_id} does not exist"
    except Exception as e:
        return f"Failed to send welcome email: {str(e)}"


@shared_task
def send_investment_confirmation_email(user_id, investment_id, package_name, amount):
    """
    Send investment confirmation email
    """
    try:
        user = User.objects.get(id=user_id)

        subject = f'Investment Confirmation - {package_name}'

        # Create HTML email template
        html_message = render_to_string('emails/investment_confirmation.html', {
            'user': user,
            'package_name': package_name,
            'amount': amount,
            'dashboard_url': f"{settings.FRONTEND_URL}/dashboard",
        })

        # Plain text message
        message = f'''
        Hi {user.first_name},

        Thank you for investing in {package_name}!

        Investment Details:
        - Package: {package_name}
        - Amount: ${amount:,.2f}
        - Status: Pending Confirmation

        Your investment is being processed and you will receive updates as it progresses.

        You can track your investment status in your dashboard:
        {settings.FRONTEND_URL}/dashboard

        If you have any questions about your investment, please contact our support team.

        Best regards,
        The SurplusClaims Team
        '''

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )

        return f"Investment confirmation email sent to {user.email}"

    except User.DoesNotExist:
        return f"User with ID {user_id} does not exist"
    except Exception as e:
        return f"Failed to send investment confirmation email: {str(e)}"


@shared_task
def send_transaction_notification_email(user_id, transaction_type, amount, status):
    """
    Send transaction notification email
    """
    try:
        user = User.objects.get(id=user_id)

        status_emoji = "✅" if status == "completed" else "⏳" if status == "pending" else "❌"
        subject = f'{status_emoji} Transaction {status.title()} - {transaction_type.title()}'

        # Create HTML email template
        html_message = render_to_string('emails/transaction_notification.html', {
            'user': user,
            'transaction_type': transaction_type,
            'amount': amount,
            'status': status,
            'dashboard_url': f"{settings.FRONTEND_URL}/transactions",
        })

        # Plain text message
        message = f'''
        Hi {user.first_name},

        Your {transaction_type} transaction of ${amount:,.2f} has been {status}.

        Transaction Details:
        - Type: {transaction_type.title()}
        - Amount: ${amount:,.2f}
        - Status: {status.title()}

        {"Your funds are now available in your wallet." if transaction_type == "deposit" and status == "completed" else ""}
        {"Your withdrawal has been processed." if transaction_type == "withdrawal" and status == "completed" else ""}

        You can view all your transactions in your dashboard:
        {settings.FRONTEND_URL}/transactions

        If you have any questions, please contact our support team.

        Best regards,
        The SurplusClaims Team
        '''

        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )

        return f"Transaction notification email sent to {user.email}"

    except User.DoesNotExist:
        return f"User with ID {user_id} does not exist"
    except Exception as e:
        return f"Failed to send transaction notification email: {str(e)}"


@shared_task
def cleanup_expired_tokens():
    """
    Clean up expired email verification and password reset tokens
    """
    from django.utils import timezone

    # Clean up expired email verification tokens
    expired_verifications = EmailVerification.objects.filter(
        expires_at__lt=timezone.now(),
        used=False
    )
    verification_count = expired_verifications.count()
    expired_verifications.delete()

    # Clean up expired password reset tokens
    expired_resets = PasswordReset.objects.filter(
        expires_at__lt=timezone.now(),
        used=False
    )
    reset_count = expired_resets.count()
    expired_resets.delete()

    return f"Cleaned up {verification_count} expired verification tokens and {reset_count} expired password reset tokens"


@shared_task
def send_monthly_investment_report():
    """
    Send monthly investment performance reports to users
    """
    from django.utils import timezone
    from datetime import timedelta
    from apps.investments.models import Investment
    from apps.transactions.models import Transaction

    # Get users with active investments
    users_with_investments = User.objects.filter(
        investments__status='active'
    ).distinct()

    sent_count = 0

    for user in users_with_investments:
        try:
            # Calculate user's investment metrics
            investments = Investment.objects.filter(user=user, status='active')
            total_invested = sum(inv.amount for inv in investments)
            current_value = sum(inv.current_value for inv in investments)
            total_returns = current_value - total_invested

            # Get recent transactions
            last_month = timezone.now() - timedelta(days=30)
            recent_transactions = Transaction.objects.filter(
                user=user,
                created_at__gte=last_month
            ).count()

            subject = 'Your Monthly Investment Report - SurplusClaims'

            # Create HTML email template
            html_message = render_to_string('emails/monthly_report.html', {
                'user': user,
                'total_invested': total_invested,
                'current_value': current_value,
                'total_returns': total_returns,
                'return_percentage': (total_returns / total_invested * 100) if total_invested > 0 else 0,
                'active_investments': investments.count(),
                'recent_transactions': recent_transactions,
                'dashboard_url': f"{settings.FRONTEND_URL}/dashboard",
            })

            # Plain text message
            message = f'''
            Hi {user.first_name},

            Here's your monthly investment report from SurplusClaims Investment Platform:

            Portfolio Summary:
            - Total Invested: ${total_invested:,.2f}
            - Current Value: ${current_value:,.2f}
            - Total Returns: ${total_returns:,.2f}
            - Active Investments: {investments.count()}
            - Recent Transactions: {recent_transactions}

            {"Your portfolio is performing well!" if total_returns > 0 else "Keep monitoring your investments for updates."}

            View detailed analytics in your dashboard:
            {settings.FRONTEND_URL}/dashboard

            Best regards,
            The SurplusClaims Team
            '''

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                html_message=html_message,
                fail_silently=False,
            )

            sent_count += 1

        except Exception as e:
            # Continue with next user if one fails
            continue

    return f"Monthly investment reports sent to {sent_count} users"