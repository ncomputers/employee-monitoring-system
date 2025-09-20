# Phase 6: System Integration & Testing
# Employee Monitoring System

Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "PHASE 6: SYSTEM INTEGRATION & TESTING" -ForegroundColor Cyan
Write-Host "Employee Monitoring System" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is available
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Python version: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.8+ and try again" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Check if we're in the right directory
if (-not (Test-Path "employee-monitoring-system")) {
    Write-Host "ERROR: employee-monitoring-system directory not found" -ForegroundColor Red
    Write-Host "Please run this script from the project root directory" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "Starting Phase 6 testing..." -ForegroundColor Yellow
Write-Host ""

# Install required packages if needed
Write-Host "Installing required packages..." -ForegroundColor Yellow
try {
    pip install -r employee-monitoring-system/backend/requirements.txt
    Write-Host "Packages installed successfully" -ForegroundColor Green
} catch {
    Write-Host "WARNING: Failed to install some packages, continuing with tests..." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "RUNNING QUICK SMOKE TESTS" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

# Run quick tests
try {
    $quickTestResult = python employee-monitoring-system/run_phase6_tests.py --test-type quick
    if ($LASTEXITCODE -ne 0) {
        throw "Quick tests failed"
    }
    Write-Host "Quick tests passed successfully!" -ForegroundColor Green
} catch {
    Write-Host ""
    Write-Host "================================================================================" -ForegroundColor Red
    Write-Host "QUICK TESTS FAILED" -ForegroundColor Red
    Write-Host "================================================================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "The quick smoke tests failed. Please check the system status and try again." -ForegroundColor Red
    Write-Host ""
    Write-Host "Common issues:" -ForegroundColor Yellow
    Write-Host "- Backend API server not running" -ForegroundColor Yellow
    Write-Host "- Database not accessible" -ForegroundColor Yellow
    Write-Host "- WebSocket server not running" -ForegroundColor Yellow
    Write-Host "- Port conflicts" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "To start the system manually:" -ForegroundColor Cyan
    Write-Host "1. Start backend: python -m uvicorn employee-monitoring-system.backend.main:app --host 0.0.0.0 --port 8000" -ForegroundColor Cyan
    Write-Host "2. Start WebSocket: python employee-monitoring-system/backend/websocket_server.py" -ForegroundColor Cyan
    Write-Host "3. Open frontend: Open employee-monitoring-system/frontend/index.html in browser" -ForegroundColor Cyan
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host "QUICK TESTS PASSED - RUNNING COMPREHENSIVE TESTS" -ForegroundColor Cyan
Write-Host "================================================================================" -ForegroundColor Cyan
Write-Host ""

# Run comprehensive tests
try {
    $comprehensiveTestResult = python employee-monitoring-system/phase6_comprehensive_test.py
    if ($LASTEXITCODE -ne 0) {
        throw "Comprehensive tests failed"
    }
    Write-Host "Comprehensive tests passed successfully!" -ForegroundColor Green
} catch {
    Write-Host ""
    Write-Host "================================================================================" -ForegroundColor Red
    Write-Host "COMPREHENSIVE TESTS FAILED" -ForegroundColor Red
    Write-Host "================================================================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "Some comprehensive tests failed. Check the test output above for details." -ForegroundColor Red
    Write-Host ""
    Write-Host "Common issues:" -ForegroundColor Yellow
    Write-Host "- Performance issues" -ForegroundColor Yellow
    Write-Host "- Database integrity problems" -ForegroundColor Yellow
    Write-Host "- WebSocket communication errors" -ForegroundColor Yellow
    Write-Host "- Security vulnerabilities" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Please review the test results and fix any issues before proceeding." -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "================================================================================" -ForegroundColor Green
Write-Host "ALL TESTS PASSED SUCCESSFULLY!" -ForegroundColor Green
Write-Host "================================================================================" -ForegroundColor Green
Write-Host ""
Write-Host "🎉 Phase 6 testing completed successfully!" -ForegroundColor Green
Write-Host ""
Write-Host "✅ System Health: PASSED" -ForegroundColor Green
Write-Host "✅ Agent Registration: PASSED" -ForegroundColor Green
Write-Host "✅ Policy Management: PASSED" -ForegroundColor Green
Write-Host "✅ Monitoring Data Flow: PASSED" -ForegroundColor Green
Write-Host "✅ WebSocket Communication: PASSED" -ForegroundColor Green
Write-Host "✅ Performance Metrics: PASSED" -ForegroundColor Green
Write-Host "✅ Database Integrity: PASSED" -ForegroundColor Green
Write-Host "✅ Frontend Integration: PASSED" -ForegroundColor Green
Write-Host "✅ Error Handling: PASSED" -ForegroundColor Green
Write-Host "✅ Security Measures: PASSED" -ForegroundColor Green
Write-Host ""
Write-Host "🚀 The Employee Monitoring System is ready for production deployment!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Review the test results above" -ForegroundColor Cyan
Write-Host "2. Check the health dashboard at: employee-monitoring-system/frontend/health-dashboard.html" -ForegroundColor Cyan
Write-Host "3. Deploy to production environment" -ForegroundColor Cyan
Write-Host "4. Monitor system performance" -ForegroundColor Cyan
Write-Host ""
Write-Host "================================================================================" -ForegroundColor Green

Read-Host "Press Enter to exit"
