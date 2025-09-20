@echo off
echo Updating Employee Monitoring Agent...

REM Check for admin privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo This script requires administrator privileges.
    echo Please run as administrator.
    pause
    exit /b 1
)

echo Stopping service...
sc stop "EmployeeMonitoringAgent"
timeout /t 3 /nobreak >nul

echo Copying new executable...
copy "bin\Release\net6.0-windows\win-x64\publish\EmployeeMonitoringAgent.exe" "C:\Program Files\EmployeeMonitoringAgent\" /Y
copy "bin\Release\net6.0-windows\win-x64\publish\appsettings.json" "C:\Program Files\EmployeeMonitoringAgent\" /Y

echo Starting service...
sc start "EmployeeMonitoringAgent"

if %errorLevel% equ 0 (
    echo Update complete! Service restarted with new executable.
) else (
    echo Failed to restart service.
)

pause
