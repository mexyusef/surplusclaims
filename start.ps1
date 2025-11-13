# SurplusClaims Platform Startup Script
# PowerShell script to start both backend and frontend services

param(
    [switch]$Clean,
    [switch]$Help
)

# Color output functions
function Write-ColorOutput($Message, $Color = "White") {
    Write-Host $Message -ForegroundColor $Color
}

# Show help
if ($Help) {
    Write-ColorOutput "SurplusClaims Investment Platform - Startup Script" "Cyan"
    Write-ColorOutput "Usage: .\start.ps1 [options]" "White"
    Write-ColorOutput ""
    Write-ColorOutput "Options:" "Yellow"
    Write-ColorOutput "  -Clean     Clean logs and temporary files before starting" "White"
    Write-ColorOutput "  -Help      Show this help message" "White"
    Write-ColorOutput ""
    Write-ColorOutput "Services:" "Yellow"
    Write-ColorOutput "  Backend:  http://localhost:8000" "Green"
    Write-ColorOutput "  Frontend: http://localhost:9999" "Green"
    Write-ColorOutput "  API:      http://localhost:8000/api" "Green"
    exit
}

# Clean option
if ($Clean) {
    Write-ColorOutput "Cleaning temporary files..." "Yellow"
    if (Test-Path "logs") {
        Remove-Item "logs\*" -Force -Recurse
        Write-ColorOutput "Logs cleaned." "Green"
    }
}

# Main startup
Write-ColorOutput "========================================" "Cyan"
Write-ColorOutput "  SurplusClaims Investment Platform" "Cyan"
Write-ColorOutput "========================================" "Cyan"
Write-ColorOutput ""

# Check directories
if (-not (Test-Path "backend")) {
    Write-ColorOutput "Error: Backend directory not found!" "Red"
    Write-ColorOutput "Please run this script from the project root." "Red"
    exit 1
}

if (-not (Test-Path "frontend")) {
    Write-ColorOutput "Error: Frontend directory not found!" "Red"
    Write-ColorOutput "Please run this script from the project root." "Red"
    exit 1
}

# Create logs directory
if (-not (Test-Path "logs")) {
    New-Item -ItemType Directory -Path "logs" | Out-Null
}

Write-ColorOutput "Starting services..." "Green"
Write-ColorOutput ""

# Start backend
Write-ColorOutput "Starting Django backend on port 8000..." "Yellow"
$BackendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD\backend
    python manage.py runserver 8000
} -Name "Backend"

# Wait for backend to start
Write-ColorOutput "Waiting for backend to initialize..." "Blue"
Start-Sleep -Seconds 5

# Check if backend is running
try {
    $Response = Invoke-WebRequest -Uri "http://localhost:8000" -TimeoutSec 2 -ErrorAction Stop
    Write-ColorOutput "✓ Backend is running on http://localhost:8000" "Green"
} catch {
    Write-ColorOutput "⚠ Backend may still be starting..." "Yellow"
}

# Start frontend
Write-ColorOutput "Starting React frontend on port 9999..." "Yellow"
$FrontendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD\frontend
    $env:PORT = "9999"
    bun start
} -Name "Frontend"

# Wait for frontend to start
Write-ColorOutput "Waiting for frontend to initialize..." "Blue"
Start-Sleep -Seconds 10

Write-ColorOutput ""
Write-ColorOutput "========================================" "Green"
Write-ColorOutput "    Services Started Successfully!" "Green"
Write-ColorOutput "========================================" "Green"
Write-ColorOutput ""
Write-ColorOutput "Access URLs:" "Cyan"
Write-ColorOutput "  Frontend: http://localhost:9999" "White"
Write-ColorOutput "  Backend:  http://localhost:8000" "White"
Write-ColorOutput "  API:      http://localhost:8000/api" "White"
Write-ColorOutput ""
Write-ColorOutput "Press Ctrl+C to stop all services" "Magenta"
Write-ColorOutput ""

# Handle graceful shutdown
try {
    # Keep script running
    while ($true) {
        Start-Sleep -Seconds 1

        # Check if jobs are still running
        $BackendState = Get-Job -Name "Backend" -ErrorAction SilentlyContinue
        $FrontendState = Get-Job -Name "Frontend" -ErrorAction SilentlyContinue

        if (-not $BackendState -or $BackendState.State -eq "Failed") {
            Write-ColorOutput "Backend job failed or stopped!" "Red"
            break
        }

        if (-not $FrontendState -or $FrontendState.State -eq "Failed") {
            Write-ColorOutput "Frontend job failed or stopped!" "Red"
            break
        }
    }
} finally {
    # Cleanup jobs
    Write-ColorOutput ""
    Write-ColorOutput "Shutting down services..." "Yellow"

    Get-Job | Stop-Job -Force
    Get-Job | Remove-Job -Force

    # Kill any remaining processes
    Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
    Get-Process bun -ErrorAction SilentlyContinue | Stop-Process -Force
    Get-Process node -ErrorAction SilentlyContinue | Stop-Process -Force

    Write-ColorOutput "All services stopped." "Green"
}