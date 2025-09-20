@echo off
echo Installing Employee Monitoring Agent...

REM Check for admin privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo This script requires administrator privileges.
    echo Please run as administrator.
    pause
    exit /b 1
)

REM Copy executable to Program Files
set "INSTALL_DIR=C:\Program Files\EmployeeMonitoringAgent"
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

copy "bin\Release\net6.0-windows\win-x64\publish\EmployeeMonitoringAgent.exe" "%INSTALL_DIR%\"
copy "bin\Release\net6.0-windows\win-x64\publish\appsettings.json" "%INSTALL_DIR%\"

REM Install as Windows Service
sc create "EmployeeMonitoringAgent" binPath="%INSTALL_DIR%\EmployeeMonitoringAgent.exe" start=auto DisplayName="Employee Monitoring Agent"

if %errorLevel% equ 0 (
    echo Service installed successfully.
    echo Starting service...
    sc start "EmployeeMonitoringAgent"
    echo Installation complete!
) else (
    echo Failed to install service.
)

pause