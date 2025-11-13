#!/bin/bash

# SurplusClaims Platform Database Layer Startup Script
# This script starts the external database services

echo "🚀 Starting SurplusClaims Platform Database Layer..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Start the database services
echo "📦 Starting PostgreSQL and Redis services..."
docker-compose -f docker-compose-db.yml up -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Check if PostgreSQL is ready
echo "🔍 Checking PostgreSQL connection..."
until docker exec surplus_postgres_dev pg_isready -U postgres > /dev/null 2>&1; do
    echo "Waiting for PostgreSQL..."
    sleep 2
done

# Check if Redis services are ready
echo "🔍 Checking Redis connections..."
for redis_service in surplus_redis_main surplus_redis_cache surplus_redis_celery; do
    until docker exec $redis_service redis-cli ping > /dev/null 2>&1; do
        echo "Waiting for $redis_service..."
        sleep 1
    done
done

echo "✅ Database layer is ready!"
echo ""
echo "📊 Service URLs:"
echo "  PostgreSQL: localhost:5432"
echo "  Redis Main: localhost:6379"
echo "  Redis Cache: localhost:6380"
echo "  Redis Celery: localhost:6381"
echo "  pgAdmin: http://localhost:5050"
echo "  Redis Commander: http://localhost:8081"
echo ""
echo "🔐 Database Credentials:"
echo "  Database: surplus_claims_platform"
echo "  Username: postgres"
echo "  Password: postgres123"
echo ""
echo "🎯 Next steps:"
echo "  1. Activate your Python virtual environment"
echo "  2. Run: cd backend"
echo "  3. Run: python manage.py migrate --settings=surplus_claims_platform.settings_external"
echo "  4. Run: python manage.py runserver --settings=surplus_claims_platform.settings_external"