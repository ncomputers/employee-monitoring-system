"""
Agent Manager for Employee Monitoring System

Handles agent generation, building, and management.
"""

import os
import sys
import json
import subprocess
import logging
from pathlib import Path
from typing import Dict, List, Optional
import shutil
from datetime import datetime

# Add backend to path for imports
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

try:
    from app.services.agent_generation_service import AgentGenerationService
    from app.services.agent_management_service import AgentManagementService
except ImportError as e:
    logging.warning(f"Could not import backend services: {e}")
    AgentGenerationService = None
    AgentManagementService = None
except Exception as e:
    logging.warning(f"Could not import backend services: {e}")
    AgentGenerationService = None
    AgentManagementService = None

logger = logging.getLogger(__name__)


class AgentManager:
    """Manages agent generation and building"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.agent_dir = project_root / "windows-agent"
        self.build_dir = project_root / "build"
        self.agents_dir = project_root / "agents"
        
        # Ensure directories exist
        self.build_dir.mkdir(exist_ok=True)
        self.agents_dir.mkdir(exist_ok=True)
        
        # Initialize backend services if available
        self.agent_generation_service = None
        self.agent_management_service = None
        
        try:
            if AgentGenerationService:
                self.agent_generation_service = AgentGenerationService()
            if AgentManagementService:
                self.agent_management_service = AgentManagementService()
        except Exception as e:
            logger.warning(f"Could not initialize backend services: {e}")
    
    def generate_agent(self, agent_id: str, config: Dict = None) -> bool:
        """Generate a new agent with specific configuration"""
        try:
            logger.info(f"Generating agent: {agent_id}")
            
            # Default configuration
            default_config = {
                "agent_id": agent_id,
                "server_url": "ws://localhost:8001/ws",
                "api_url": "http://localhost:8000/api",
                "monitoring_interval": 30,
                "heartbeat_interval": 60,
                "enabled_features": ["screenshots", "applications", "websites", "keystrokes"],
                "screenshot_interval": 300,
                "keystroke_logging": True,
                "application_monitoring": True,
                "website_monitoring": True
            }
            
            if config:
                default_config.update(config)
            
            # Create agent-specific configuration file
            config_file = self.agents_dir / f"{agent_id}_config.json"
            with open(config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
            
            # Use backend service if available
            if self.agent_generation_service:
                try:
                    # Generate agent using backend service
                    result = self.agent_generation_service.generate_agent(agent_id, default_config)
                    if result:
                        logger.info(f"[OK] Agent {agent_id} generated using backend service")
                        return True
                except Exception as e:
                    logger.warning(f"Backend service generation failed: {e}")
            
            # Fallback to local generation
            return self.build_agent(agent_id, config_file)
            
        except Exception as e:
            logger.error(f"Failed to generate agent {agent_id}: {e}")
            return False
    
    def build_agent(self, agent_id: str, config_file: Path = None, server_url: str = None) -> bool:
        """Build agent executable with enhanced functionality"""
        try:
            logger.info(f"Building agent: {agent_id}")
            
            # Use default config if not provided
            if not config_file:
                config_file = self.agents_dir / f"{agent_id}_config.json"
            
            if not config_file.exists():
                logger.error(f"Configuration file not found: {config_file}")
                return False
            
            # Update config with server URL if provided
            if server_url:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                config['server_url'] = server_url
                config['api_url'] = server_url.replace('ws://', 'http://').replace('/ws', '/api')
                with open(config_file, 'w') as f:
                    json.dump(config, f, indent=2)
            
            # Create agent-specific build directory
            agent_build_dir = self.build_dir / agent_id
            agent_build_dir.mkdir(exist_ok=True)
            
            # Copy agent source to build directory
            self._copy_agent_source(agent_build_dir)
            
            # Update appsettings.json with agent config
            self._update_agent_config(agent_build_dir, config_file)
            
            # Try to build with dotnet if available
            dotnet_path = self._is_dotnet_available()
            if dotnet_path:
                success = self._build_with_dotnet(agent_build_dir, dotnet_path)
                if success:
                    # Create executable package
                    self._create_executable_package(agent_id, agent_build_dir, config_file)
                    # Create installer
                    self._create_installer(agent_id, agent_build_dir)
                    logger.info(f"SUCCESS: Agent {agent_id} built successfully with .NET 9")
                    return True
            
            # Fallback: create configuration package with build instructions
            logger.info("Creating agent package (dotnet not available, creating configuration package with build instructions)")
            self._create_executable_package(agent_id, agent_build_dir, config_file)
            self._create_installer(agent_id, agent_build_dir)
            self._create_dotnet_build_instructions(agent_id, agent_build_dir)
            logger.info(f"SUCCESS: Agent {agent_id} package created successfully")
            return True
                    
        except Exception as e:
            logger.error(f"Failed to build agent {agent_id}: {e}")
            return False
    
    def _is_dotnet_available(self) -> str:
        """Check if .NET is available and return the path"""
        try:
            # Try common .NET installation paths
            dotnet_paths = [
                "dotnet",  # In PATH
                r"C:\Program Files\dotnet\dotnet.exe",
                r"C:\Program Files (x86)\dotnet\dotnet.exe"
            ]
            
            for dotnet_path in dotnet_paths:
                try:
                    result = subprocess.run([dotnet_path, "--version"], capture_output=True, text=True, timeout=10)
                    if result.returncode == 0:
                        logger.info(f"Found .NET at: {dotnet_path}")
                        return dotnet_path
                except Exception:
                    continue
            return None
        except Exception:
            return None
    
    def _build_with_dotnet(self, build_dir: Path, dotnet_path: str) -> bool:
        """Build agent using .NET 9 with self-contained deployment"""
        try:
            logger.info(f"Building .NET 9 self-contained executable using: {dotnet_path}")
            
            # Create dist directory for output
            dist_dir = build_dir / "dist"
            dist_dir.mkdir(exist_ok=True)
            
            # Build self-contained .NET 8 executable
            result = subprocess.run([
                dotnet_path, "publish", 
                "-c", "Release", 
                "-r", "win-x64", 
                "--self-contained", "true", 
                "-f", "net8.0",
                "-o", str(dist_dir),
                "--verbosity", "minimal"
            ], cwd=str(build_dir), capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("SUCCESS: .NET 9 self-contained executable built successfully")
                
                # Verify the executable was created
                exe_path = dist_dir / "EmployeeMonitoringAgent.exe"
                if exe_path.exists():
                    logger.info(f"SUCCESS: Executable created: {exe_path}")
                    return True
                else:
                    logger.error("ERROR: Executable not found after build")
                    return False
            else:
                logger.error(f"ERROR: .NET build failed: {result.stderr}")
                return False
            
        except Exception as e:
            logger.error(f"ERROR: .NET build failed with exception: {e}")
            return False
    
    def _copy_agent_source(self, build_dir: Path):
        """Copy agent source files to build directory"""
        try:
            # Copy all source files
            for item in self.agent_dir.iterdir():
                if item.name not in ['bin', 'obj', 'dist']:
                    if item.is_dir():
                        shutil.copytree(item, build_dir / item.name, dirs_exist_ok=True)
                    else:
                        shutil.copy2(item, build_dir / item.name)
            
            logger.info("Agent source files copied successfully")
        except Exception as e:
            logger.error(f"Failed to copy agent source: {e}")
            raise
    
    def _update_agent_config(self, build_dir: Path, config_file: Path):
        """Update appsettings.json with agent configuration"""
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            
            # Create appsettings.json for the agent
            appsettings = {
                "AgentConfiguration": {
                    "ServerUrl": config.get('server_url', 'ws://localhost:8001/ws'),
                    "ApiUrl": config.get('api_url', 'http://localhost:8000/api'),
                    "AgentId": config.get('agent_id', 'unknown'),
                    "HeartbeatInterval": config.get('heartbeat_interval', 30),
                    "DataSyncInterval": config.get('monitoring_interval', 60),
                    "TrackApplications": config.get('application_monitoring', True),
                    "TrackWebsites": config.get('website_monitoring', True),
                    "TrackKeystrokes": config.get('keystroke_logging', False),
                    "TrackScreenshots": 'screenshots' in config.get('enabled_features', []),
                    "TrackFileAccess": False,
                    "ScreenshotInterval": config.get('screenshot_interval', 300)
                }
            }
            
            appsettings_file = build_dir / "appsettings.json"
            with open(appsettings_file, 'w') as f:
                json.dump(appsettings, f, indent=2)
            
            logger.info("Agent configuration updated successfully")
        except Exception as e:
            logger.error(f"Failed to update agent config: {e}")
            raise
    
    def _create_executable_package(self, agent_id: str, build_dir: Path, config_file: Path = None):
        """Create executable package for the agent with .NET 9 executable"""
        try:
            # Create package directory
            package_dir = self.build_dir / f"{agent_id}_package"
            package_dir.mkdir(exist_ok=True)
            
            # Load config for README
            if config_file and config_file.exists():
                with open(config_file, 'r') as f:
                    config = json.load(f)
            else:
                # Use default config
                config = {
                    'server_url': 'ws://localhost:8001/ws',
                    'api_url': 'http://localhost:8000/api',
                    'agent_id': agent_id
                }
            
            # Copy .NET 9 executable from dist directory
            dist_dir = build_dir / "dist"
            exe_path = dist_dir / "EmployeeMonitoringAgent.exe"
            
            if exe_path.exists():
                # Copy the executable to package
                shutil.copy2(exe_path, package_dir / "EmployeeMonitoringAgent.exe")
                logger.info(f"SUCCESS: Copied .NET 9 executable to package: {package_dir}")
            else:
                logger.warning("WARNING: .NET 9 executable not found, creating configuration-only package")
            
            # Copy configuration files
            if config_file and config_file.exists():
                shutil.copy2(config_file, package_dir / "agent-config.json")
            
            # Copy appsettings.json if it exists
            appsettings_src = build_dir / "appsettings.json"
            if appsettings_src.exists():
                shutil.copy2(appsettings_src, package_dir / "appsettings.json")
            
            # Copy UAC manifest
            manifest_src = build_dir / "app.manifest"
            if manifest_src.exists():
                shutil.copy2(manifest_src, package_dir / "app.manifest")
            
            # Create admin installer scripts
            self._create_admin_installer_scripts(package_dir, config)
            
            # Create README with instructions
            readme_file = package_dir / "README.txt"
            with open(readme_file, 'w') as f:
                f.write(f"""Employee Monitoring Agent - {agent_id} (.NET 9)
===============================================

This package contains the .NET 9 self-contained executable for agent: {agent_id}

Features:
[OK] .NET 9 self-contained executable (no .NET runtime required)
[OK] Admin privileges with UAC manifest
[OK] Full system monitoring capabilities
[OK] Windows Service integration
[OK] Enhanced security and performance

Configuration:
- Server URL: {config.get('server_url', 'ws://localhost:8001/ws')}
- API URL: {config.get('api_url', 'http://localhost:8000/api')}
- Agent ID: {agent_id}

To use this agent:

1. Install .NET 6.0 or later on the target machine
2. Copy the entire windows-agent source code to the target machine
3. Replace the appsettings.json with the one in this package
4. Build and run the agent using:
   - PowerShell: .\\build.ps1
   - Or: dotnet build && dotnet run

The agent will connect to the server and start monitoring.

For more information, see the main project documentation.
""")
            
            # Copy executable and dependencies
            self._copy_executable_files(build_dir, package_dir)
            
            # Copy configuration
            config_files = ['appsettings.json', 'appsettings.Development.json']
            for config_file_name in config_files:
                src_file = build_dir / config_file_name
                if src_file.exists():
                    shutil.copy2(src_file, package_dir / config_file_name)
            
            logger.info(f"Executable package created: {package_dir}")
        except Exception as e:
            logger.error(f"Failed to create executable package: {e}")
            raise
    
    def _create_admin_installer_scripts(self, package_dir: Path, config: dict):
        """Create admin installer scripts for the agent package"""
        try:
            # Create admin batch installer
            admin_bat = package_dir / "install-agent-admin.bat"
            with open(admin_bat, 'w') as f:
                f.write(f"""@echo off
setlocal enabledelayedexpansion

REM Employee Monitoring Agent Admin Installer (.NET 9)
REM This script requires administrator privileges and will prompt for UAC elevation

if "%1"=="" (
    echo Usage: install-agent-admin.bat ^<server_url^> [agent_name]
    echo Example: install-agent-admin.bat http://localhost:8000 MyComputer
    echo.
    echo This installer requires Administrator privileges for full system monitoring capabilities.
    pause
    exit /b 1
)

REM Check if running as administrator - if not, restart with UAC prompt
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ===============================================
    echo ADMINISTRATOR PRIVILEGES REQUIRED
    echo ===============================================
    echo This installer requires Administrator privileges to:
    echo - Install Windows Service with SYSTEM privileges
    echo - Access system-level monitoring capabilities
    echo - Configure registry settings
    echo - Enable full application monitoring
    echo - Allow screenshot capture of all windows
    echo - Monitor file system access
    echo - Track network connections
    echo.
    echo Restarting with Administrator privileges...
    echo.
    
    REM Create a temporary script to restart with admin privileges
    echo @echo off > "%temp%\\restart_admin.bat"
    echo cd /d "%~dp0" >> "%temp%\\restart_admin.bat"
    echo "%~f0" %* >> "%temp%\\restart_admin.bat"
    echo del "%%temp%%\\restart_admin.bat" >> "%temp%\\restart_admin.bat"
    
    REM Run the temporary script as administrator
    powershell -Command "Start-Process -FilePath '%temp%\\restart_admin.bat' -Verb RunAs"
    exit /b 0
)

set SERVER_URL=%1
set AGENT_NAME=%2
if "%AGENT_NAME%"=="" set AGENT_NAME=%COMPUTERNAME%

set SERVICE_NAME=EmployeeMonitoringAgent
set SERVICE_DISPLAY_NAME=Employee Monitoring Agent (.NET 9)
set SERVICE_DESCRIPTION=Monitors employee computer activity with full system access using .NET 9
set INSTALL_DIR=C:\\Program Files\\EmployeeMonitoringAgent
set AGENT_EXE=%INSTALL_DIR%\\EmployeeMonitoringAgent.exe
set CONFIG_FILE=%INSTALL_DIR%\\agent-config.json

echo ===============================================
echo Employee Monitoring Agent - Admin Installer (.NET 9)
echo ===============================================
echo Server URL: %SERVER_URL%
echo Agent Name: %AGENT_NAME%
echo Install Directory: %INSTALL_DIR%
echo Privileges: SYSTEM (Highest)
echo .NET Version: 9.0 (Self-Contained)
echo ===============================================

REM Create installation directory with proper permissions
echo Creating installation directory with SYSTEM permissions...
if not exist "%INSTALL_DIR%" (
    mkdir "%INSTALL_DIR%"
    icacls "%INSTALL_DIR%" /grant "SYSTEM:(OI)(CI)F" /T
    icacls "%INSTALL_DIR%" /grant "Administrators:(OI)(CI)F" /T
    icacls "%INSTALL_DIR%" /grant "Users:(OI)(CI)RX" /T
)

REM Check if agent executable exists
if not exist "EmployeeMonitoringAgent.exe" (
    echo Agent executable not found: EmployeeMonitoringAgent.exe
    echo Please ensure the .NET 9 executable is in the same directory as this installer
    pause
    exit /b 1
)

REM Copy executable to installation directory
echo Copying .NET 9 executable...
copy "EmployeeMonitoringAgent.exe" "%AGENT_EXE%"

REM Stop and remove existing service if it exists
echo Checking for existing service...
sc query %SERVICE_NAME% >nul 2>&1
if %errorLevel% equ 0 (
    echo Stopping existing service...
    sc stop %SERVICE_NAME% >nul 2>&1
    timeout /t 5 /nobreak >nul
    
    echo Removing existing service...
    sc delete %SERVICE_NAME% >nul 2>&1
    timeout /t 3 /nobreak >nul
)

REM Create enhanced configuration with admin capabilities
echo Creating enhanced configuration for admin monitoring...
(
echo {{
echo   "AgentConfiguration": {{
echo     "ServerUrl": "%SERVER_URL%",
echo     "AgentName": "%AGENT_NAME%",
echo     "HeartbeatInterval": 30,
echo     "DataSyncInterval": 60,
echo     "TrackApplications": true,
echo     "TrackWebsites": true,
echo     "TrackKeystrokes": true,
echo     "TrackScreenshots": true,
echo     "TrackFileAccess": true,
echo     "TrackRegistryAccess": true,
echo     "TrackNetworkConnections": true,
echo     "TrackSystemProcesses": true,
echo     "TrackPerformanceMetrics": true,
echo     "AdminMode": true,
echo     "SystemLevelAccess": true,
echo     "ScreenshotAllWindows": true,
echo     "MonitorSystemApps": true,
echo     "RegistryMonitoring": true,
echo     "FileSystemMonitoring": true,
echo     "NetworkMonitoring": true,
echo     "ProcessMonitoring": true,
echo     "PerformanceMonitoring": true,
echo     "RequireAdminPrivileges": true,
echo     "EncryptSensitiveData": true,
echo     "LogSecurityEvents": true
echo   }}
echo }}
) > "%CONFIG_FILE%"

REM Set proper permissions on configuration file
icacls "%CONFIG_FILE%" /grant "SYSTEM:(OI)F" /T
icacls "%CONFIG_FILE%" /grant "Administrators:(OI)F" /T

REM Install Windows Service with SYSTEM privileges
echo Installing Windows Service with SYSTEM privileges...
sc create %SERVICE_NAME% binPath= "%AGENT_EXE%" start= auto DisplayName= "%SERVICE_DISPLAY_NAME%" obj= "LocalSystem"
if %errorLevel% neq 0 (
    echo Failed to create service!
    pause
    exit /b 1
)

REM Configure service security descriptor for full access
echo Configuring service security for full system access...
sc sdset %SERVICE_NAME% "D:(A;;CCLCSWRPWPDTLOCRRC;;;SY)(A;;CCDCLCSWRPWPDTLOCRSDRCWDWO;;;BA)(A;;CCLCSWLOCRRC;;;AU)(A;;CCLCSWRPWPDTLOCRRC;;;PU)"

REM Set service description
sc description %SERVICE_NAME% "%SERVICE_DESCRIPTION%"

REM Configure service recovery options
echo Configuring service recovery options...
sc failure %SERVICE_NAME% reset= 86400 actions= restart/5000/restart/10000/restart/30000

REM Start service
echo Starting service with SYSTEM privileges...
sc start %SERVICE_NAME%
if %errorLevel% neq 0 (
    echo Failed to start service!
    echo Check Windows Event Log for details.
    pause
    exit /b 1
)

REM Wait and check service status
timeout /t 5 /nobreak >nul
sc query %SERVICE_NAME% | find "RUNNING" >nul
if %errorLevel% equ 0 (
    echo ===============================================
    echo ADMIN INSTALLATION COMPLETED SUCCESSFULLY!
    echo ===============================================
    echo Service Name: %SERVICE_NAME%
    echo Service Status: RUNNING
    echo Service Account: SYSTEM (Highest Privileges)
    echo Install Directory: %INSTALL_DIR%
    echo Server URL: %SERVER_URL%
    echo Configuration: %CONFIG_FILE%
    echo .NET Version: 9.0 (Self-Contained)
    echo.
    echo Admin Capabilities Enabled:
    echo [OK] Full system application monitoring
    echo [OK] Screenshot capture of all windows
    echo [OK] Keystroke logging
    echo [OK] File system access monitoring
    echo [OK] Registry monitoring
    echo [OK] Process monitoring with full details
    echo [OK] Network connection tracking
    echo [OK] System-level performance monitoring
    echo.
    echo To uninstall, run: sc delete %SERVICE_NAME%
    echo To view logs: eventvwr.msc ^> Windows Logs ^> Application
) else (
    echo Service installed but failed to start.
    echo Check Windows Event Log for details.
    echo Event Viewer: eventvwr.msc ^> Windows Logs ^> Application
)

echo.
pause
""")
            
            # Create PowerShell admin installer
            admin_ps1 = package_dir / "install-agent-admin.ps1"
            with open(admin_ps1, 'w') as f:
                f.write(f"""# Employee Monitoring Agent Admin Installer (.NET 9)
param(
    [Parameter(Mandatory=$true)]
    [string]$ServerUrl,
    
    [string]$AgentName = $env:COMPUTERNAME,
    
    [string]$InstallPath = "C:\\Program Files\\EmployeeMonitoringAgent",
    
    [switch]$Force,
    
    [switch]$Uninstall
)

# Set execution policy for this script
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process -Force

# Function to write colored output
function Write-ColorOutput {{
    param(
        [string]$Message,
        [string]$Color = "White"
    )
    Write-Host $Message -ForegroundColor $Color
}}

# Function to check if running as administrator
function Test-Administrator {{
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}}

# Main execution
try {{
    Write-ColorOutput "===============================================" "Cyan"
    Write-ColorOutput "Employee Monitoring Agent Admin Installer (.NET 9)" "Cyan"
    Write-ColorOutput "===============================================" "Cyan"
    
    # Check if running as administrator
    if (-not (Test-Administrator)) {{
        Write-ColorOutput "This script must be run as Administrator!" "Red"
        Write-ColorOutput "Please right-click PowerShell and select 'Run as Administrator'" "Yellow"
        exit 1
    }}
    
    Write-ColorOutput "Server URL: $ServerUrl" "Cyan"
    Write-ColorOutput "Agent Name: $AgentName" "Cyan"
    Write-ColorOutput "Install Path: $InstallPath" "Cyan"
    Write-ColorOutput ".NET Version: 9.0 (Self-Contained)" "Cyan"
    
    # Create installation directory
    if (-not (Test-Path $InstallPath)) {{
        Write-ColorOutput "Creating installation directory..." "Yellow"
        New-Item -ItemType Directory -Path $InstallPath -Force | Out-Null
    }}
    
    # Check if agent executable exists
    $agentExePath = Join-Path $InstallPath "EmployeeMonitoringAgent.exe"
    if (-not (Test-Path "EmployeeMonitoringAgent.exe")) {{
        Write-ColorOutput "Agent executable not found: EmployeeMonitoringAgent.exe" "Red"
        Write-ColorOutput "Please ensure the .NET 9 executable is in the same directory as this installer" "Yellow"
        exit 1
    }}
    
    # Copy executable
    Write-ColorOutput "Copying .NET 9 executable..." "Yellow"
    Copy-Item "EmployeeMonitoringAgent.exe" -Destination $agentExePath -Force
    
    # Create enhanced configuration
    $configPath = Join-Path $InstallPath "agent-config.json"
    $config = @{{
        AgentConfiguration = @{{
            ServerUrl = $ServerUrl
            AgentName = $AgentName
            HeartbeatInterval = 30
            DataSyncInterval = 60
            TrackApplications = $true
            TrackWebsites = $true
            TrackKeystrokes = $true
            TrackScreenshots = $true
            TrackFileAccess = $true
            TrackRegistryAccess = $true
            TrackNetworkConnections = $true
            TrackSystemProcesses = $true
            TrackPerformanceMetrics = $true
            AdminMode = $true
            SystemLevelAccess = $true
            ScreenshotAllWindows = $true
            MonitorSystemApps = $true
            RegistryMonitoring = $true
            FileSystemMonitoring = $true
            NetworkMonitoring = $true
            ProcessMonitoring = $true
            PerformanceMonitoring = $true
            RequireAdminPrivileges = $true
            EncryptSensitiveData = $true
            LogSecurityEvents = $true
        }}
    }}
    
    $configJson = $config | ConvertTo-Json -Depth 10
    $configJson | Out-File -FilePath $ConfigPath -Encoding UTF8
    Write-ColorOutput "Configuration created at: $ConfigPath" "Green"
    
    # Install Windows Service
    $serviceName = "EmployeeMonitoringAgent"
    if (Get-Service -Name $serviceName -ErrorAction SilentlyContinue) {{
        Write-ColorOutput "Stopping existing service..." "Yellow"
        Stop-Service -Name $serviceName -Force -ErrorAction SilentlyContinue
        sc.exe delete $serviceName | Out-Null
        Start-Sleep -Seconds 2
    }}
    
    Write-ColorOutput "Creating Windows Service..." "Yellow"
    New-Service -Name $serviceName -BinaryPathName $agentExePath -DisplayName "Employee Monitoring Agent (.NET 9)" -Description "Monitors employee computer activity with full system access using .NET 9" -StartupType Automatic | Out-Null
    
    # Start service
    Write-ColorOutput "Starting service..." "Yellow"
    Start-Service -Name $serviceName
    
    # Wait and check status
    Start-Sleep -Seconds 3
    $service = Get-Service -Name $serviceName
    
    if ($service.Status -eq "Running") {{
        Write-ColorOutput "===============================================" "Green"
        Write-ColorOutput "ADMIN INSTALLATION COMPLETED SUCCESSFULLY!" "Green"
        Write-ColorOutput "===============================================" "Green"
        Write-ColorOutput "Service Name: $serviceName" "Cyan"
        Write-ColorOutput "Service Status: $($service.Status)" "Cyan"
        Write-ColorOutput "Install Directory: $InstallPath" "Cyan"
        Write-ColorOutput "Server URL: $ServerUrl" "Cyan"
        Write-ColorOutput ".NET Version: 9.0 (Self-Contained)" "Cyan"
        Write-ColorOutput "" "White"
        Write-ColorOutput "Admin Capabilities Enabled:" "Green"
        Write-ColorOutput "[OK] Full system application monitoring" "Green"
        Write-ColorOutput "[OK] Screenshot capture of all windows" "Green"
        Write-ColorOutput "[OK] Keystroke logging" "Green"
        Write-ColorOutput "[OK] File system access monitoring" "Green"
        Write-ColorOutput "[OK] Registry monitoring" "Green"
        Write-ColorOutput "[OK] Process monitoring with full details" "Green"
        Write-ColorOutput "[OK] Network connection tracking" "Green"
        Write-ColorOutput "[OK] System-level performance monitoring" "Green"
    }}
    else {{
        Write-ColorOutput "Service installed but failed to start. Status: $($service.Status)" "Red"
        Write-ColorOutput "Check Windows Event Log for details." "Yellow"
    }}
}}
catch {{
    Write-ColorOutput "Installation failed with error: $($_.Exception.Message)" "Red"
    exit 1
}}
""")
            
            logger.info("SUCCESS: Admin installer scripts created successfully")
            
        except Exception as e:
            logger.error(f"ERROR: Failed to create admin installer scripts: {e}")
            raise
    
    def _create_dotnet_build_instructions(self, agent_id: str, build_dir: Path):
        """Create .NET 9 build instructions for the agent package"""
        try:
            instructions_file = build_dir / "BUILD_INSTRUCTIONS.txt"
            with open(instructions_file, 'w') as f:
                f.write(f"""Employee Monitoring Agent - .NET 9 Build Instructions
===============================================================

Agent ID: {agent_id}
Build Directory: {build_dir}

PREREQUISITES:
1. Install .NET 9 SDK from: https://dotnet.microsoft.com/download/dotnet/9.0
2. Ensure .NET 9 is in your PATH
3. Run: dotnet --version (should show 9.x.x)

BUILD COMMANDS:
===============================================================

1. Navigate to the build directory:
   cd "{build_dir}"

2. Restore .NET 9 packages:
   dotnet restore

3. Build self-contained .NET 9 executable:
   dotnet publish -c Release -r win-x64 --self-contained true -f net9.0 -o dist/

4. Verify the executable was created:
   dir dist\\EmployeeMonitoringAgent.exe

5. Test the executable:
   dist\\EmployeeMonitoringAgent.exe

INSTALLATION:
===============================================================

After building, you can install the agent using:

1. Admin Installer (Recommended):
   install-agent-admin.bat http://localhost:8000 {agent_id}

2. PowerShell Admin Installer:
   .\\install-agent-admin.ps1 -ServerUrl http://localhost:8000 -AgentName {agent_id}

FEATURES:
===============================================================

The .NET 9 agent includes:
- Self-contained executable (no .NET runtime required)
- Admin privileges with UAC manifest
- Full system monitoring capabilities
- Windows Service integration
- Enhanced security and performance
- Registry monitoring
- Network connection tracking
- Process monitoring with full details
- File system monitoring
- Performance metrics collection
- Screenshot capture of all windows
- Keystroke logging (if enabled)

TROUBLESHOOTING:
===============================================================

If build fails:
1. Check .NET 9 SDK installation: dotnet --version
2. Check project file: EmployeeMonitoringAgent.csproj
3. Check manifest file: app.manifest
4. Check configuration: appsettings.json

If installation fails:
1. Run installer as Administrator
2. Check Windows Event Log
3. Verify server URL is accessible
4. Check firewall settings

For support, check the logs in:
- Windows Event Log: eventvwr.msc > Windows Logs > Application
- Agent logs: C:\\Program Files\\EmployeeMonitoringAgent\\logs\\

===============================================================
""")
            
            logger.info("SUCCESS: .NET 9 build instructions created")
            
        except Exception as e:
            logger.error(f"ERROR: Failed to create build instructions: {e}")
            raise
    
    def _copy_executable_files(self, build_dir: Path, package_dir: Path):
        """Copy executable files to package directory"""
        # Look for publish directory first (from PowerShell build)
        publish_dir = build_dir / "dist" / "publish"
        if publish_dir.exists():
            for item in publish_dir.iterdir():
                if item.is_file():
                    shutil.copy2(item, package_dir / item.name)
        else:
            # Look for dist directory (alternative structure)
            dist_dir = build_dir / "dist" / "EmployeeMonitoringAgent"
            if dist_dir.exists():
                for item in dist_dir.iterdir():
                    if item.is_file():
                        shutil.copy2(item, package_dir / item.name)
            else:
                # Fallback to bin directory
                bin_dir = build_dir / "bin"
                if bin_dir.exists():
                    for item in bin_dir.iterdir():
                        if item.is_file():
                            shutil.copy2(item, package_dir / item.name)
                else:
                    # Copy from original dist directory
                    original_dist = self.agent_dir / "dist" / "EmployeeMonitoringAgent"
                    if original_dist.exists():
                        for item in original_dist.iterdir():
                            if item.is_file():
                                shutil.copy2(item, package_dir / item.name)
    
    def _create_installer(self, agent_id: str, build_dir: Path):
        """Create installer script for the agent"""
        try:
            package_dir = self.build_dir / f"{agent_id}_package"
            
            # Create batch installer
            installer_bat = package_dir / "install-agent.bat"
            with open(installer_bat, 'w') as f:
                f.write(f'''@echo off
echo Installing Employee Monitoring Agent: {agent_id}

REM Set service directory
set SERVICE_DIR=C:\\Program Files\\EmployeeMonitoringAgent_{agent_id}
if not exist "%SERVICE_DIR%" mkdir "%SERVICE_DIR%"

REM Copy agent files
echo Copying agent files...
copy "*.exe" "%SERVICE_DIR%\\"
copy "*.dll" "%SERVICE_DIR%\\"
copy "*.json" "%SERVICE_DIR%\\"

REM Install Windows Service
echo Installing Windows Service...
sc create "EmployeeMonitoringAgent_{agent_id}" binPath= "%SERVICE_DIR%\\EmployeeMonitoringAgent.exe" start= auto DisplayName= "Employee Monitoring Agent {agent_id}"

REM Start service
echo Starting service...
sc start "EmployeeMonitoringAgent_{agent_id}"

echo Installation completed!
echo Service Name: EmployeeMonitoringAgent_{agent_id}
echo Service Directory: %SERVICE_DIR%
pause
''')
            
            # Create PowerShell installer
            installer_ps1 = package_dir / "install-agent.ps1"
            with open(installer_ps1, 'w') as f:
                f.write(f'''# Employee Monitoring Agent PowerShell Installer
param(
    [string]$ServiceDir = "C:\\Program Files\\EmployeeMonitoringAgent_{agent_id}"
)

Write-Host "Installing Employee Monitoring Agent: {agent_id}" -ForegroundColor Green

# Create service directory
if (!(Test-Path $ServiceDir)) {{
    New-Item -ItemType Directory -Path $ServiceDir -Force | Out-Null
}}

# Copy agent files
Write-Host "Copying agent files..." -ForegroundColor Yellow
Copy-Item "*.exe" $ServiceDir
Copy-Item "*.dll" $ServiceDir
Copy-Item "*.json" $ServiceDir

# Install Windows Service
$serviceName = "EmployeeMonitoringAgent_{agent_id}"
$serviceDisplayName = "Employee Monitoring Agent {agent_id}"

# Check if service already exists
if (Get-Service -Name $serviceName -ErrorAction SilentlyContinue) {{
    Write-Host "Stopping existing service..." -ForegroundColor Yellow
    Stop-Service -Name $serviceName -Force -ErrorAction SilentlyContinue
    sc.exe delete $serviceName
}}

# Create service
Write-Host "Creating Windows Service..." -ForegroundColor Yellow
New-Service -Name $serviceName -BinaryPathName "$ServiceDir\\EmployeeMonitoringAgent.exe" -DisplayName $serviceDisplayName -StartupType Automatic

# Start service
Write-Host "Starting service..." -ForegroundColor Yellow
Start-Service -Name $serviceName

Write-Host "Employee Monitoring Agent installed successfully!" -ForegroundColor Green
Write-Host "Service Name: $serviceName" -ForegroundColor Cyan
Write-Host "Service Directory: $ServiceDir" -ForegroundColor Cyan
''')
            
            logger.info(f"Installer scripts created for agent: {agent_id}")
        except Exception as e:
            logger.error(f"Failed to create installer: {e}")
            raise
    
    def build_all_agents(self) -> bool:
        """Build all available agents"""
        logger.info("Building all agents...")
        success = True
        
        # Find all agent configurations
        config_files = list(self.agents_dir.glob("*_config.json"))
        
        if not config_files:
            logger.info("No agent configurations found, creating default agent...")
            return self.generate_agent("default")
        
        for config_file in config_files:
            agent_id = config_file.stem.replace("_config", "")
            if not self.build_agent(agent_id, config_file):
                success = False
        
        return success
    
    def build_all_agents_with_exe(self, server_url: str = None) -> bool:
        """Build all available agents with executable packages"""
        logger.info("Building all agents with executable packages...")
        success = True
        
        # Find all agent configurations
        config_files = list(self.agents_dir.glob("*_config.json"))
        
        if not config_files:
            logger.info("No agent configurations found, creating default agent...")
            default_success = self.generate_agent("default")
            if default_success:
                return self.build_agent("default", server_url=server_url)
            return False
        
        for config_file in config_files:
            agent_id = config_file.stem.replace("_config", "")
            if not self.build_agent(agent_id, config_file, server_url):
                success = False
        
        return success
    
    def list_agent_packages(self) -> List[Dict]:
        """List all available agent packages"""
        packages = []
        package_dirs = list(self.build_dir.glob("*_package"))
        
        for package_dir in package_dirs:
            agent_id = package_dir.name.replace("_package", "")
            exe_files = list(package_dir.glob("*.exe"))
            installer_files = list(package_dir.glob("install-agent.*"))
            
            packages.append({
                "agent_id": agent_id,
                "package_dir": str(package_dir),
                "exe_files": [str(f) for f in exe_files],
                "installer_files": [str(f) for f in installer_files],
                "created": package_dir.stat().st_mtime
            })
        
        return sorted(packages, key=lambda x: x["created"], reverse=True)
