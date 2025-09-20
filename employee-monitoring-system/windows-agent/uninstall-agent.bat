@echo off
echo Uninstalling Employee Monitoring Agent...

REM Check for admin privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo This script requires administrator privileges.
    echo Please run as administrator.
    pause
    exit /b 1
)

REM Stop and delete service
echo Stopping service...
sc stop "EmployeeMonitoringAgent"
sc delete "EmployeeMonitoringAgent"

REM Remove files
set "INSTALL_DIR=C:\Program Files\EmployeeMonitoringAgent"
if exist "%INSTALL_DIR%" (
    echo Removing files...
    rmdir /s /q "%INSTALL_DIR%"
)

echo Uninstallation complete!
pause
