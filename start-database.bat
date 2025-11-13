@echo off
REM SurplusClaims Platform Database Layer Startup Script for Windows

echo 🚀 Starting SurplusClaims Platform Database Layer...

REM Check if Docker is running
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not running. Please start Docker first.
    pause
    exit /b 1
)

REM Start the database services
echo 📦 Starting PostgreSQL and Redis services...
docker-compose -f docker-compose-db.yml up -d

REM Wait for services to be ready
echo ⏳ Waiting for services to be ready...
timeout /t 10 /nobreak >nul

REM Check if PostgreSQL is ready
echo 🔍 Checking PostgreSQL connection...
:check_postgres
docker exec surplus_postgres_dev pg_isready -U postgres >nul 2>&1
if %errorlevel% neq 0 (
    echo Waiting for PostgreSQL...
    timeout /t 2 /nobreak >nul
    goto check_postgres
)

REM Check if Redis services are ready
echo 🔍 Checking Redis connections...
for %%s in (surplus_redis_main surplus_redis_cache surplus_redis_celery) do (
    :check_redis_%%s
    docker exec %%s redis-cli ping >nul 2>&1
    if %errorlevel% neq 0 (
        echo Waiting for %%s...
        timeout /t 1 /nobreak >nul
        goto check_redis_%%s
    )
)

echo ✅ Database layer is ready!
echo.
echo 📊 Service URLs:
echo   PostgreSQL: localhost:5432
echo   Redis Main: localhost:6379
echo   Redis Cache: localhost:6380
echo   Redis Celery: localhost:6381
echo   pgAdmin: http://localhost:5050
echo   Redis Commander: http://localhost:8081
echo.
echo 🔐 Database Credentials:
echo   Database: surplus_claims_platform
echo   Username: postgres
echo   Password: postgres123
echo.
echo 🎯 Next steps:
echo   1. Activate your Python virtual environment
echo   2. Run: cd backend
echo   3. Run: python manage.py migrate --settings=surplus_claims_platform.settings_external
echo   4. Run: python manage.py runserver --settings=surplus_claims_platform.settings_external
echo.
pause