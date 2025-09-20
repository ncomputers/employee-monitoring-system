@echo off
echo Building Employee Monitoring Agent...

REM Set variables
set CONFIGURATION=Release
set OUTPUT_PATH=.\dist
set SERVER_URL=http://localhost:8000

REM Clean previous builds
if exist %OUTPUT_PATH% rmdir /s /q %OUTPUT_PATH%
mkdir %OUTPUT_PATH%

REM Build the agent using PowerShell script
echo Building agent application...
powershell -ExecutionPolicy Bypass -File "build-agent.ps1" -Configuration %CONFIGURATION% -OutputPath %OUTPUT_PATH% -ServerUrl %SERVER_URL%

if %ERRORLEVEL% neq 0 (
    echo Build failed!
    pause
    exit /b 1
)

REM Create NSIS installer (if NSIS is installed)
where makensis >nul 2>nul
if %ERRORLEVEL% equ 0 (
    echo Creating NSIS installer...
    makensis installer.nsi
    if %ERRORLEVEL% equ 0 (
        echo NSIS installer created successfully!
    ) else (
        echo NSIS installer creation failed, but agent build was successful.
    )
) else (
    echo NSIS not found. Skipping installer creation.
    echo You can manually run: makensis installer.nsi
)

echo.
echo Build completed!
echo.
echo Files created in %OUTPUT_PATH%:
dir /b %OUTPUT_PATH%
echo.
echo To install the agent, run: %OUTPUT_PATH%\install.bat
echo.
pause
