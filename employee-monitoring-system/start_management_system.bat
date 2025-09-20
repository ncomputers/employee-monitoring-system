@echo off
echo ================================================
echo Employee Monitoring System - Management System
echo ================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

REM Check if manage.py exists
if not exist "manage.py" (
    echo ERROR: manage.py not found
    echo Please run this script from the project root directory
    pause
    exit /b 1
)

REM Install requirements if needed
echo Checking dependencies...
pip install -r requirements-management.txt >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo WARNING: Failed to install some dependencies
    echo Continuing anyway...
)

echo.
echo Available commands:
echo   --start     Start all services
echo   --stop      Stop all services
echo   --restart   Restart all services
echo   --status    Show service status
echo   --build     Build agent executables
echo   --deploy    Deploy system
echo   --monitor   Start monitoring dashboard
echo   --test      Run system tests
echo   --logs      View system logs
echo   --help      Show detailed help
echo.

REM Show current status
echo Current system status:
python manage.py --status

echo.
echo To start the system, run:
echo   python manage.py --start
echo.
echo To start monitoring, run:
echo   python manage.py --monitor
echo.
echo For help, run:
echo   python manage.py --help
echo.
pause
