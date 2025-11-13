@echo off
echo Starting Dev Environment...
echo.

:: Start backend
start "Backend" cmd /k "cd backend && python manage.py runserver 8000"

:: Start frontend
start "Frontend" cmd /k "cd frontend && PORT=9999 bun start"

echo Backend: http://localhost:8000
echo Frontend: http://localhost:9999
echo.
echo Both services started in separate windows.
echo Close this window or press any key to continue...
pause