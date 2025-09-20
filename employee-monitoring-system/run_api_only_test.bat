@echo off
echo Real Windows Agent API-Only Test Suite
echo ======================================
echo.
echo This will test the real Windows Agent using ONLY API calls
echo and automatic agent discovery.
echo.
echo Prerequisites:
echo - Backend server must be running on localhost:8000
echo - Real Windows Agent must be deployed and running
echo - WebSocket server must be available
echo.
echo Starting test...
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Install required packages if needed
echo Installing required packages...
pip install requests websocket-client

REM Run the test
echo.
echo Running API-only test suite...
python api_only_real_agent_test.py

echo.
echo Test completed. Check the generated report file for results.
pause
