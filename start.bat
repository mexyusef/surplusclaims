@echo off
echo Starting SurplusClaims Investment Platform...
echo.
echo Backend will run on port 8000
echo Frontend will run on port 9999
echo.

:: Start backend in a new window
echo Starting Django backend...
start "Django Backend" cmd /k "cd backend && python manage.py runserver 8000"

:: Wait a moment for backend to start
timeout /t 3 /nobreak >nul

:: Start frontend in a new window
echo Starting React frontend...
start "React Frontend" cmd /k "cd frontend && set PORT=9999 && bun start"

echo.
echo ========================================
echo   SurplusClaims Platform Starting...
echo ========================================
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:9999
echo API: http://localhost:8000/api
echo.
echo Press any key to stop all services...
pause >nul

:: Kill processes when user presses a key
echo.
echo Stopping all services...
taskkill /f /im python.exe >nul 2>&1
taskkill /f /im bun.exe >nul 2>&1
taskkill /f /im node.exe >nul 2>&1
echo All services stopped.
pause