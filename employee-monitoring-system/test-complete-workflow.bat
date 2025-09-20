@echo off
setlocal enabledelayedexpansion

REM Complete Employee Monitoring System Workflow Test
REM This script tests the entire system from backend to agent

set SERVER_URL=http://localhost:8000
set TEST_DIR=test-output
set LOG_FILE=%TEST_DIR%\workflow-test.log

echo ===============================================
echo Complete Employee Monitoring System Test
echo ===============================================
echo Server URL: %SERVER_URL%
echo Test Directory: %TEST_DIR%
echo ===============================================

REM Create test directory
if not exist "%TEST_DIR%" mkdir "%TEST_DIR%"

REM Start logging
echo Test started at %DATE% %TIME% > "%LOG_FILE%"

REM Test 1: Start Backend Server
echo.
echo Test 1: Starting Backend Server...
cd backend
start /B "BackendServer" python main.py > "..\%TEST_DIR%\backend.log" 2>&1
cd ..

REM Wait for server to start
echo Waiting for server to start...
timeout /t 10 /nobreak >nul

REM Test 2: Check Server Health
echo.
echo Test 2: Checking Server Health...
curl -s "%SERVER_URL%/api/agents/" > "%TEST_DIR%\server-response.json" 2>nul
if exist "%TEST_DIR%\server-response.json" (
    echo Server is responding!
    echo Server Health: PASSED >> "%LOG_FILE%"
) else (
    echo Server is not responding!
    echo Server Health: FAILED >> "%LOG_FILE%"
    goto :cleanup
)

REM Test 3: Test Agent Download Endpoints
echo.
echo Test 3: Testing Agent Download Endpoints...
curl -s "%SERVER_URL%/api/agents/download/powershell-installer?server_url=%SERVER_URL%" > "%TEST_DIR%\installer.ps1" 2>nul
if exist "%TEST_DIR%\installer.ps1" (
    echo PowerShell installer downloaded!
    echo Agent Download: PASSED >> "%LOG_FILE%"
) else (
    echo Failed to download installer!
    echo Agent Download: FAILED >> "%LOG_FILE%"
)

REM Test 4: Test Agent Registration
echo.
echo Test 4: Testing Agent Registration...
curl -s -X POST "%SERVER_URL%/api/agents/register" -H "Content-Type: application/json" -d "{\"agent_id\":\"TEST_AGENT_123\",\"name\":\"Test Agent\",\"computer_name\":\"TEST-COMPUTER\",\"ip_address\":\"127.0.0.1\",\"os_version\":\"Windows 10\",\"version\":\"1.0.0\",\"capabilities\":{\"track_applications\":true,\"track_websites\":true}}" > "%TEST_DIR%\registration-response.json" 2>nul
if exist "%TEST_DIR%\registration-response.json" (
    echo Agent registration successful!
    echo Agent Registration: PASSED >> "%LOG_FILE%"
) else (
    echo Agent registration failed!
    echo Agent Registration: FAILED >> "%LOG_FILE%"
)

REM Test 5: Test Monitoring Data Submission
echo.
echo Test 5: Testing Monitoring Data Submission...
curl -s -X POST "%SERVER_URL%/api/monitoring/data/bulk" -H "Content-Type: application/json" -d "{\"agent_id\":\"TEST_AGENT_123\",\"timestamp\":\"2024-01-01T00:00:00Z\",\"data\":[{\"data_type\":\"application\",\"data\":{\"name\":\"notepad.exe\",\"title\":\"Test\"},\"timestamp\":\"2024-01-01T00:00:00Z\"}]}" > "%TEST_DIR%\data-response.json" 2>nul
if exist "%TEST_DIR%\data-response.json" (
    echo Monitoring data submitted successfully!
    echo Data Submission: PASSED >> "%LOG_FILE%"
) else (
    echo Monitoring data submission failed!
    echo Data Submission: FAILED >> "%LOG_FILE%"
)

REM Test 6: Test Frontend
echo.
echo Test 6: Testing Frontend...
curl -s "%SERVER_URL%/" > "%TEST_DIR%\frontend.html" 2>nul
if exist "%TEST_DIR%\frontend.html" (
    echo Frontend is accessible!
    echo Frontend: PASSED >> "%LOG_FILE%"
) else (
    echo Frontend is not accessible!
    echo Frontend: FAILED >> "%LOG_FILE%"
)

REM Test 7: Test Agent Download Page
echo.
echo Test 7: Testing Agent Download Page...
curl -s "%SERVER_URL%/agent-download.html" > "%TEST_DIR%\agent-download.html" 2>nul
if exist "%TEST_DIR%\agent-download.html" (
    echo Agent download page is accessible!
    echo Agent Download Page: PASSED >> "%LOG_FILE%"
) else (
    echo Agent download page is not accessible!
    echo Agent Download Page: FAILED >> "%LOG_FILE%"
)

REM Test 8: Build Agent (if .NET is available)
echo.
echo Test 8: Testing Agent Build...
cd windows-agent
if exist "EmployeeMonitoringAgent.csproj" (
    dotnet build --configuration Release > "..\%TEST_DIR%\agent-build.log" 2>&1
    if %errorLevel% equ 0 (
        echo Agent build successful!
        echo Agent Build: PASSED >> "..\%LOG_FILE%"
    ) else (
        echo Agent build failed!
        echo Agent Build: FAILED >> "..\%LOG_FILE%"
    )
) else (
    echo Agent project not found!
    echo Agent Build: SKIPPED >> "..\%LOG_FILE%"
)
cd ..

REM Test 9: Test Agent Installation Scripts
echo.
echo Test 9: Testing Agent Installation Scripts...
if exist "windows-agent\install-agent.ps1" (
    echo PowerShell installer found!
    echo PowerShell Installer: PASSED >> "%LOG_FILE%"
) else (
    echo PowerShell installer not found!
    echo PowerShell Installer: FAILED >> "%LOG_FILE%"
)

if exist "windows-agent\install-agent.bat" (
    echo Batch installer found!
    echo Batch Installer: PASSED >> "%LOG_FILE%"
) else (
    echo Batch installer not found!
    echo Batch Installer: FAILED >> "%LOG_FILE%"
)

REM Generate Test Report
echo.
echo ===============================================
echo Generating Test Report...
echo ===============================================

(
echo Employee Monitoring System - Complete Workflow Test Report
echo ==========================================================
echo Test Date: %DATE% %TIME%
echo Server URL: %SERVER_URL%
echo.
echo Test Results:
echo ------------
) > "%TEST_DIR%\test-report.txt"

type "%LOG_FILE%" >> "%TEST_DIR%\test-report.txt"

(
echo.
echo Files Created:
echo -------------
echo - Backend Log: %TEST_DIR%\backend.log
echo - Server Response: %TEST_DIR%\server-response.json
echo - Installer: %TEST_DIR%\installer.ps1
echo - Registration Response: %TEST_DIR%\registration-response.json
echo - Data Response: %TEST_DIR%\data-response.json
echo - Frontend: %TEST_DIR%\frontend.html
echo - Agent Download Page: %TEST_DIR%\agent-download.html
echo - Agent Build Log: %TEST_DIR%\agent-build.log
echo.
echo Next Steps:
echo -----------
echo 1. Review test results above
echo 2. Check individual log files for details
echo 3. Test agent installation on target machine
echo 4. Verify data collection in dashboard
echo 5. Test real-time monitoring features
) >> "%TEST_DIR%\test-report.txt"

REM Display summary
echo.
echo ===============================================
echo Test Summary
echo ===============================================
type "%TEST_DIR%\test-report.txt"

REM Ask if user wants to open test directory
set /p OPEN="Do you want to open the test output directory? (y/n): "
if /i "%OPEN%"=="y" (
    explorer "%TEST_DIR%"
)

:cleanup
REM Stop backend server
echo.
echo Stopping backend server...
taskkill /F /IM python.exe >nul 2>&1

echo.
echo Test completed! Check %TEST_DIR%\test-report.txt for details.
pause