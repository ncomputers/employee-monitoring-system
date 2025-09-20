@echo off
echo ================================================================================
echo PHASE 6: SYSTEM INTEGRATION & TESTING
echo Employee Monitoring System
echo ================================================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

REM Check if we're in the right directory
if not exist "employee-monitoring-system" (
    echo ERROR: employee-monitoring-system directory not found
    echo Please run this script from the project root directory
    pause
    exit /b 1
)

echo Starting Phase 6 testing...
echo.

REM Install required packages if needed
echo Installing required packages...
pip install -r employee-monitoring-system/backend/requirements.txt
if errorlevel 1 (
    echo WARNING: Failed to install some packages, continuing with tests...
)

echo.
echo ================================================================================
echo RUNNING QUICK SMOKE TESTS
echo ================================================================================
echo.

REM Run quick tests
python employee-monitoring-system/run_phase6_tests.py --test-type quick
if errorlevel 1 (
    echo.
    echo ================================================================================
    echo QUICK TESTS FAILED
    echo ================================================================================
    echo.
    echo The quick smoke tests failed. Please check the system status and try again.
    echo.
    echo Common issues:
    echo - Backend API server not running
    echo - Database not accessible
    echo - WebSocket server not running
    echo - Port conflicts
    echo.
    echo To start the system manually:
    echo 1. Start backend: python -m uvicorn employee-monitoring-system.backend.main:app --host 0.0.0.0 --port 8000
    echo 2. Start WebSocket: python employee-monitoring-system/backend/websocket_server.py
    echo 3. Open frontend: Open employee-monitoring-system/frontend/index.html in browser
    echo.
    pause
    exit /b 1
)

echo.
echo ================================================================================
echo QUICK TESTS PASSED - RUNNING COMPREHENSIVE TESTS
echo ================================================================================
echo.

REM Run comprehensive tests
python employee-monitoring-system/phase6_comprehensive_test.py
if errorlevel 1 (
    echo.
    echo ================================================================================
    echo COMPREHENSIVE TESTS FAILED
    echo ================================================================================
    echo.
    echo Some comprehensive tests failed. Check the test output above for details.
    echo.
    echo Common issues:
    echo - Performance issues
    echo - Database integrity problems
    echo - WebSocket communication errors
    echo - Security vulnerabilities
    echo.
    echo Please review the test results and fix any issues before proceeding.
    echo.
    pause
    exit /b 1
)

echo.
echo ================================================================================
echo ALL TESTS PASSED SUCCESSFULLY!
echo ================================================================================
echo.
echo 🎉 Phase 6 testing completed successfully!
echo.
echo ✅ System Health: PASSED
echo ✅ Agent Registration: PASSED
echo ✅ Policy Management: PASSED
echo ✅ Monitoring Data Flow: PASSED
echo ✅ WebSocket Communication: PASSED
echo ✅ Performance Metrics: PASSED
echo ✅ Database Integrity: PASSED
echo ✅ Frontend Integration: PASSED
echo ✅ Error Handling: PASSED
echo ✅ Security Measures: PASSED
echo.
echo 🚀 The Employee Monitoring System is ready for production deployment!
echo.
echo Next steps:
echo 1. Review the test results above
echo 2. Check the health dashboard at: employee-monitoring-system/frontend/health-dashboard.html
echo 3. Deploy to production environment
echo 4. Monitor system performance
echo.
echo ================================================================================

pause
