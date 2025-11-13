"""
Pytest configuration for SurplusClaims Investment Platform
"""

import os
import sys
import django
from django.conf import settings

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'surplus_claims_platform.settings.test')

# Configure Django
django.setup()

# Test settings
if not settings.configured:
    settings.configure(
        DEBUG=True,
        DATABASES={
            'default': {
                'ENGINE': 'django.db.backends.sqlite3',
                'NAME': ':memory:',
            }
        },
        INSTALLED_APPS=[
            'django.contrib.auth',
            'django.contrib.contenttypes',
            'django.contrib.sessions',
            'django.contrib.messages',
            'django.contrib.staticfiles',
            'rest_framework',
            'rest_framework_simplejwt',
            'corsheaders',
            'django_filters',
            'drf_spectacular',
            'apps.authentication',
            'apps.investments',
            'apps.transactions',
            'apps.support',
            'apps.partners',
            'apps.analytics',
        ],
        SECRET_KEY='test-secret-key-for-testing-only',
        USE_TZ=True,
        PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'],  # Fast hashing for tests
        REST_FRAMEWORK={
            'DEFAULT_AUTHENTICATION_CLASSES': [
                'rest_framework_simplejwt.authentication.JWTAuthentication',
            ],
            'DEFAULT_PERMISSION_CLASSES': [
                'rest_framework.permissions.IsAuthenticated',
            ],
            'TEST_REQUEST_DEFAULT_FORMAT': 'json',
        },
        SIMPLE_JWT={
            'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
            'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
            'ALGORITHM': 'HS256',
            'SIGNING_KEY': 'test-signing-key',
        },
        CORS_ALLOWED_ORIGINS=[
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ],
        EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
        MEDIA_ROOT='/tmp/test_media',
        STATIC_ROOT='/tmp/test_static',
    )

# Import pytest plugins
import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from decimal import Decimal
from datetime import datetime, timedelta

User = get_user_model()


@pytest.fixture(scope='session')
def django_db_setup():
    """Setup database for testing"""
    from django.core.management import call_command
    call_command('migrate', verbosity=0, interactive=False)


@pytest.fixture
def api_client():
    """API client fixture"""
    return APIClient()


@pytest.fixture
def api_client_authenticated():
    """Authenticated API client fixture"""
    user = User.objects.create_user(
        email='testuser@example.com',
        password='testpass123',
        first_name='Test',
        last_name='User'
    )

    client = APIClient()
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    return client


@pytest.fixture
def api_client_admin():
    """Admin API client fixture"""
    admin_user = User.objects.create_user(
        email='admin@example.com',
        password='adminpass123',
        first_name='Admin',
        last_name='User',
        is_staff=True,
        is_superuser=True
    )

    client = APIClient()
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(admin_user)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

    return client


@pytest.fixture
def test_user():
    """Test user fixture"""
    return User.objects.create_user(
        email='testuser@example.com',
        password='testpass123',
        first_name='Test',
        last_name='User',
        phone_number='+1234567890',
        date_of_birth=datetime(1990, 1, 1).date(),
        address_line_1='123 Test St',
        city='Test City',
        state='Test State',
        postal_code='12345',
        country='Test Country',
        risk_tolerance='moderate',
        investment_experience='intermediate'
    )


@pytest.fixture
def test_admin_user():
    """Test admin user fixture"""
    return User.objects.create_user(
        email='admin@example.com',
        password='adminpass123',
        first_name='Admin',
        last_name='User',
        is_staff=True,
        is_superuser=True
    )


@pytest.fixture
def investment_package(test_admin_user):
    """Test investment package fixture"""
    from apps.investments.models import InvestmentPackage

    return InvestmentPackage.objects.create(
        name='Test Investment Package',
        description='A test investment package for testing purposes',
        short_description='Test package short description',
        minimum_investment=Decimal('1000.00'),
        target_amount=Decimal('100000.00'),
        expected_return_rate=Decimal('10.50'),
        risk_level='medium',
        investment_term_months=12,
        status='active',
        start_date=datetime.now(),
        end_date=datetime.now() + timedelta(days=90),
        maturity_date=datetime.now() + timedelta(days=365),
        slug='test-investment-package',
        featured=True,
        created_by=test_admin_user
    )


@pytest.fixture
def investment(test_user, investment_package):
    """Test investment fixture"""
    from apps.investments.models import Investment

    return Investment.objects.create(
        user=test_user,
        package=investment_package,
        amount=Decimal('5000.00'),
        shares=Decimal('5.0000'),
        price_per_share=Decimal('1000.00'),
        status='active',
        investment_date=datetime.now(),
        maturity_date=datetime.now() + timedelta(days=365),
        current_value=Decimal('5200.00'),
        total_returns=Decimal('200.00')
    )


@pytest.fixture
def wallet(test_user):
    """Test wallet fixture"""
    from apps.transactions.models import Wallet

    return Wallet.objects.create(
        user=test_user,
        balance=Decimal('10000.00')
    )


@pytest.fixture
def transaction(test_user, wallet):
    """Test transaction fixture"""
    from apps.transactions.models import Transaction

    return Transaction.objects.create(
        user=test_user,
        transaction_type='deposit',
        amount=Decimal('5000.00'),
        fee=Decimal('0.00'),
        net_amount=Decimal('5000.00'),
        status='completed',
        payment_method='bank_transfer',
        reference_number='TEST001',
        description='Test deposit transaction',
        processed_at=datetime.now()
    )


@pytest.fixture
def support_ticket(test_user):
    """Test support ticket fixture"""
    from apps.support.models import SupportTicket

    return SupportTicket.objects.create(
        user=test_user,
        subject='Test Support Ticket',
        description='This is a test support ticket for testing purposes',
        category='general',
        priority='medium',
        status='open'
    )


@pytest.fixture
def partner(test_user):
    """Test partner fixture"""
    from apps.partners.models import Partner

    return Partner.objects.create(
        user=test_user,
        partner_code='TEST001',
        business_name='Test Business',
        partner_type='individual',
        status='active',
        base_commission_rate=Decimal('0.0500'),
        total_referrals=5,
        active_referrals=3,
        total_commission=Decimal('250.00'),
        paid_commission=Decimal('100.00'),
        pending_commission=Decimal('150.00')
    )


@pytest.fixture
def sample_investment_packages():
    """Multiple sample investment packages for testing"""
    from apps.investments.models import InvestmentPackage

    packages = []
    for i in range(3):
        package = InvestmentPackage.objects.create(
            name=f'Test Package {i + 1}',
            description=f'Description for test package {i + 1}',
            short_description=f'Short description {i + 1}',
            minimum_investment=Decimal('1000.00') * (i + 1),
            target_amount=Decimal('100000.00'),
            expected_return_rate=Decimal('8.00') + (i * 2),
            risk_level=['low', 'medium', 'high'][i],
            investment_term_months=12,
            status='active',
            start_date=datetime.now(),
            end_date=datetime.now() + timedelta(days=90),
            maturity_date=datetime.now() + timedelta(days=365),
            slug=f'test-package-{i + 1}',
            featured=i == 0
        )
        packages.append(package)

    return packages


# Test utilities
@pytest.fixture
def create_jwt_token(user):
    """Create JWT token for user"""
    from rest_framework_simplejwt.tokens import RefreshToken
    refresh = RefreshToken.for_user(user)
    return str(refresh.access_token)


@pytest.fixture
def upload_test_file():
    """Create a test file for upload testing"""
    from io import BytesIO
    from django.core.files.uploadedfile import SimpleUploadedFile

    file_content = b'test file content'
    return SimpleUploadedFile(
        "test_file.txt",
        file_content,
        content_type="text/plain"
    )


@pytest.fixture
def upload_test_image():
    """Create a test image for upload testing"""
    from io import BytesIO
    from django.core.files.uploadedfile import SimpleUploadedFile
    from PIL import Image

    # Create a simple test image
    image = Image.new('RGB', (100, 100), color='red')
    buffer = BytesIO()
    image.save(buffer, format='JPEG')
    buffer.seek(0)

    return SimpleUploadedFile(
        "test_image.jpg",
        buffer.getvalue(),
        content_type="image/jpeg"
    )


# Custom assertions
@pytest.fixture
def assert_valid_json_response():
    """Assert that response contains valid JSON"""
    def _assert_valid_json_response(response, status_code=200):
        assert response.status_code == status_code
        assert response['content-type'] == 'application/json'
        return response.json()
    return _assert_valid_json_response


@pytest.fixture
def assert_valid_jwt_token():
    """Assert that token is a valid JWT"""
    def _assert_valid_jwt_token(token):
        import jwt
        from django.conf import settings

        assert isinstance(token, str)
        assert len(token) > 100  # JWT tokens are typically long

        # Try to decode the token
        decoded = jwt.decode(token, settings.SIMPLE_JWT['SIGNING_KEY'], algorithms=[settings.SIMPLE_JWT['ALGORITHM']])
        assert 'user_id' in decoded
        assert 'exp' in decoded

        return decoded
    return _assert_valid_jwt_token


# Test markers
pytest_plugins = [
    "django.db.backends",
    "django.test.client",
    "django.contrib.auth",
]