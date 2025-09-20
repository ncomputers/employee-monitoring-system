@echo off
echo Starting Employee Monitoring System Servers...
echo ================================================

echo.
echo Starting Backend Server (Port 8000)...
start "Backend Server" cmd /k "cd /d %~dp0backend && python simple_server.py"

echo.
echo Waiting 3 seconds for backend to start...
timeout /t 3 /nobreak >nul

echo.
echo Testing backend server...
curl http://localhost:8000/health
if %ERRORLEVEL% equ 0 (
    echo ✅ Backend server is running!
) else (
    echo ❌ Backend server failed to start
)

echo.
echo ================================================
echo Servers started! You can now access:
echo.
echo Frontend: http://localhost:8000/login.html
echo Backend API: http://localhost:8000/api/test
echo Health Check: http://localhost:8000/health
echo.
echo Default Login Credentials:
echo Username: admin
echo Password: admin123
echo.
echo Press any key to exit...
pause
