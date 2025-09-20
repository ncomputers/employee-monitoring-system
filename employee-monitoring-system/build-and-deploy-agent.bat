@echo off
setlocal enabledelayedexpansion

REM Employee Monitoring Agent - Build and Deploy Script
REM This script builds the agent and prepares it for deployment

set AGENT_DIR=windows-agent
set OUTPUT_DIR=dist
set VERSION=1.0.0
set BUILD_CONFIG=Release

echo ===============================================
echo Employee Monitoring Agent - Build and Deploy
echo ===============================================
echo Version: %VERSION%
echo Build Configuration: %BUILD_CONFIG%
echo ===============================================

REM Check if we're in the right directory
if not exist "%AGENT_DIR%\EmployeeMonitoringAgent.csproj" (
    echo Error: Agent project not found!
    echo Please run this script from the project root directory.
    pause
    exit /b 1
)

REM Create output directory
if exist "%OUTPUT_DIR%" rmdir /s /q "%OUTPUT_DIR%"
mkdir "%OUTPUT_DIR%"

REM Build the agent
echo.
echo Building agent...
cd "%AGENT_DIR%"

REM Restore packages
echo Restoring packages...
dotnet restore
if %errorLevel% neq 0 (
    echo Failed to restore packages!
    pause
    exit /b 1
)

REM Build project
echo Building project...
dotnet build --configuration %BUILD_CONFIG%
if %errorLevel% neq 0 (
    echo Build failed!
    pause
    exit /b 1
)

REM Publish application
echo Publishing application...
dotnet publish --configuration %BUILD_CONFIG% --output "..\%OUTPUT_DIR%\agent" --self-contained false --runtime win-x64
if %errorLevel% neq 0 (
    echo Publish failed!
    pause
    exit /b 1
)

cd ..

REM Create distribution package
echo.
echo Creating distribution package...

REM Copy agent files
xcopy "%OUTPUT_DIR%\agent\*" "%OUTPUT_DIR%\EmployeeMonitoringAgent\" /E /I /Y

REM Copy installer scripts
copy "%AGENT_DIR%\install-agent.ps1" "%OUTPUT_DIR%\EmployeeMonitoringAgent\"
copy "%AGENT_DIR%\install-agent.bat" "%OUTPUT_DIR%\EmployeeMonitoringAgent\"
copy "%AGENT_DIR%\README.md" "%OUTPUT_DIR%\EmployeeMonitoringAgent\"

REM Copy configuration template
copy "%AGENT_DIR%\appsettings.json" "%OUTPUT_DIR%\EmployeeMonitoringAgent\"

REM Create version file
echo %VERSION% > "%OUTPUT_DIR%\EmployeeMonitoringAgent\version.txt"

REM Create installation instructions
(
echo Employee Monitoring Agent Installation Instructions
echo ==================================================
echo.
echo 1. Download the EmployeeMonitoringAgent folder
echo 2. Extract to a temporary location
echo 3. Run as Administrator:
echo    - PowerShell: .\install-agent.ps1 -ServerUrl "http://your-server:8000"
echo    - Batch: install-agent.bat http://your-server:8000
echo.
echo For more information, see README.md
) > "%OUTPUT_DIR%\EmployeeMonitoringAgent\INSTALL.txt"

REM Create ZIP package
echo.
echo Creating ZIP package...
cd "%OUTPUT_DIR%"
powershell -command "Compress-Archive -Path 'EmployeeMonitoringAgent\*' -DestinationPath 'EmployeeMonitoringAgent-v%VERSION%.zip' -Force"
cd ..

REM Create installer package
echo.
echo Creating installer package...
mkdir "%OUTPUT_DIR%\Installer"
xcopy "%OUTPUT_DIR%\EmployeeMonitoringAgent\*" "%OUTPUT_DIR%\Installer\" /E /I /Y

REM Create advanced installer
(
echo @echo off
echo setlocal enabledelayedexpansion
echo.
echo REM Advanced Employee Monitoring Agent Installer
echo REM Version: %VERSION%
echo.
echo if "%%1"=="" ^(
echo     echo Usage: install-advanced.bat ^<server_url^> [agent_name]
echo     echo Example: install-advanced.bat http://localhost:8000 MyAgent
echo     pause
echo     exit /b 1
echo ^)
echo.
echo set SERVER_URL=%%1
echo set AGENT_NAME=%%2
echo if "%%AGENT_NAME%%"=="" set AGENT_NAME=%%COMPUTERNAME%%
echo.
echo echo Installing Employee Monitoring Agent v%VERSION%...
echo echo Server URL: %%SERVER_URL%%
echo echo Agent Name: %%AGENT_NAME%%
echo.
echo REM Call the main installer
echo call install-agent.bat "%%SERVER_URL%%" "%%AGENT_NAME%%"
echo.
echo echo Installation completed!
echo pause
) > "%OUTPUT_DIR%\Installer\install-advanced.bat"

REM Create ZIP installer
cd "%OUTPUT_DIR%"
powershell -command "Compress-Archive -Path 'Installer\*' -DestinationPath 'EmployeeMonitoringAgent-Installer-v%VERSION%.zip' -Force"
cd ..

REM Display results
echo.
echo ===============================================
echo Build and Deploy Completed!
echo ===============================================
echo.
echo Output Directory: %OUTPUT_DIR%\
echo.
echo Packages Created:
echo - EmployeeMonitoringAgent-v%VERSION%.zip (Agent Package)
echo - EmployeeMonitoringAgent-Installer-v%VERSION%.zip (Installer Package)
echo.
echo Agent Files:
echo - EmployeeMonitoringAgent.exe (Main executable)
echo - install-agent.ps1 (PowerShell installer)
echo - install-agent.bat (Batch installer)
echo - agent-config.json (Configuration template)
echo - README.md (Documentation)
echo.
echo To deploy:
echo 1. Upload packages to web server
echo 2. Update download links in frontend
echo 3. Test installation on target machines
echo.
echo To test locally:
echo 1. cd %OUTPUT_DIR%\EmployeeMonitoringAgent
echo 2. .\install-agent.ps1 -ServerUrl "http://localhost:8000"
echo.

REM Ask if user wants to test
set /p TEST="Do you want to test the agent installation? (y/n): "
if /i "%TEST%"=="y" (
    echo.
    echo Starting test...
    cd "%OUTPUT_DIR%\EmployeeMonitoringAgent"
    echo Testing agent build...
    if exist "EmployeeMonitoringAgent.exe" (
        echo Agent executable found!
        echo You can now test with: .\install-agent.ps1 -ServerUrl "http://localhost:8000"
    ) else (
        echo Error: Agent executable not found!
    )
    cd ..\..
)

echo.
echo Build and deploy process completed!
pause
