@echo off
echo Building Employee Monitoring Agent with .NET 6...

REM Check if .NET 6 SDK is installed
dotnet --list-sdks | findstr "6.0" >nul
if %errorLevel% neq 0 (
    echo .NET 6 SDK not found. Please install .NET 6 SDK first.
    pause
    exit /b 1
)

echo .NET 6 SDK found. Building project...

REM Clean and build
dotnet clean
dotnet build -c Release

if %errorLevel% neq 0 (
    echo Build failed!
    pause
    exit /b 1
)

echo Build successful! Publishing executable...

REM Publish as self-contained executable
dotnet publish -c Release -r win-x64 --self-contained true

if %errorLevel% neq 0 (
    echo Publish failed!
    pause
    exit /b 1
)

echo.
echo ========================================
echo Build completed successfully!
echo ========================================
echo.
echo Executable location:
echo   bin\Release\net6.0-windows\win-x64\publish\EmployeeMonitoringAgent.exe
echo.
echo To install the agent, run:
echo   install-agent.bat (as Administrator)
echo.
echo To install with PowerShell, run:
echo   install-agent.ps1 (as Administrator)
echo.

pause
