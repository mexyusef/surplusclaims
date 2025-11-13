"""
Authentication serializers for SurplusClaims Investment Platform
"""

from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta
import uuid

from .models import User, EmailVerification, PasswordReset, UserDocument
from .tasks import send_verification_email, send_password_reset_email


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    User registration serializer with validation
    """
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    terms_accepted = serializers.BooleanField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'email', 'password', 'password_confirm', 'first_name', 'last_name',
            'phone_number', 'date_of_birth', 'account_type', 'risk_tolerance',
            'investment_experience', 'address_line_1', 'address_line_2',
            'city', 'state', 'postal_code', 'country', 'terms_accepted',
            'marketing_emails'
        ]
        extra_kwargs = {
            'email': {'required': True},
            'first_name': {'required': True},
            'last_name': {'required': True},
        }
    
    def validate(self, attrs):
        """Validate registration data"""
        # Check password confirmation
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords do not match")
        
        # Check terms acceptance
        if not attrs.get('terms_accepted'):
            raise serializers.ValidationError("You must accept the terms and conditions")
        
        # Check age requirement (18+)
        if attrs.get('date_of_birth'):
            age = (timezone.now().date() - attrs['date_of_birth']).days / 365.25
            if age < 18:
                raise serializers.ValidationError("You must be at least 18 years old to register")
        
        return attrs
    
    def create(self, validated_data):
        """Create new user account"""
        # Remove non-model fields
        validated_data.pop('password_confirm')
        validated_data.pop('terms_accepted')
        
        # Extract password
        password = validated_data.pop('password')
        
        # Create user
        user = User.objects.create_user(
            username=validated_data['email'],
            **validated_data
        )
        user.set_password(password)
        user.save()
        
        # Create email verification token
        verification = EmailVerification.objects.create(
            user=user,
            expires_at=timezone.now() + timedelta(hours=24)
        )
        
        # Send verification email
        send_verification_email.delay(user.id, str(verification.token))
        
        return user


class UserLoginSerializer(TokenObtainPairSerializer):
    """
    Custom login serializer with additional validation
    """
    email = serializers.EmailField()
    password = serializers.CharField()
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove username field and use email
        self.fields.pop('username', None)
    
    def validate(self, attrs):
        """Validate login credentials"""
        email = attrs.get('email')
        password = attrs.get('password')
        
        if email and password:
            # Authenticate user
            user = authenticate(
                request=self.context.get('request'),
                username=email,
                password=password
            )
            
            if not user:
                raise serializers.ValidationError("Invalid email or password")
            
            if not user.is_active:
                raise serializers.ValidationError("Account is disabled")
            
            # Update attrs for parent class
            attrs['username'] = email
            
        return super().validate(attrs)
    
    @classmethod
    def get_token(cls, user):
        """Get token with custom claims"""
        token = super().get_token(user)
        
        # Add custom claims
        token['email'] = user.email
        token['full_name'] = user.full_name
        token['account_type'] = user.account_type
        token['is_verified'] = user.is_verified
        
        return token


class UserProfileSerializer(serializers.ModelSerializer):
    """
    User profile serializer for viewing and updating
    """
    full_name = serializers.CharField(read_only=True)
    portfolio_value = serializers.SerializerMethodField()
    total_invested = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name',
            'phone_number', 'date_of_birth', 'account_type', 'verification_status',
            'risk_tolerance', 'investment_experience', 'address_line_1',
            'address_line_2', 'city', 'state', 'postal_code', 'country',
            'email_verified', 'phone_verified', 'two_factor_enabled',
            'marketing_emails', 'portfolio_value', 'total_invested',
            'created_at', 'last_login'
        ]
        read_only_fields = [
            'id', 'email', 'verification_status', 'email_verified',
            'phone_verified', 'created_at', 'last_login'
        ]
    
    def get_portfolio_value(self, obj):
        """Get user's total portfolio value"""
        return float(obj.get_portfolio_value())
    
    def get_total_invested(self, obj):
        """Get user's total invested amount"""
        return float(obj.get_total_invested())


class EmailVerificationSerializer(serializers.Serializer):
    """
    Email verification serializer
    """
    token = serializers.UUIDField()
    
    def validate_token(self, value):
        """Validate verification token"""
        try:
            verification = EmailVerification.objects.get(token=value)
            
            if not verification.is_valid:
                raise serializers.ValidationError("Invalid or expired verification token")
            
            return verification
        except EmailVerification.DoesNotExist:
            raise serializers.ValidationError("Invalid verification token")
    
    def save(self):
        """Mark email as verified"""
        verification = self.validated_data['token']
        user = verification.user
        
        # Mark email as verified
        user.email_verified = True
        user.save()
        
        # Mark verification as used
        verification.used = True
        verification.save()
        
        return user


class PasswordResetRequestSerializer(serializers.Serializer):
    """
    Password reset request serializer
    """
    email = serializers.EmailField()
    
    def validate_email(self, value):
        """Validate email exists"""
        try:
            user = User.objects.get(email=value, is_active=True)
            return user
        except User.DoesNotExist:
            # Don't reveal if email exists or not
            return None
    
    def save(self):
        """Create password reset token and send email"""
        user = self.validated_data.get('email')
        
        if user:
            # Create password reset token
            reset = PasswordReset.objects.create(
                user=user,
                expires_at=timezone.now() + timedelta(hours=2)
            )
            
            # Send reset email
            send_password_reset_email.delay(user.id, str(reset.token))
        
        return True


class PasswordResetSerializer(serializers.Serializer):
    """
    Password reset serializer
    """
    token = serializers.UUIDField()
    password = serializers.CharField(validators=[validate_password])
    password_confirm = serializers.CharField()
    
    def validate(self, attrs):
        """Validate reset data"""
        # Check password confirmation
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords do not match")
        
        # Validate token
        try:
            reset = PasswordReset.objects.get(token=attrs['token'])
            
            if not reset.is_valid:
                raise serializers.ValidationError("Invalid or expired reset token")
            
            attrs['reset'] = reset
        except PasswordReset.DoesNotExist:
            raise serializers.ValidationError("Invalid reset token")
        
        return attrs
    
    def save(self):
        """Reset user password"""
        reset = self.validated_data['reset']
        password = self.validated_data['password']
        
        # Update user password
        user = reset.user
        user.set_password(password)
        user.save()
        
        # Mark reset as used
        reset.used = True
        reset.save()
        
        return user


class ChangePasswordSerializer(serializers.Serializer):
    """
    Change password serializer for authenticated users
    """
    current_password = serializers.CharField()
    new_password = serializers.CharField(validators=[validate_password])
    new_password_confirm = serializers.CharField()
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
    
    def validate_current_password(self, value):
        """Validate current password"""
        if not self.user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect")
        return value
    
    def validate(self, attrs):
        """Validate password change data"""
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords do not match")
        return attrs
    
    def save(self):
        """Change user password"""
        self.user.set_password(self.validated_data['new_password'])
        self.user.save()
        return self.user


class UserDocumentSerializer(serializers.ModelSerializer):
    """
    User document upload serializer
    """
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = UserDocument
        fields = [
            'id', 'document_type', 'file', 'file_url', 'original_filename',
            'file_size', 'verification_status', 'verification_notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'original_filename', 'file_size', 'verification_status',
            'verification_notes', 'created_at', 'updated_at'
        ]
    
    def get_file_url(self, obj):
        """Get file URL"""
        if obj.file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.file.url)
            return obj.file.url
        return None
    
    def create(self, validated_data):
        """Create document with metadata"""
        file = validated_data['file']
        
        # Extract file metadata
        validated_data['original_filename'] = file.name
        validated_data['file_size'] = file.size
        validated_data['mime_type'] = getattr(file, 'content_type', 'application/octet-stream')
        
        # Set user from context
        validated_data['user'] = self.context['request'].user
        
        return super().create(validated_data)
