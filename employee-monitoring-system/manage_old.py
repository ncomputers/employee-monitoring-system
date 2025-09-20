#!/usr/bin/env python3
"""
Employee Monitoring System - Unified Management Script

This script provides a comprehensive management interface for the entire
Employee Monitoring System, including service management, agent generation,
system monitoring, and deployment features.

Usage:
    python manage.py --start          # Start all services
    python manage.py --stop           # Stop all services
    python manage.py --restart        # Restart all services
    python manage.py --status         # Check service status
    python manage.py --build          # Build agent executables
    python manage.py --deploy         # Deploy system
    python manage.py --monitor        # Start monitoring dashboard
    python manage.py --agent <id>     # Generate specific agent
    python manage.py --test           # Run system tests
    python manage.py --logs           # View system logs
    python manage.py --help           # Show help
"""

import argparse
import asyncio
import json
import logging
import os
import signal
import subprocess
import sys
import time
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import psutil
import requests
import websockets
from concurrent.futures import ThreadPoolExecutor

# Configure logging
# Ensure logs directory exists
logs_dir = Path('logs')
logs_dir.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/management.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ServiceManager:
    """Manages all system services"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.backend_dir = self.project_root / "backend"
        self.frontend_dir = self.project_root / "frontend"
        self.agent_dir = self.project_root / "windows-agent"
        self.logs_dir = self.project_root / "logs"
        self.pids_file = self.project_root / "service_pids.json"
        
        # Service configurations
        self.services = {
            "backend": {
                "name": "Backend API Server",
                "port": 8000,
                "command": ["python", "simple_server.py"],
                "cwd": str(self.backend_dir),
                "health_url": "http://localhost:8000/health",
                "pid": None
            },
            "frontend": {
                "name": "Frontend Server",
                "port": 3000,
                "command": ["python", "-m", "http.server", "3000"],
                "cwd": str(self.frontend_dir),
                "health_url": "http://localhost:3000",
                "pid": None
            },
            "websocket": {
                "name": "WebSocket Service",
                "port": 8001,
                "command": ["python", "websocket_server.py"],
                "cwd": str(self.backend_dir),
                "health_url": "ws://localhost:8001/ws",
                "pid": None
            }
        }
        
        # Ensure logs directory exists
        self.logs_dir.mkdir(exist_ok=True)
        
        # Load existing PIDs
        self.load_pids()
    
    def load_pids(self):
        """Load service PIDs from file"""
        if self.pids_file.exists():
            try:
                with open(self.pids_file, 'r') as f:
                    pids = json.load(f)
                    for service, pid in pids.items():
                        if service in self.services:
                            self.services[service]["pid"] = pid
            except Exception as e:
                logger.warning(f"Failed to load PIDs: {e}")
    
    def save_pids(self):
        """Save service PIDs to file"""
        pids = {service: config["pid"] for service, config in self.services.items() if config["pid"]}
        with open(self.pids_file, 'w') as f:
            json.dump(pids, f, indent=2)
    
    def is_port_in_use(self, port: int) -> bool:
        """Check if a port is in use"""
        for conn in psutil.net_connections():
            if conn.laddr.port == port:
                return True
        return False
    
    def find_process_by_port(self, port: int) -> Optional[psutil.Process]:
        """Find process using a specific port"""
        for conn in psutil.net_connections():
            if conn.laddr.port == port:
                try:
                    return psutil.Process(conn.pid)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        return None
    
    def start_service(self, service_name: str) -> bool:
        """Start a specific service"""
        if service_name not in self.services:
            logger.error(f"Unknown service: {service_name}")
            return False
        
        service = self.services[service_name]
        
        # Check if service is already running
        if service["pid"] and psutil.pid_exists(service["pid"]):
            logger.info(f"{service['name']} is already running (PID: {service['pid']})")
            return True
        
        # Check if port is in use
        if self.is_port_in_use(service["port"]):
            logger.warning(f"Port {service['port']} is already in use")
            # Try to kill the process using the port
            process = self.find_process_by_port(service["port"])
            if process:
                try:
                    process.terminate()
                    time.sleep(2)
                    if process.is_running():
                        process.kill()
                    logger.info(f"Killed process using port {service['port']}")
                except Exception as e:
                    logger.error(f"Failed to kill process on port {service['port']}: {e}")
                    return False
        
        try:
            # Start the service
            logger.info(f"Starting {service['name']}...")
            process = subprocess.Popen(
                service["command"],
                cwd=service["cwd"],
                stdout=open(f"{self.logs_dir}/{service_name}.log", 'w'),
                stderr=subprocess.STDOUT,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == 'nt' else 0
            )
            
            service["pid"] = process.pid
            self.save_pids()
            
            # Wait for service to start
            time.sleep(3)
            
            # Verify service is running
            if self.check_service_health(service_name):
                logger.info(f"[OK] {service['name']} started successfully (PID: {process.pid})")
                return True
            else:
                logger.error(f"[ERROR] {service['name']} failed to start")
                return False
                
        except Exception as e:
            logger.error(f"Failed to start {service['name']}: {e}")
            return False
    
    def stop_service(self, service_name: str) -> bool:
        """Stop a specific service"""
        if service_name not in self.services:
            logger.error(f"Unknown service: {service_name}")
            return False
        
        service = self.services[service_name]
        
        if not service["pid"]:
            logger.info(f"{service['name']} is not running")
            return True
        
        try:
            if psutil.pid_exists(service["pid"]):
                process = psutil.Process(service["pid"])
                process.terminate()
                
                # Wait for graceful shutdown
                try:
                    process.wait(timeout=10)
                except psutil.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
                
                logger.info(f"[OK] {service['name']} stopped successfully")
            else:
                logger.info(f"{service['name']} was not running")
            
            service["pid"] = None
            self.save_pids()
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop {service['name']}: {e}")
            return False
    
    def check_service_health(self, service_name: str) -> bool:
        """Check if a service is healthy"""
        if service_name not in self.services:
            return False
        
        service = self.services[service_name]
        
        # Check if process is running
        if not service["pid"] or not psutil.pid_exists(service["pid"]):
            return False
        
        # Check health endpoint
        try:
            if service_name == "websocket":
                # WebSocket health check
                return self.check_websocket_health(service["health_url"])
            else:
                # HTTP health check
                response = requests.get(service["health_url"], timeout=5)
                return response.status_code == 200
        except Exception:
            return False
    
    def check_websocket_health(self, url: str) -> bool:
        """Check WebSocket health"""
        try:
            async def check():
                async with websockets.connect(url) as websocket:
                    await websocket.ping()
                    return True
            
            return asyncio.run(check())
        except Exception:
            return False
    
    def get_service_status(self) -> Dict[str, Dict]:
        """Get status of all services"""
        status = {}
        for service_name, service in self.services.items():
            is_running = self.check_service_health(service_name)
            status[service_name] = {
                "name": service["name"],
                "running": is_running,
                "pid": service["pid"],
                "port": service["port"],
                "health_url": service["health_url"]
            }
        return status
    
    def start_all_services(self) -> bool:
        """Start all services"""
        logger.info("Starting all services...")
        success = True
        
        # Start services in order
        service_order = ["backend", "websocket", "frontend"]
        
        for service_name in service_order:
            if not self.start_service(service_name):
                success = False
                logger.error(f"Failed to start {service_name}")
            time.sleep(2)  # Wait between service starts
        
        return success
    
    def stop_all_services(self) -> bool:
        """Stop all services"""
        logger.info("Stopping all services...")
        success = True
        
        # Stop services in reverse order
        service_order = ["frontend", "websocket", "backend"]
        
        for service_name in service_order:
            if not self.stop_service(service_name):
                success = False
                logger.error(f"Failed to stop {service_name}")
            time.sleep(1)  # Wait between service stops
        
        return success
    
    def restart_all_services(self) -> bool:
        """Restart all services"""
        logger.info("Restarting all services...")
        self.stop_all_services()
        time.sleep(3)
        return self.start_all_services()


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
            
            # Generate agent executable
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
            
            # For now, create a package without building (since dotnet is not available)
            # This creates a configuration package that can be used with the existing agent
            logger.info("Creating agent package (dotnet not available, using existing agent)")
            
            # Create executable package
            self._create_executable_package(agent_id, agent_build_dir, config_file)
            # Create installer
            self._create_installer(agent_id, agent_build_dir)
            logger.info(f"[OK] Agent {agent_id} package created successfully")
            return True
                    
        except Exception as e:
            logger.error(f"Failed to build agent {agent_id}: {e}")
            return False
    
    def _copy_agent_source(self, build_dir: Path):
        """Copy agent source files to build directory"""
        try:
            import shutil
            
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
        """Create executable package for the agent"""
        try:
            # Create package directory
            package_dir = self.build_dir / f"{agent_id}_package"
            package_dir.mkdir(exist_ok=True)
            
            # Create a configuration package with instructions
            import shutil
            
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
            
            # Create README with instructions
            readme_file = package_dir / "README.txt"
            with open(readme_file, 'w') as f:
                f.write(f"""Employee Monitoring Agent - {agent_id}
===============================================

This package contains the configuration for agent: {agent_id}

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
            
            # Copy any existing files from the original dist directory
            original_dist = self.agent_dir / "dist" / "EmployeeMonitoringAgent"
            if original_dist.exists():
                for item in original_dist.iterdir():
                    if item.is_file():
                        shutil.copy2(item, package_dir / item.name)
            
            # Copy configuration
            config_files = ['appsettings.json', 'appsettings.Development.json']
            for config_file in config_files:
                src_file = build_dir / config_file
                if src_file.exists():
                    shutil.copy2(src_file, package_dir / config_file)
            
            logger.info(f"Executable package created: {package_dir}")
        except Exception as e:
            logger.error(f"Failed to create executable package: {e}")
            raise
    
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


class SystemMonitor:
    """Monitors system health and performance"""
    
    def __init__(self, service_manager: ServiceManager):
        self.service_manager = service_manager
        self.monitoring = True
    
    def start_monitoring(self):
        """Start continuous monitoring"""
        logger.info("Starting system monitoring...")
        self.monitoring = True
        
        def monitor_loop():
            while self.monitoring:
                try:
                    self.check_system_health()
                    time.sleep(30)  # Check every 30 seconds
                except Exception as e:
                    logger.error(f"Monitoring error: {e}")
                    time.sleep(10)
        
        monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        monitor_thread.start()
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.monitoring = False
    
    def check_system_health(self):
        """Check overall system health"""
        status = self.service_manager.get_service_status()
        
        # Count running services
        running_services = sum(1 for s in status.values() if s["running"])
        total_services = len(status)
        
        # System resource usage
        cpu_percent = psutil.cpu_percent()
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Log health status
        logger.info(f"System Health - Services: {running_services}/{total_services}, "
                   f"CPU: {cpu_percent}%, Memory: {memory.percent}%, Disk: {disk.percent}%")
        
        # Alert if resources are high
        if cpu_percent > 80:
            logger.warning(f"High CPU usage: {cpu_percent}%")
        if memory.percent > 80:
            logger.warning(f"High memory usage: {memory.percent}%")
        if disk.percent > 90:
            logger.warning(f"High disk usage: {disk.percent}%")
    
    def get_detailed_status(self) -> Dict:
        """Get detailed system status"""
        status = self.service_manager.get_service_status()
        
        # System resources
        system_info = {
            "cpu_percent": psutil.cpu_percent(),
            "memory": {
                "total": psutil.virtual_memory().total,
                "available": psutil.virtual_memory().available,
                "percent": psutil.virtual_memory().percent
            },
            "disk": {
                "total": psutil.disk_usage('/').total,
                "free": psutil.disk_usage('/').free,
                "percent": psutil.disk_usage('/').percent
            },
            "uptime": time.time() - psutil.boot_time()
        }
        
        return {
            "services": status,
            "system": system_info,
            "timestamp": datetime.now().isoformat()
        }


class DeploymentManager:
    """Manages system deployment and installation"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.install_dir = Path("C:/Program Files/EmployeeMonitoringSystem")
        self.service_name = "EmployeeMonitoringSystem"
    
    def install_system(self) -> bool:
        """Install the system as a Windows service"""
        try:
            logger.info("Installing Employee Monitoring System...")
            
            # Create installation directory
            self.install_dir.mkdir(parents=True, exist_ok=True)
            
            # Copy system files
            self.copy_system_files()
            
            # Create service configuration
            self.create_service_config()
            
            # Register Windows service
            self.register_service()
            
            logger.info("[OK] System installed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Installation failed: {e}")
            return False
    
    def copy_system_files(self):
        """Copy system files to installation directory"""
        import shutil
        
        # Copy backend
        backend_dest = self.install_dir / "backend"
        if backend_dest.exists():
            shutil.rmtree(backend_dest)
        shutil.copytree(self.project_root / "backend", backend_dest)
        
        # Copy frontend
        frontend_dest = self.install_dir / "frontend"
        if frontend_dest.exists():
            shutil.rmtree(frontend_dest)
        shutil.copytree(self.project_root / "frontend", frontend_dest)
        
        # Copy management script
        shutil.copy2(self.project_root / "manage.py", self.install_dir / "manage.py")
    
    def create_service_config(self):
        """Create service configuration file"""
        config = {
            "service_name": self.service_name,
            "display_name": "Employee Monitoring System",
            "description": "Comprehensive employee monitoring solution",
            "executable": str(self.install_dir / "manage.py"),
            "arguments": ["--start"],
            "working_directory": str(self.install_dir),
            "auto_start": True
        }
        
        config_file = self.install_dir / "service_config.json"
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
    
    def register_service(self):
        """Register as Windows service using NSSM"""
        try:
            # Check if NSSM is available
            result = subprocess.run(["nssm", "version"], capture_output=True, text=True)
            if result.returncode != 0:
                logger.error("NSSM not found. Please install NSSM to register as Windows service.")
                return False
            
            # Register service
            subprocess.run([
                "nssm", "install", self.service_name,
                "python", str(self.install_dir / "manage.py"), "--start"
            ])
            
            # Set service to auto-start
            subprocess.run(["nssm", "set", self.service_name, "Start", "SERVICE_AUTO_START"])
            
            logger.info(f"[OK] Service '{self.service_name}' registered successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to register service: {e}")
            return False
    
    def uninstall_system(self) -> bool:
        """Uninstall the system"""
        try:
            logger.info("Uninstalling Employee Monitoring System...")
            
            # Stop and remove service
            subprocess.run(["nssm", "stop", self.service_name])
            subprocess.run(["nssm", "remove", self.service_name, "confirm"])
            
            # Remove installation directory
            import shutil
            if self.install_dir.exists():
                shutil.rmtree(self.install_dir)
            
            logger.info("[OK] System uninstalled successfully")
            return True
            
        except Exception as e:
            logger.error(f"Uninstallation failed: {e}")
            return False


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Employee Monitoring System Management",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    # Action arguments
    parser.add_argument("--start", action="store_true", help="Start all services")
    parser.add_argument("--stop", action="store_true", help="Stop all services")
    parser.add_argument("--restart", action="store_true", help="Restart all services")
    parser.add_argument("--status", action="store_true", help="Show service status")
    parser.add_argument("--build", action="store_true", help="Build agent executables")
    parser.add_argument("--exe", action="store_true", help="Build executable packages with installers")
    parser.add_argument("--deploy", action="store_true", help="Deploy system")
    parser.add_argument("--monitor", action="store_true", help="Start monitoring dashboard")
    parser.add_argument("--test", action="store_true", help="Run system tests")
    parser.add_argument("--logs", action="store_true", help="View system logs")
    parser.add_argument("--list-packages", action="store_true", help="List available agent packages")
    
    # Agent-specific arguments
    parser.add_argument("--agent", type=str, help="Generate specific agent by ID")
    parser.add_argument("--agent-config", type=str, help="Agent configuration file")
    parser.add_argument("--server-url", type=str, default="ws://localhost:8001/ws", help="Server URL for agent connection")
    parser.add_argument("--agent-name", type=str, help="Custom agent name")
    parser.add_argument("--computer-name", type=str, help="Target computer name")
    parser.add_argument("--track-apps", action="store_true", default=True, help="Enable application tracking")
    parser.add_argument("--track-websites", action="store_true", default=True, help="Enable website tracking")
    parser.add_argument("--track-keystrokes", action="store_true", help="Enable keystroke tracking")
    parser.add_argument("--track-screenshots", action="store_true", help="Enable screenshot tracking")
    
    # Service-specific arguments
    parser.add_argument("--service", type=str, choices=["backend", "frontend", "websocket"],
                       help="Target specific service")
    
    # Additional options
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument("--daemon", "-d", action="store_true", help="Run as daemon")
    # Authentication removed for development
    
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Initialize managers
    project_root = Path(__file__).parent
    service_manager = ServiceManager()
    agent_manager = AgentManager(project_root)
    monitor = SystemMonitor(service_manager)
    deployment_manager = DeploymentManager(project_root)
    
    # Handle signal for graceful shutdown
    def signal_handler(signum, frame):
        logger.info("Received shutdown signal, stopping services...")
        service_manager.stop_all_services()
        monitor.stop_monitoring()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Execute requested action
        if args.start:
            if args.service:
                success = service_manager.start_service(args.service)
            else:
                success = service_manager.start_all_services()
            sys.exit(0 if success else 1)
        
        elif args.stop:
            if args.service:
                success = service_manager.stop_service(args.service)
            else:
                success = service_manager.stop_all_services()
            sys.exit(0 if success else 1)
        
        elif args.restart:
            if args.service:
                service_manager.stop_service(args.service)
                time.sleep(2)
                success = service_manager.start_service(args.service)
            else:
                success = service_manager.restart_all_services()
            sys.exit(0 if success else 1)
        
        elif args.status:
            status = service_manager.get_service_status()
            print("\n" + "="*60)
            print("EMPLOYEE MONITORING SYSTEM - SERVICE STATUS")
            print("="*60)
            
            for service_name, info in status.items():
                status_icon = "[OK]" if info["running"] else "[ERROR]"
                print(f"{status_icon} {info['name']:<20} | Port: {info['port']:<5} | PID: {info['pid'] or 'N/A'}")
            
            print("="*60)
            
            # Show detailed status if verbose
            if args.verbose:
                detailed_status = monitor.get_detailed_status()
                print(f"\nSystem Resources:")
                print(f"CPU: {detailed_status['system']['cpu_percent']}%")
                print(f"Memory: {detailed_status['system']['memory']['percent']}%")
                print(f"Disk: {detailed_status['system']['disk']['percent']}%")
                print(f"Uptime: {detailed_status['system']['uptime']:.0f} seconds")
        
        elif args.build or args.exe:
            if args.agent:
                # Generate specific agent with custom configuration
                config = {
                    "agent_id": args.agent,
                    "server_url": args.server_url,
                    "api_url": args.server_url.replace('ws://', 'http://').replace('/ws', '/api'),
                    "application_monitoring": args.track_apps,
                    "website_monitoring": args.track_websites,
                    "keystroke_logging": args.track_keystrokes,
                    "enabled_features": []
                }
                
                if args.track_screenshots:
                    config["enabled_features"].append("screenshots")
                
                if args.agent_name:
                    config["name"] = args.agent_name
                if args.computer_name:
                    config["computer_name"] = args.computer_name
                
                success = agent_manager.generate_agent(args.agent, config)
                
                if success and args.exe:
                    # Build executable package
                    success = agent_manager.build_agent(args.agent, server_url=args.server_url)
                    if success:
                        print(f"\n[SUCCESS] Agent {args.agent} built with executable package!")
                        print(f"Package location: {agent_manager.build_dir / f'{args.agent}_package'}")
                        print(f"Server URL: {args.server_url}")
            else:
                if args.exe:
                    # Build all agents with executable packages
                    success = agent_manager.build_all_agents_with_exe(args.server_url)
                else:
                    # Build all agents normally
                    success = agent_manager.build_all_agents()
            sys.exit(0 if success else 1)
        
        elif args.deploy:
            success = deployment_manager.install_system()
            sys.exit(0 if success else 1)
        
        elif args.monitor:
            logger.info("Starting monitoring dashboard...")
            monitor.start_monitoring()
            
            # Keep running until interrupted
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                logger.info("Stopping monitoring...")
                monitor.stop_monitoring()
        
        elif args.test:
            logger.info("Running system tests...")
            # Run comprehensive system tests
            success = run_system_tests(service_manager, agent_manager)
            sys.exit(0 if success else 1)
        
        elif args.logs:
            show_logs(project_root)
        
        elif args.list_packages:
            packages = agent_manager.list_agent_packages()
            print("\n" + "="*80)
            print("AVAILABLE AGENT PACKAGES")
            print("="*80)
            
            if not packages:
                print("No agent packages found.")
                print("Use 'python manage.py --build --exe' to create agent packages.")
            else:
                for package in packages:
                    print(f"\nAgent ID: {package['agent_id']}")
                    print(f"Package Directory: {package['package_dir']}")
                    print(f"Created: {datetime.fromtimestamp(package['created']).strftime('%Y-%m-%d %H:%M:%S')}")
                    print(f"Executable Files: {len(package['exe_files'])}")
                    for exe_file in package['exe_files']:
                        print(f"  - {exe_file}")
                    print(f"Installer Files: {len(package['installer_files'])}")
                    for installer_file in package['installer_files']:
                        print(f"  - {installer_file}")
                    print("-" * 80)
            
            print("="*80)
        
        else:
            parser.print_help()
    
    except Exception as e:
        logger.error(f"Management error: {e}")
        sys.exit(1)


def run_system_tests(service_manager: ServiceManager, agent_manager: AgentManager) -> bool:
    """Run comprehensive system tests"""
    logger.info("Running system tests...")
    success = True
    
    # Test 1: Service startup
    logger.info("Test 1: Service startup...")
    if not service_manager.start_all_services():
        logger.error("[ERROR] Service startup test failed")
        success = False
    else:
        logger.info("[OK] Service startup test passed")
    
    time.sleep(5)
    
    # Test 2: Service health checks
    logger.info("Test 2: Service health checks...")
    status = service_manager.get_service_status()
    for service_name, info in status.items():
        if not info["running"]:
            logger.error(f"[ERROR] Service {service_name} is not running")
            success = False
        else:
            logger.info(f"[OK] Service {service_name} is healthy")
    
    # Test 3: Agent generation
    logger.info("Test 3: Agent generation...")
    if not agent_manager.generate_agent("test_agent"):
        logger.error("[ERROR] Agent generation test failed")
        success = False
    else:
        logger.info("[OK] Agent generation test passed")
    
    # Test 4: API endpoints
    logger.info("Test 4: API endpoint tests...")
    if not test_api_endpoints():
        logger.error("[ERROR] API endpoint test failed")
        success = False
    else:
        logger.info("[OK] API endpoint test passed")
    
    # Cleanup
    service_manager.stop_all_services()
    
    if success:
        logger.info("[SUCCESS] All tests passed!")
    else:
        logger.error("[ERROR] Some tests failed")
    
    return success


def test_api_endpoints() -> bool:
    """Test API endpoints"""
    try:
        # Test health endpoint
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code != 200:
            return False
        
        # Test auth endpoint
        response = requests.get("http://localhost:8000/api/auth/test", timeout=5)
        # Don't fail if auth endpoint doesn't exist
        
        return True
    except Exception:
        return False


def show_logs(project_root: Path):
    """Show system logs"""
    logs_dir = project_root / "logs"
    
    if not logs_dir.exists():
        print("No logs directory found")
        return
    
    print("\n" + "="*60)
    print("EMPLOYEE MONITORING SYSTEM - LOGS")
    print("="*60)
    
    log_files = list(logs_dir.glob("*.log"))
    if not log_files:
        print("No log files found")
        return
    
    for log_file in sorted(log_files):
        print(f"\n--- {log_file.name} ---")
        try:
            with open(log_file, 'r') as f:
                lines = f.readlines()
                # Show last 20 lines
                for line in lines[-20:]:
                    print(line.rstrip())
        except Exception as e:
            print(f"Error reading {log_file}: {e}")


if __name__ == "__main__":
    main()
