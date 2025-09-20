@echo off
setlocal enabledelayedexpansion

REM Employee Monitoring Agent Admin Installer
REM This script requires administrator privileges and will prompt for UAC elevation
REM Usage: install-agent-admin.bat <server_url> [agent_name]

if "%1"=="" (
    echo Usage: install-agent-admin.bat ^<server_url^> [agent_name]
    echo Example: install-agent-admin.bat http://localhost:8000 MyComputer
    echo.
    echo This installer requires Administrator privileges for full system monitoring capabilities.
    pause
    exit /b 1
)

REM Check if running as administrator - if not, restart with UAC prompt
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ===============================================
    echo ADMINISTRATOR PRIVILEGES REQUIRED
    echo ===============================================
    echo This installer requires Administrator privileges to:
    echo - Install Windows Service with SYSTEM privileges
    echo - Access system-level monitoring capabilities
    echo - Configure registry settings
    echo - Enable full application monitoring
    echo - Allow screenshot capture of all windows
    echo - Monitor file system access
    echo - Track network connections
    echo.
    echo Restarting with Administrator privileges...
    echo.
    
    REM Create a temporary script to restart with admin privileges
    echo @echo off > "%temp%\restart_admin.bat"
    echo cd /d "%~dp0" >> "%temp%\restart_admin.bat"
    echo "%~f0" %* >> "%temp%\restart_admin.bat"
    echo del "%%temp%%\restart_admin.bat" >> "%temp%\restart_admin.bat"
    
    REM Run the temporary script as administrator
    powershell -Command "Start-Process -FilePath '%temp%\restart_admin.bat' -Verb RunAs"
    exit /b 0
)

set SERVER_URL=%1
set AGENT_NAME=%2
if "%AGENT_NAME%"=="" set AGENT_NAME=%COMPUTERNAME%

set SERVICE_NAME=EmployeeMonitoringAgent
set SERVICE_DISPLAY_NAME=Employee Monitoring Agent
set SERVICE_DESCRIPTION=Monitors employee computer activity with full system access
set INSTALL_DIR=C:\Program Files\EmployeeMonitoringAgent
set AGENT_EXE=%INSTALL_DIR%\EmployeeMonitoringAgent.exe
set CONFIG_FILE=%INSTALL_DIR%\agent-config.json
set MANIFEST_FILE=%INSTALL_DIR%\app.manifest

echo ===============================================
echo Employee Monitoring Agent - Admin Installer
echo ===============================================
echo Server URL: %SERVER_URL%
echo Agent Name: %AGENT_NAME%
echo Install Directory: %INSTALL_DIR%
echo Privileges: SYSTEM (Highest)
echo ===============================================
echo.
echo Installing with full system monitoring capabilities:
echo ✓ Full application monitoring (including system apps)
echo ✓ Screenshot capture of all windows
echo ✓ Keystroke logging (if enabled)
echo ✓ File system access monitoring
echo ✓ Registry monitoring
echo ✓ Process monitoring with full details
echo ✓ Network connection tracking
echo ✓ System-level performance monitoring
echo.

REM Create installation directory with proper permissions
echo Creating installation directory with SYSTEM permissions...
if not exist "%INSTALL_DIR%" (
    mkdir "%INSTALL_DIR%"
    icacls "%INSTALL_DIR%" /grant "SYSTEM:(OI)(CI)F" /T
    icacls "%INSTALL_DIR%" /grant "Administrators:(OI)(CI)F" /T
    icacls "%INSTALL_DIR%" /grant "Users:(OI)(CI)RX" /T
)

REM Check if agent executable exists
if not exist "%AGENT_EXE%" (
    echo Agent executable not found at: %AGENT_EXE%
    echo Please ensure the agent executable is in the same directory as this installer
    pause
    exit /b 1
)

REM Stop and remove existing service if it exists
echo Checking for existing service...
sc query %SERVICE_NAME% >nul 2>&1
if %errorLevel% equ 0 (
    echo Stopping existing service...
    sc stop %SERVICE_NAME% >nul 2>&1
    timeout /t 5 /nobreak >nul
    
    echo Removing existing service...
    sc delete %SERVICE_NAME% >nul 2>&1
    timeout /t 3 /nobreak >nul
)

REM Create UAC manifest for admin privileges
echo Creating UAC manifest for admin privileges...
(
echo ^<?xml version="1.0" encoding="UTF-8" standalone="yes"?^>
echo ^<assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0"^>
echo   ^<trustInfo xmlns="urn:schemas-microsoft-com:asm.v3"^>
echo     ^<security^>
echo       ^<requestedPrivileges^>
echo         ^<requestedExecutionLevel level="requireAdministrator" uiAccess="false"/^>
echo       ^</requestedPrivileges^>
echo     ^</security^>
echo   ^</trustInfo^>
echo   ^<compatibility xmlns="urn:schemas-microsoft-com:compatibility.v1"^>
echo     ^<application^>
echo       ^<supportedOS Id="{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}"/^>
echo       ^<supportedOS Id="{1f676c76-80e1-4239-95bb-83d0f6d0da78}"/^>
echo       ^<supportedOS Id="{4a2f28e3-53b9-4441-ba9c-d69d4a4a6e38}"/^>
echo       ^<supportedOS Id="{35138b9a-5d96-4fbd-8e2d-a2440225f93a}"/^>
echo       ^<supportedOS Id="{4a2f28e3-53b9-4441-ba9c-d69d4a4a6e38}"/^>
echo     ^</application^>
echo   ^</compatibility^>
echo ^</assembly^>
) > "%MANIFEST_FILE%"

REM Create enhanced configuration with admin capabilities
echo Creating enhanced configuration for admin monitoring...
(
echo {
echo   "AgentConfiguration": {
echo     "ServerUrl": "%SERVER_URL%",
echo     "AgentName": "%AGENT_NAME%",
echo     "HeartbeatInterval": 30,
echo     "DataSyncInterval": 60,
echo     "TrackApplications": true,
echo     "TrackWebsites": true,
echo     "TrackKeystrokes": true,
echo     "TrackScreenshots": true,
echo     "TrackFileAccess": true,
echo     "TrackRegistryAccess": true,
echo     "TrackNetworkConnections": true,
echo     "TrackSystemProcesses": true,
echo     "TrackPerformanceMetrics": true,
echo     "AllowedApplications": [],
echo     "BlockedApplications": [],
echo     "AllowedWebsites": [],
echo     "BlockedWebsites": [],
echo     "WorkHoursStart": "09:00",
echo     "WorkHoursEnd": "17:00",
echo     "WorkDays": [1, 2, 3, 4, 5],
echo     "AdminMode": true,
echo     "SystemLevelAccess": true,
echo     "ScreenshotAllWindows": true,
echo     "MonitorSystemApps": true,
echo     "RegistryMonitoring": true,
echo     "FileSystemMonitoring": true,
echo     "NetworkMonitoring": true,
echo     "ProcessMonitoring": true,
echo     "PerformanceMonitoring": true
echo   }
echo }
) > "%CONFIG_FILE%"

REM Set proper permissions on configuration file
icacls "%CONFIG_FILE%" /grant "SYSTEM:(OI)F" /T
icacls "%CONFIG_FILE%" /grant "Administrators:(OI)F" /T

REM Install Windows Service with SYSTEM privileges
echo Installing Windows Service with SYSTEM privileges...
sc create %SERVICE_NAME% binPath= "%AGENT_EXE%" start= auto DisplayName= "%SERVICE_DISPLAY_NAME%" obj= "LocalSystem"
if %errorLevel% neq 0 (
    echo Failed to create service!
    pause
    exit /b 1
)

REM Configure service security descriptor for full access
echo Configuring service security for full system access...
sc sdset %SERVICE_NAME% "D:(A;;CCLCSWRPWPDTLOCRRC;;;SY)(A;;CCDCLCSWRPWPDTLOCRSDRCWDWO;;;BA)(A;;CCLCSWLOCRRC;;;AU)(A;;CCLCSWRPWPDTLOCRRC;;;PU)"

REM Set service description
sc description %SERVICE_NAME% "%SERVICE_DESCRIPTION%"

REM Configure service recovery options
echo Configuring service recovery options...
sc failure %SERVICE_NAME% reset= 86400 actions= restart/5000/restart/10000/restart/30000

REM Start service
echo Starting service with SYSTEM privileges...
sc start %SERVICE_NAME%
if %errorLevel% neq 0 (
    echo Failed to start service!
    echo Check Windows Event Log for details.
    pause
    exit /b 1
)

REM Wait and check service status
timeout /t 5 /nobreak >nul
sc query %SERVICE_NAME% | find "RUNNING" >nul
if %errorLevel% equ 0 (
    echo ===============================================
    echo ADMIN INSTALLATION COMPLETED SUCCESSFULLY!
    echo ===============================================
    echo Service Name: %SERVICE_NAME%
    echo Service Status: RUNNING
    echo Service Account: SYSTEM (Highest Privileges)
    echo Install Directory: %INSTALL_DIR%
    echo Server URL: %SERVER_URL%
    echo Configuration: %CONFIG_FILE%
    echo Manifest: %MANIFEST_FILE%
    echo.
    echo Admin Capabilities Enabled:
    echo ✓ Full system application monitoring
    echo ✓ Screenshot capture of all windows
    echo ✓ Keystroke logging
    echo ✓ File system access monitoring
    echo ✓ Registry monitoring
    echo ✓ Process monitoring with full details
    echo ✓ Network connection tracking
    echo ✓ System-level performance monitoring
    echo.
    echo To uninstall, run: sc delete %SERVICE_NAME%
    echo To view logs: eventvwr.msc ^> Windows Logs ^> Application
) else (
    echo Service installed but failed to start.
    echo Check Windows Event Log for details.
    echo Event Viewer: eventvwr.msc ^> Windows Logs ^> Application
)

echo.
pause
