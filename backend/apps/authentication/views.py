"""
Authentication views for SurplusClaims Investment Platform
"""

from rest_framework import status, permissions, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import CreateAPIView, RetrieveUpdateAPIView, ListCreateAPIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import logout
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page

# Note: django-ratelimit is optional for basic functionality
try:
    from django_ratelimit.decorators import ratelimit
    HAS_RATELIMIT = True
except ImportError:
    HAS_RATELIMIT = False

from drf_spectacular.utils import extend_schema, OpenApiResponse

from .models import User, UserDocument, LoginAttempt
from .serializers import (
    UserRegistrationSerializer, UserLoginSerializer, UserProfileSerializer,
    EmailVerificationSerializer, PasswordResetRequestSerializer,
    PasswordResetSerializer, ChangePasswordSerializer, UserDocumentSerializer
)
from django.contrib.auth import get_user_model


class UserRegistrationView(CreateAPIView):
    """
    User registration endpoint
    """
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def post(self, request, *args, **kwargs):
        if HAS_RATELIMIT:
            return super().post(request, *args, **kwargs)
        else:
            # Fallback without rate limiting
            return self.create(request, *args, **kwargs)
    
    @extend_schema(
        summary="Register new user",
        description="Create a new user account with email verification",
        responses={
            201: OpenApiResponse(description="User created successfully"),
            400: OpenApiResponse(description="Validation errors"),
            429: OpenApiResponse(description="Rate limit exceeded"),
        }
    )
    def create(self, request, *args, **kwargs):
        """Create new user account"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.save()
        
        return Response({
            'message': 'Account created successfully. Please check your email for verification.',
            'user_id': str(user.id),
            'email': user.email
        }, status=status.HTTP_201_CREATED)


class UserLoginView(TokenObtainPairView):
    """
    User login endpoint with JWT tokens
    """
    serializer_class = UserLoginSerializer
    
    def post(self, request, *args, **kwargs):
        """Login user and return JWT tokens"""
        
        # Log login attempt
        self.log_login_attempt(request, success=False)
        
        try:
            response = super().post(request, *args, **kwargs)
            
            if response.status_code == 200:
                # Log successful login
                self.log_login_attempt(request, success=True)
                
                # Update user's last login IP
                email = request.data.get('email')
                if email:
                    try:
                        user = User.objects.get(email=email)
                        user.last_login_ip = self.get_client_ip(request)
                        user.save(update_fields=['last_login_ip'])
                    except User.DoesNotExist:
                        pass
            
            return response
            
        except Exception as e:
            # Log failed login
            self.log_login_attempt(request, success=False, failure_reason=str(e))
            raise
    
    def log_login_attempt(self, request, success, failure_reason=""):
        """Log login attempt for security monitoring"""
        LoginAttempt.objects.create(
            email=request.data.get('email', ''),
            ip_address=self.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            success=success,
            failure_reason=failure_reason
        )
    
    def get_client_ip(self, request):
        """Get client IP address"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    @extend_schema(
        summary="User login",
        description="Authenticate user and return JWT access and refresh tokens",
        responses={
            200: OpenApiResponse(description="Login successful"),
            401: OpenApiResponse(description="Invalid credentials"),
            429: OpenApiResponse(description="Rate limit exceeded"),
        }
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)


class UserLogoutView(APIView):
    """
    User logout endpoint
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="User logout",
        description="Logout user and blacklist refresh token",
        responses={
            200: OpenApiResponse(description="Logout successful"),
            401: OpenApiResponse(description="Authentication required"),
        }
    )
    def post(self, request):
        """Logout user and blacklist refresh token"""
        try:
            refresh_token = request.data.get("refresh_token")
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            logout(request)
            
            return Response({
                'message': 'Logout successful'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': 'Invalid token'
            }, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(RetrieveUpdateAPIView):
    """
    User profile view and update endpoint
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user
    
    @extend_schema(
        summary="Get user profile",
        description="Retrieve authenticated user's profile information",
        responses={
            200: UserProfileSerializer,
            401: OpenApiResponse(description="Authentication required"),
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @extend_schema(
        summary="Update user profile",
        description="Update authenticated user's profile information",
        responses={
            200: UserProfileSerializer,
            400: OpenApiResponse(description="Validation errors"),
            401: OpenApiResponse(description="Authentication required"),
        }
    )
    def patch(self, request, *args, **kwargs):
        return super().patch(request, *args, **kwargs)


class EmailVerificationView(APIView):
    """
    Email verification endpoint
    """
    permission_classes = [permissions.AllowAny]
    
    @extend_schema(
        summary="Verify email address",
        description="Verify user's email address using verification token",
        request=EmailVerificationSerializer,
        responses={
            200: OpenApiResponse(description="Email verified successfully"),
            400: OpenApiResponse(description="Invalid or expired token"),
        }
    )
    def post(self, request):
        """Verify user's email address"""
        serializer = EmailVerificationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.save()
        
        return Response({
            'message': 'Email verified successfully',
            'user_id': str(user.id)
        }, status=status.HTTP_200_OK)


class ResendVerificationView(APIView):
    """
    Resend email verification endpoint
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Resend verification email",
        description="Resend email verification link to user's email",
        responses={
            200: OpenApiResponse(description="Verification email sent"),
            400: OpenApiResponse(description="Email already verified"),
            429: OpenApiResponse(description="Rate limit exceeded"),
        }
    )
    def post(self, request):
        """Resend email verification"""
        user = request.user
        
        if user.email_verified:
            return Response({
                'error': 'Email is already verified'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create new verification token
        from .models import EmailVerification
        from .tasks import send_verification_email
        from django.utils import timezone
        from datetime import timedelta
        
        verification = EmailVerification.objects.create(
            user=user,
            expires_at=timezone.now() + timedelta(hours=24)
        )
        
        # Send verification email
        send_verification_email.delay(user.id, str(verification.token))
        
        return Response({
            'message': 'Verification email sent successfully'
        }, status=status.HTTP_200_OK)


class PasswordResetRequestView(APIView):
    """
    Password reset request endpoint
    """
    permission_classes = [permissions.AllowAny]
    
    @extend_schema(
        summary="Request password reset",
        description="Request password reset link via email",
        request=PasswordResetRequestSerializer,
        responses={
            200: OpenApiResponse(description="Reset email sent if account exists"),
            429: OpenApiResponse(description="Rate limit exceeded"),
        }
    )
    def post(self, request):
        """Request password reset"""
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        serializer.save()
        
        return Response({
            'message': 'If an account with this email exists, a password reset link has been sent.'
        }, status=status.HTTP_200_OK)


class PasswordResetView(APIView):
    """
    Password reset endpoint
    """
    permission_classes = [permissions.AllowAny]
    
    @extend_schema(
        summary="Reset password",
        description="Reset user password using reset token",
        request=PasswordResetSerializer,
        responses={
            200: OpenApiResponse(description="Password reset successfully"),
            400: OpenApiResponse(description="Invalid token or validation errors"),
        }
    )
    def post(self, request):
        """Reset user password"""
        serializer = PasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.save()
        
        return Response({
            'message': 'Password reset successfully',
            'user_id': str(user.id)
        }, status=status.HTTP_200_OK)


class ChangePasswordView(APIView):
    """
    Change password endpoint for authenticated users
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @extend_schema(
        summary="Change password",
        description="Change password for authenticated user",
        request=ChangePasswordSerializer,
        responses={
            200: OpenApiResponse(description="Password changed successfully"),
            400: OpenApiResponse(description="Validation errors"),
            401: OpenApiResponse(description="Authentication required"),
        }
    )
    def post(self, request):
        """Change user password"""
        serializer = ChangePasswordSerializer(data=request.data, user=request.user)
        serializer.is_valid(raise_exception=True)
        
        serializer.save()
        
        return Response({
            'message': 'Password changed successfully'
        }, status=status.HTTP_200_OK)


class UserDocumentView(ListCreateAPIView):
    """
    User document upload and list endpoint
    """
    serializer_class = UserDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UserDocument.objects.filter(user=self.request.user)
    
    @extend_schema(
        summary="List user documents",
        description="Get list of uploaded documents for authenticated user",
        responses={
            200: UserDocumentSerializer(many=True),
            401: OpenApiResponse(description="Authentication required"),
        }
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @extend_schema(
        summary="Upload document",
        description="Upload a new document for verification",
        request=UserDocumentSerializer,
        responses={
            201: UserDocumentSerializer,
            400: OpenApiResponse(description="Validation errors"),
            401: OpenApiResponse(description="Authentication required"),
        }
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@cache_page(60 * 15)  # Cache for 15 minutes
def user_stats(request):
    """
    Get user statistics
    """
    user = request.user
    
    # Get investment statistics
    from apps.investments.models import Investment
    from apps.transactions.models import Transaction
    
    investments = Investment.objects.filter(user=user)
    transactions = Transaction.objects.filter(user=user)
    
    stats = {
        'total_investments': investments.count(),
        'active_investments': investments.filter(status='active').count(),
        'portfolio_value': float(user.get_portfolio_value()),
        'total_invested': float(user.get_total_invested()),
        'total_transactions': transactions.count(),
        'pending_transactions': transactions.filter(status='pending').count(),
        'account_age_days': (timezone.now() - user.created_at).days,
        'verification_status': user.verification_status,
        'email_verified': user.email_verified,
        'phone_verified': user.phone_verified,
    }
    
    return Response(stats)


class UserViewSet(viewsets.ViewSet):
    """
    User management viewset for admins
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Only allow admins to view other users
        if self.request.user.is_staff:
            return User.objects.all()
        return User.objects.filter(id=self.request.user.id)

    @extend_schema(
        summary="Get user details",
        description="Get user details (admin only for other users)"
    )
    def retrieve(self, request, pk=None):
        user_id = pk or self.request.user.id

        # Users can only view their own profile unless they're admin
        if not request.user.is_staff and str(request.user.id) != user_id:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            user = User.objects.get(id=user_id)
            serializer = self.get_serializer(user)
            return Response(serializer.data)
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )

    @extend_schema(
        summary="Update user details",
        description="Update user details (admin only for other users)"
    )
    def update(self, request, pk=None):
        user_id = pk or self.request.user.id

        # Users can only update their own profile unless they're admin
        if not request.user.is_staff and str(request.user.id) != user_id:
            return Response(
                {'error': 'Permission denied'},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            user = User.objects.get(id=user_id)
            serializer = self.get_serializer(user, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data)
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_404_NOT_FOUND
            )


class UserDocumentViewSet(viewsets.ModelViewSet):
    """
    User documents viewset
    """
    queryset = UserDocument.objects.all()
    serializer_class = UserDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserDocument.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class UploadDocumentView(CreateAPIView):
    """
    Upload user document endpoint
    """
    serializer_class = UserDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = UserDocument.objects.all()

    @extend_schema(
        summary="Upload document",
        description="Upload verification document",
        responses={201: UserDocumentSerializer}
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        document = serializer.save()

        return Response(serializer.data, status=status.HTTP_201_CREATED)
