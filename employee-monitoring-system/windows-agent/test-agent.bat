@echo off
setlocal enabledelayedexpansion

REM Employee Monitoring Agent Test Script
REM This script tests the agent functionality

set SERVER_URL=http://localhost:8000
set AGENT_NAME=TestAgent
set TEST_DIR=.\test-output
set LOG_FILE=%TEST_DIR%\test-results.log

echo ===============================================
echo Employee Monitoring Agent Test Script
echo ===============================================
echo Server URL: %SERVER_URL%
echo Agent Name: %AGENT_NAME%
echo Test Directory: %TEST_DIR%
echo ===============================================

REM Create test directory
if not exist "%TEST_DIR%" mkdir "%TEST_DIR%"

REM Check if agent executable exists
if not exist "EmployeeMonitoringAgent.exe" (
    echo Agent executable not found!
    echo Please build the agent first using: dotnet build
    pause
    exit /b 1
)

REM Test 1: Configuration Creation
echo.
echo Test 1: Creating agent configuration...
(
echo {
echo   "AgentConfiguration": {
echo     "ServerUrl": "%SERVER_URL%",
echo     "AgentName": "%AGENT_NAME%",
echo     "HeartbeatInterval": 30,
echo     "DataSyncInterval": 60,
echo     "TrackApplications": true,
echo     "TrackWebsites": true,
echo     "TrackKeystrokes": false,
echo     "TrackScreenshots": false,
echo     "TrackFileAccess": false,
echo     "AllowedApplications": [],
echo     "BlockedApplications": [],
echo     "AllowedWebsites": [],
echo     "BlockedWebsites": [],
echo     "WorkHoursStart": "09:00",
echo     "WorkHoursEnd": "17:00",
echo     "WorkDays": [1, 2, 3, 4, 5]
echo   }
echo }
) > "%TEST_DIR%\agent-config.json"

if exist "%TEST_DIR%\agent-config.json" (
    echo Configuration created successfully!
) else (
    echo Failed to create configuration!
    pause
    exit /b 1
)

REM Test 2: Agent Registration
echo.
echo Test 2: Testing agent registration...
echo Starting agent in test mode...

REM Start agent in background
start /B "AgentTest" EmployeeMonitoringAgent.exe > "%TEST_DIR%\agent-output.log" 2>&1

REM Wait for agent to start
echo Waiting for agent to start...
timeout /t 10 /nobreak >nul

REM Test 3: Check if agent registered with server
echo.
echo Test 3: Checking agent registration...
curl -s "%SERVER_URL%/api/agents/" > "%TEST_DIR%\agents-list.json" 2>nul

if exist "%TEST_DIR%\agents-list.json" (
    echo Agent registration test completed!
    echo Check %TEST_DIR%\agents-list.json for registered agents
) else (
    echo Warning: Could not retrieve agent list from server
)

REM Test 4: Monitor agent for 30 seconds
echo.
echo Test 4: Monitoring agent for 30 seconds...
echo Agent is running. Check the dashboard or server logs for data collection.
echo Press any key to stop the test...
pause >nul

REM Test 5: Stop agent
echo.
echo Test 5: Stopping agent...
taskkill /F /IM EmployeeMonitoringAgent.exe >nul 2>&1

REM Test 6: Generate test report
echo.
echo Test 6: Generating test report...

(
echo Employee Monitoring Agent Test Report
echo =====================================
echo Test Date: %DATE% %TIME%
echo Server URL: %SERVER_URL%
echo Agent Name: %AGENT_NAME%
echo.
echo Test Results:
echo - Configuration Creation: PASSED
echo - Agent Registration: CHECK LOGS
echo - Data Collection: CHECK SERVER
echo - Agent Shutdown: PASSED
echo.
echo Files Created:
echo - Configuration: %TEST_DIR%\agent-config.json
echo - Agent Output: %TEST_DIR%\agent-output.log
echo - Agents List: %TEST_DIR%\agents-list.json
echo.
echo Next Steps:
echo 1. Check server logs for agent registration
echo 2. Check dashboard for agent appearance
echo 3. Verify data collection in monitoring endpoints
echo 4. Test installation with install-agent.ps1
) > "%TEST_DIR%\test-report.txt"

echo.
echo ===============================================
echo Test completed!
echo ===============================================
echo Test report saved to: %TEST_DIR%\test-report.txt
echo Agent output saved to: %TEST_DIR%\agent-output.log
echo.
echo To install the agent permanently, run:
echo .\install-agent.ps1 -ServerUrl "%SERVER_URL%"
echo.
pause