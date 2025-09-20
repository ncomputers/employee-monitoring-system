# Real Windows Agent API-Only Test Suite
# ======================================
# This script tests the real Windows Agent using ONLY API calls
# and automatic agent discovery.

Write-Host "Real Windows Agent API-Only Test Suite" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""
Write-Host "This will test the real Windows Agent using ONLY API calls" -ForegroundColor Yellow
Write-Host "and automatic agent discovery." -ForegroundColor Yellow
Write-Host ""
Write-Host "Prerequisites:" -ForegroundColor Cyan
Write-Host "- Backend server must be running on localhost:8000" -ForegroundColor White
Write-Host "- Real Windows Agent must be deployed and running" -ForegroundColor White
Write-Host "- WebSocket server must be available" -ForegroundColor White
Write-Host ""

# Check if Python is available
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Install required packages
Write-Host "Installing required packages..." -ForegroundColor Yellow
try {
    pip install requests websocket-client
    Write-Host "Packages installed successfully" -ForegroundColor Green
} catch {
    Write-Host "Warning: Could not install packages. Continuing anyway..." -ForegroundColor Yellow
}

# Run the test
Write-Host ""
Write-Host "Running API-only test suite..." -ForegroundColor Green
Write-Host ""

try {
    python api_only_real_agent_test.py
    Write-Host ""
    Write-Host "Test completed successfully!" -ForegroundColor Green
    Write-Host "Check the generated report file for detailed results." -ForegroundColor Cyan
} catch {
    Write-Host "Test failed with error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Read-Host "Press Enter to exit"
