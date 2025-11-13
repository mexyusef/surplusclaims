#!/bin/bash

# SurplusClaims Investment Platform Setup Script
# This script sets up the complete development environment

set -e

echo "🚀 Setting up SurplusClaims Investment Platform..."
echo "=================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}$1${NC}"
}

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_status "Docker and Docker Compose are installed ✓"
}

# Check if Node.js is installed
check_node() {
    if ! command -v node &> /dev/null; then
        print_warning "Node.js is not installed. Installing via Docker..."
        return 1
    fi
    
    NODE_VERSION=$(node --version)
    print_status "Node.js version: $NODE_VERSION ✓"
    return 0
}

# Check if Python is installed
check_python() {
    if ! command -v python3 &> /dev/null; then
        print_warning "Python 3 is not installed. Using Docker for backend..."
        return 1
    fi
    
    PYTHON_VERSION=$(python3 --version)
    print_status "Python version: $PYTHON_VERSION ✓"
    return 0
}

# Create environment files
create_env_files() {
    print_header "Creating environment files..."
    
    # Backend environment
    if [ ! -f "backend/.env" ]; then
        cat > backend/.env << EOF
# Django Settings
DEBUG=True
SECRET_KEY=django-insecure-development-key-change-in-production
ALLOWED_HOSTS=localhost,127.0.0.1,backend

# Database
DB_NAME=surplus_claims
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# Redis
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Email (Development)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=localhost
EMAIL_PORT=1025
EMAIL_USE_TLS=False
DEFAULT_FROM_EMAIL=noreply@surplusclaims.com

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Investment Platform Settings
MIN_INVESTMENT_AMOUNT=1000
MAX_INVESTMENT_AMOUNT=1000000
COMMISSION_RATE=0.02
PLATFORM_FEE=0.005
EOF
        print_status "Created backend/.env"
    else
        print_status "backend/.env already exists"
    fi
    
    # Frontend environment
    if [ ! -f "frontend/.env" ]; then
        cat > frontend/.env << EOF
# API Configuration
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_WS_URL=ws://localhost:8000/ws

# App Configuration
REACT_APP_APP_NAME=SurplusClaims
REACT_APP_VERSION=1.0.0

# Development
GENERATE_SOURCEMAP=false
SKIP_PREFLIGHT_CHECK=true
EOF
        print_status "Created frontend/.env"
    else
        print_status "frontend/.env already exists"
    fi
}

# Setup backend
setup_backend() {
    print_header "Setting up Backend..."
    
    cd backend
    
    # Create virtual environment if Python is available
    if check_python; then
        if [ ! -d "venv" ]; then
            print_status "Creating Python virtual environment..."
            python3 -m venv venv
        fi
        
        print_status "Activating virtual environment..."
        source venv/bin/activate
        
        print_status "Installing Python dependencies..."
        pip install -r requirements/base.txt
        
        print_status "Running database migrations..."
        python manage.py migrate
        
        print_status "Creating superuser (optional)..."
        echo "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@surplusclaims.com', 'admin123') if not User.objects.filter(username='admin').exists() else None" | python manage.py shell
        
        print_status "Collecting static files..."
        python manage.py collectstatic --noinput
    else
        print_status "Python not available locally, will use Docker"
    fi
    
    cd ..
}

# Setup frontend
setup_frontend() {
    print_header "Setting up Frontend..."
    
    cd frontend
    
    if check_node; then
        print_status "Installing Node.js dependencies..."
        npm install
        
        print_status "Building frontend..."
        npm run build
    else
        print_status "Node.js not available locally, will use Docker"
    fi
    
    cd ..
}

# Setup Docker
setup_docker() {
    print_header "Setting up Docker environment..."
    
    print_status "Building Docker images..."
    docker-compose build
    
    print_status "Starting services..."
    docker-compose up -d db redis
    
    # Wait for database to be ready
    print_status "Waiting for database to be ready..."
    sleep 10
    
    print_status "Running database migrations..."
    docker-compose run --rm backend python manage.py migrate
    
    print_status "Creating superuser..."
    docker-compose run --rm backend python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@surplusclaims.com', 'admin123')
    print('Superuser created: admin / admin123')
else:
    print('Superuser already exists')
"
    
    print_status "Collecting static files..."
    docker-compose run --rm backend python manage.py collectstatic --noinput
}

# Create sample data
create_sample_data() {
    print_header "Creating sample data..."
    
    docker-compose run --rm backend python manage.py shell -c "
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.investments.models import InvestmentPackage
from apps.authentication.models import User
from decimal import Decimal
from django.utils import timezone
from datetime import timedelta

# Create sample investment packages
packages = [
    {
        'name': 'Tech Growth Fund',
        'description': 'Invest in high-growth technology companies with strong fundamentals and market potential.',
        'short_description': 'High-growth tech investments with 15% expected returns.',
        'minimum_investment': Decimal('1000.00'),
        'maximum_investment': Decimal('50000.00'),
        'target_amount': Decimal('1000000.00'),
        'expected_return_rate': Decimal('15.00'),
        'risk_level': 'medium',
        'investment_term_months': 12,
        'status': 'active',
        'start_date': timezone.now(),
        'end_date': timezone.now() + timedelta(days=90),
        'maturity_date': timezone.now() + timedelta(days=365),
        'slug': 'tech-growth-fund',
        'featured': True,
    },
    {
        'name': 'Real Estate Portfolio',
        'description': 'Diversified real estate investment portfolio focusing on commercial and residential properties.',
        'short_description': 'Stable real estate returns with 12% expected yield.',
        'minimum_investment': Decimal('5000.00'),
        'maximum_investment': Decimal('100000.00'),
        'target_amount': Decimal('2000000.00'),
        'expected_return_rate': Decimal('12.00'),
        'risk_level': 'low',
        'investment_term_months': 24,
        'status': 'active',
        'start_date': timezone.now(),
        'end_date': timezone.now() + timedelta(days=60),
        'maturity_date': timezone.now() + timedelta(days=730),
        'slug': 'real-estate-portfolio',
        'featured': True,
    },
    {
        'name': 'Green Energy Fund',
        'description': 'Sustainable energy investments in solar, wind, and other renewable energy projects.',
        'short_description': 'Sustainable energy investments with 18% growth potential.',
        'minimum_investment': Decimal('2500.00'),
        'maximum_investment': Decimal('75000.00'),
        'target_amount': Decimal('1500000.00'),
        'expected_return_rate': Decimal('18.00'),
        'risk_level': 'high',
        'investment_term_months': 18,
        'status': 'active',
        'start_date': timezone.now(),
        'end_date': timezone.now() + timedelta(days=120),
        'maturity_date': timezone.now() + timedelta(days=547),
        'slug': 'green-energy-fund',
        'featured': True,
    }
]

admin_user = User.objects.get(username='admin')

for pkg_data in packages:
    pkg_data['created_by'] = admin_user
    package, created = InvestmentPackage.objects.get_or_create(
        slug=pkg_data['slug'],
        defaults=pkg_data
    )
    if created:
        print(f'Created investment package: {package.name}')
    else:
        print(f'Investment package already exists: {package.name}')

print('Sample data creation completed!')
"
    
    print_status "Sample data created successfully!"
}

# Main setup function
main() {
    print_header "SurplusClaims Investment Platform Setup"
    echo "This script will set up the complete development environment."
    echo ""
    
    # Check prerequisites
    check_docker
    
    # Create environment files
    create_env_files
    
    # Setup components
    setup_backend
    setup_frontend
    setup_docker
    create_sample_data
    
    print_header "Setup Complete! 🎉"
    echo ""
    print_status "Your SurplusClaims Investment Platform is ready!"
    echo ""
    echo "📋 Access Information:"
    echo "   Frontend:     http://localhost:3000"
    echo "   Backend API:  http://localhost:8000/api"
    echo "   Admin Panel:  http://localhost:8000/admin"
    echo "   API Docs:     http://localhost:8000/api/docs"
    echo ""
    echo "🔑 Admin Credentials:"
    echo "   Username: admin"
    echo "   Password: admin123"
    echo ""
    echo "🚀 To start the platform:"
    echo "   docker-compose up -d"
    echo ""
    echo "📊 To view logs:"
    echo "   docker-compose logs -f"
    echo ""
    echo "🛑 To stop the platform:"
    echo "   docker-compose down"
    echo ""
    print_status "Happy coding! 💻"
}

# Run main function
main "$@"
