"""
Tests for authentication app
"""

import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from decimal import Decimal

User = get_user_model()


@pytest.mark.django_db
class TestUserRegistration:
    """Test user registration endpoint"""

    def test_register_user_success(self, api_client):
        """Test successful user registration"""
        url = reverse('auth:register')
        data = {
            'email': 'newuser@example.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'first_name': 'John',
            'last_name': 'Doe',
            'terms_accepted': True,
            'marketing_emails': False
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_201_CREATED
        assert 'message' in response.data
        assert 'user_id' in response.data
        assert response.data['email'] == 'newuser@example.com'

        # Verify user was created
        user = User.objects.get(email='newuser@example.com')
        assert user.first_name == 'John'
        assert user.last_name == 'Doe'
        assert user.check_password('testpass123')

    def test_register_user_password_mismatch(self, api_client):
        """Test registration with password mismatch"""
        url = reverse('auth:register')
        data = {
            'email': 'newuser@example.com',
            'password': 'testpass123',
            'password_confirm': 'differentpass',
            'first_name': 'John',
            'last_name': 'Doe',
            'terms_accepted': True
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'Passwords do not match' in str(response.data)

    def test_register_user_email_exists(self, api_client, test_user):
        """Test registration with existing email"""
        url = reverse('auth:register')
        data = {
            'email': test_user.email,
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'first_name': 'John',
            'last_name': 'Doe',
            'terms_accepted': True
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'already exists' in str(response.data)

    def test_register_user_terms_not_accepted(self, api_client):
        """Test registration without accepting terms"""
        url = reverse('auth:register')
        data = {
            'email': 'newuser@example.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'first_name': 'John',
            'last_name': 'Doe',
            'terms_accepted': False
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'terms and conditions' in str(response.data)

    def test_register_user_underage(self, api_client):
        """Test registration with user under 18"""
        from datetime import date, timedelta

        url = reverse('auth:register')
        data = {
            'email': 'newuser@example.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'first_name': 'John',
            'last_name': 'Doe',
            'date_of_birth': date.today() - timedelta(days=365 * 17),  # 17 years old
            'terms_accepted': True
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert '18 years old' in str(response.data)


@pytest.mark.django_db
class TestUserLogin:
    """Test user login endpoint"""

    def test_login_success(self, api_client, test_user):
        """Test successful login"""
        url = reverse('auth:login')
        data = {
            'email': test_user.email,
            'password': 'testpass123'
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_200_OK
        assert 'access' in response.data
        assert 'refresh' in response.data
        assert 'user' in response.data
        assert response.data['user']['email'] == test_user.email

    def test_login_invalid_credentials(self, api_client, test_user):
        """Test login with invalid credentials"""
        url = reverse('auth:login')
        data = {
            'email': test_user.email,
            'password': 'wrongpassword'
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert 'Invalid email or password' in str(response.data)

    def test_login_nonexistent_user(self, api_client):
        """Test login with non-existent user"""
        url = reverse('auth:login')
        data = {
            'email': 'nonexistent@example.com',
            'password': 'testpass123'
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert 'Invalid email or password' in str(response.data)

    def test_login_inactive_user(self, api_client):
        """Test login with inactive user"""
        user = User.objects.create_user(
            email='inactive@example.com',
            password='testpass123',
            first_name='Inactive',
            last_name='User',
            is_active=False
        )

        url = reverse('auth:login')
        data = {
            'email': user.email,
            'password': 'testpass123'
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert 'disabled' in str(response.data)


@pytest.mark.django_db
class TestUserProfile:
    """Test user profile endpoints"""

    def test_get_profile_authenticated(self, api_client_authenticated, test_user):
        """Test getting user profile when authenticated"""
        url = reverse('auth:profile')

        response = api_client_authenticated.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == test_user.email
        assert response.data['first_name'] == test_user.first_name
        assert 'portfolio_value' in response.data
        assert 'total_invested' in response.data

    def test_get_profile_unauthenticated(self, api_client):
        """Test getting profile when not authenticated"""
        url = reverse('auth:profile')

        response = api_client.get(url)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_update_profile_success(self, api_client_authenticated, test_user):
        """Test updating user profile"""
        url = reverse('auth:profile')
        data = {
            'first_name': 'Updated',
            'last_name': 'Name',
            'phone_number': '+1234567890',
            'marketing_emails': True
        }

        response = api_client_authenticated.patch(url, data)

        assert response.status_code == status.HTTP_200_OK
        assert response.data['first_name'] == 'Updated'
        assert response.data['last_name'] == 'Name'
        assert response.data['phone_number'] == '+1234567890'

        # Verify user was updated
        test_user.refresh_from_db()
        assert test_user.first_name == 'Updated'
        assert test_user.last_name == 'Name'

    def test_update_profile_readonly_fields(self, api_client_authenticated, test_user):
        """Test updating read-only fields should fail"""
        url = reverse('auth:profile')
        data = {
            'email': 'newemail@example.com',
            'verification_status': 'verified'
        }

        response = api_client_authenticated.patch(url, data)

        # Email should not be updated
        test_user.refresh_from_db()
        assert test_user.email != 'newemail@example.com'


@pytest.mark.django_db
class TestEmailVerification:
    """Test email verification endpoints"""

    def test_verify_email_success(self, api_client, test_user):
        """Test successful email verification"""
        from apps.authentication.models import EmailVerification
        from django.utils import timezone
        from datetime import timedelta

        # Create verification token
        verification = EmailVerification.objects.create(
            user=test_user,
            expires_at=timezone.now() + timedelta(hours=24)
        )

        url = reverse('auth:verify-email')
        data = {'token': str(verification.token)}

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_200_OK
        assert 'Email verified successfully' in response.data['message']

        # Verify user is marked as verified
        test_user.refresh_from_db()
        assert test_user.email_verified is True

    def test_verify_email_invalid_token(self, api_client):
        """Test email verification with invalid token"""
        url = reverse('auth:verify-email')
        data = {'token': 'invalid-uuid-token'}

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'Invalid verification token' in str(response.data)

    def test_verify_email_expired_token(self, api_client, test_user):
        """Test email verification with expired token"""
        from apps.authentication.models import EmailVerification
        from django.utils import timezone
        from datetime import timedelta

        # Create expired verification token
        verification = EmailVerification.objects.create(
            user=test_user,
            expires_at=timezone.now() - timedelta(hours=1)  # Expired
        )

        url = reverse('auth:verify-email')
        data = {'token': str(verification.token)}

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'expired' in str(response.data)


@pytest.mark.django_db
class TestPasswordReset:
    """Test password reset endpoints"""

    def test_password_reset_request_success(self, api_client, test_user):
        """Test successful password reset request"""
        url = reverse('auth:password-reset')
        data = {'email': test_user.email}

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_200_OK
        assert 'password reset link has been sent' in response.data['message']

    def test_password_reset_request_nonexistent_email(self, api_client):
        """Test password reset request with non-existent email"""
        url = reverse('auth:password-reset')
        data = {'email': 'nonexistent@example.com'}

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_200_OK
        assert 'If an account with this email exists' in response.data['message']

    def test_password_reset_success(self, api_client, test_user):
        """Test successful password reset"""
        from apps.authentication.models import PasswordReset
        from django.utils import timezone
        from datetime import timedelta

        # Create reset token
        reset = PasswordReset.objects.create(
            user=test_user,
            expires_at=timezone.now() + timedelta(hours=1)
        )

        url = reverse('auth:password-reset-confirm')
        data = {
            'token': str(reset.token),
            'password': 'newpass123',
            'password_confirm': 'newpass123'
        }

        response = api_client.post(url, data)

        assert response.status_code == status.HTTP_200_OK
        assert 'Password reset successfully' in response.data['message']

        # Verify password was changed
        test_user.refresh_from_db()
        assert test_user.check_password('newpass123')

    def test_change_password_success(self, api_client_authenticated, test_user):
        """Test successful password change"""
        url = reverse('auth:change-password')
        data = {
            'current_password': 'testpass123',
            'new_password': 'newpass123',
            'new_password_confirm': 'newpass123'
        }

        response = api_client_authenticated.post(url, data)

        assert response.status_code == status.HTTP_200_OK
        assert 'Password changed successfully' in response.data['message']

        # Verify password was changed
        test_user.refresh_from_db()
        assert test_user.check_password('newpass123')

    def test_change_password_wrong_current_password(self, api_client_authenticated, test_user):
        """Test password change with wrong current password"""
        url = reverse('auth:change-password')
        data = {
            'current_password': 'wrongpassword',
            'new_password': 'newpass123',
            'new_password_confirm': 'newpass123'
        }

        response = api_client_authenticated.post(url, data)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'incorrect' in str(response.data)


@pytest.mark.django_db
class TestUserDocuments:
    """Test user document upload endpoints"""

    def test_upload_document_success(self, api_client_authenticated, test_user, upload_test_file):
        """Test successful document upload"""
        url = reverse('auth:upload-document')
        data = {
            'document_type': 'id',
            'file': upload_test_file
        }

        response = api_client_authenticated.post(url, data, format='multipart')

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['document_type'] == 'id'
        assert response.data['original_filename'] == upload_test_file.name

    def test_upload_document_unauthenticated(self, api_client, upload_test_file):
        """Test document upload when not authenticated"""
        url = reverse('auth:upload-document')
        data = {
            'document_type': 'id',
            'file': upload_test_file
        }

        response = api_client.post(url, data, format='multipart')

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_list_documents_success(self, api_client_authenticated, test_user):
        """Test listing user documents"""
        # Create a document first
        from apps.authentication.models import UserDocument
        document = UserDocument.objects.create(
            user=test_user,
            document_type='id',
            file='test_files/test.jpg',
            original_filename='test.jpg',
            file_size=1024,
            mime_type='image/jpeg'
        )

        url = reverse('auth:user-document-list')

        response = api_client_authenticated.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        assert response.data[0]['document_type'] == 'id'

    def test_upload_document_large_file(self, api_client_authenticated, upload_test_file):
        """Test uploading a file that's too large"""
        # Mock a large file (this would need actual file size checking in the serializer)
        url = reverse('auth:upload-document')

        # Create a file that exceeds the limit
        from io import BytesIO
        from django.core.files.uploadedfile import SimpleUploadedFile

        large_file = SimpleUploadedFile(
            "large_file.txt",
            b"x" * (11 * 1024 * 1024),  # 11MB
            content_type="text/plain"
        )

        data = {
            'document_type': 'id',
            'file': large_file
        }

        response = api_client_authenticated.post(url, data, format='multipart')

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert 'File size cannot exceed' in str(response.data)