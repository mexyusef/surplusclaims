@echo off
setlocal enabledelayedexpansion

:: Configuration
set BACKEND_PORT=8000
set FRONTEND_PORT=9999
set PROJECT_NAME=SurplusClaims Investment Platform

:: Color codes for better output
set "RED=[91m"
set "GREEN=[92m"
set "YELLOW=[93m"
set "BLUE=[94m"
set "MAGENTA=[95m"
set "CYAN=[96m"
set "WHITE=[97m"
set "RESET=[0m"

echo %CYAN%
echo ========================================
echo   %PROJECT_NAME%
echo ========================================
echo%RESET%

:: Check if directories exist
if not exist "backend" (
    echo %RED%Error: Backend directory not found!%RESET%
    echo Please make sure you're running this from the project root.
    pause
    exit /b 1
)

if not exist "frontend" (
    echo %RED%Error: Frontend directory not found!%RESET%
    echo Please make sure you're running this from the project root.
    pause
    exit /b 1
)

:: Create logs directory if it doesn't exist
if not exist "logs" mkdir logs

echo %GREEN%Starting services...%RESET%
echo.

:: Start backend
echo %YELLOW%Starting Django backend on port %BACKEND_PORT%...%RESET%
start "Django Backend" cmd /c "cd backend && echo %CYAN%Backend starting...%RESET% && python manage.py runserver %BACKEND_PORT% > ../logs/backend.log 2>&1"

:: Wait for backend to initialize
echo %BLUE%Waiting for backend to initialize...%RESET%
timeout /t 5 /nobreak >nul

:: Check if backend is running
curl -s http://localhost:%BACKEND_PORT% >nul 2>&1
if %errorlevel% equ 0 (
    echo %GREEN%✓ Backend is running on http://localhost:%BACKEND_PORT%%RESET%
) else (
    echo %YELLOW%⚠ Backend may still be starting...%RESET%
)

:: Start frontend
echo %YELLOW%Starting React frontend on port %FRONTEND_PORT%...%RESET%
start "React Frontend" cmd /c "cd frontend && echo %CYAN%Frontend starting...%RESET% && set PORT=%FRONTEND_PORT% && bun start > ../logs/frontend.log 2>&1"

:: Wait for frontend to initialize
echo %BLUE%Waiting for frontend to initialize...%RESET%
timeout /t 10 /nobreak >nul

echo.
echo %GREEN%=========================================%RESET%
echo %GREEN%    Services Started Successfully!    %RESET%
echo %GREEN%=========================================%RESET%
echo.
echo %CYAN%Access URLs:%RESET%
echo   Frontend: %WHITE%http://localhost:%FRONTEND_PORT%%RESET%
echo   Backend:  %WHITE%http://localhost:%BACKEND_PORT%%RESET%
echo   API:      %WHITE%http://localhost:%BACKEND_PORT%/api%RESET%
echo.
echo %YELLOW%Log files:%RESET%
echo   Backend:  %WHITE%logs/backend.log%RESET%
echo   Frontend: %WHITE%logs/frontend.log%RESET%
echo.
echo %MAGENTA%Press Ctrl+C to stop all services%RESET%
echo.

:: Keep the script running and handle graceful shutdown
:loop
timeout /t 1 /nobreak >nul
goto loop

:: This section will execute when Ctrl+C is pressed
:shutdown
echo.
echo %YELLOW%Shutting down services...%RESET%
taskkill /f /im python.exe >nul 2>&1
taskkill /f /im bun.exe >nul 2>&1
taskkill /f /im node.exe >nul 2>&1
echo %GREEN%All services stopped.%RESET%
pause