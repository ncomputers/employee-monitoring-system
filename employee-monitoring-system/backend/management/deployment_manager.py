"""
Deployment Manager for Employee Monitoring System

Handles system deployment and installation.
"""

import os
import sys
import shutil
import logging
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class DeploymentManager:
    """Manages system deployment and installation"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.backend_dir = project_root / "backend"
        self.frontend_dir = project_root / "frontend"
        self.agent_dir = project_root / "windows-agent"
        self.deploy_dir = project_root / "deploy"
        
        # Ensure deploy directory exists
        self.deploy_dir.mkdir(exist_ok=True)
    
    def install_system(self) -> bool:
        """Install the entire system"""
        try:
            logger.info("Installing Employee Monitoring System...")
            
            # Create deployment structure
            self._create_deployment_structure()
            
            # Copy backend files
            self._deploy_backend()
            
            # Copy frontend files
            self._deploy_frontend()
            
            # Copy agent files
            self._deploy_agent()
            
            # Create installation scripts
            self._create_installation_scripts()
            
            logger.info("[OK] System installation completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to install system: {e}")
            return False
    
    def _create_deployment_structure(self):
        """Create deployment directory structure"""
        directories = [
            "backend",
            "frontend", 
            "windows-agent",
            "config",
            "logs",
            "scripts"
        ]
        
        for directory in directories:
            (self.deploy_dir / directory).mkdir(exist_ok=True)
    
    def _deploy_backend(self):
        """Deploy backend files"""
        logger.info("Deploying backend...")
        
        backend_deploy_dir = self.deploy_dir / "backend"
        
        # Copy backend source files
        for item in self.backend_dir.iterdir():
            if item.name not in ['__pycache__', '.pytest_cache', '*.pyc']:
                if item.is_dir():
                    shutil.copytree(item, backend_deploy_dir / item.name, dirs_exist_ok=True)
                else:
                    shutil.copy2(item, backend_deploy_dir / item.name)
        
        # Create requirements.txt
        requirements_file = backend_deploy_dir / "requirements.txt"
        with open(requirements_file, 'w') as f:
            f.write("""fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
alembic==1.12.1
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
websockets==12.0
psutil==5.9.6
requests==2.31.0
""")
        
        logger.info("Backend deployed successfully")
    
    def _deploy_frontend(self):
        """Deploy frontend files"""
        logger.info("Deploying frontend...")
        
        frontend_deploy_dir = self.deploy_dir / "frontend"
        
        # Copy frontend files
        for item in self.frontend_dir.iterdir():
            if item.is_dir():
                shutil.copytree(item, frontend_deploy_dir / item.name, dirs_exist_ok=True)
            else:
                shutil.copy2(item, frontend_deploy_dir / item.name)
        
        logger.info("Frontend deployed successfully")
    
    def _deploy_agent(self):
        """Deploy agent files"""
        logger.info("Deploying agent...")
        
        agent_deploy_dir = self.deploy_dir / "windows-agent"
        
        # Copy agent files
        for item in self.agent_dir.iterdir():
            if item.name not in ['bin', 'obj', 'dist']:
                if item.is_dir():
                    shutil.copytree(item, agent_deploy_dir / item.name, dirs_exist_ok=True)
                else:
                    shutil.copy2(item, agent_deploy_dir / item.name)
        
        logger.info("Agent deployed successfully")
    
    def _create_installation_scripts(self):
        """Create installation scripts"""
        scripts_dir = self.deploy_dir / "scripts"
        
        # Create Windows installation script
        install_script = scripts_dir / "install.bat"
        with open(install_script, 'w') as f:
            f.write("""@echo off
echo Installing Employee Monitoring System...

REM Create system directories
if not exist "C:\\Program Files\\EmployeeMonitoringSystem" mkdir "C:\\Program Files\\EmployeeMonitoringSystem"
if not exist "C:\\ProgramData\\EmployeeMonitoringSystem" mkdir "C:\\ProgramData\\EmployeeMonitoringSystem"

REM Copy system files
echo Copying system files...
xcopy /E /I /Y backend "C:\\Program Files\\EmployeeMonitoringSystem\\backend"
xcopy /E /I /Y frontend "C:\\Program Files\\EmployeeMonitoringSystem\\frontend"
xcopy /E /I /Y windows-agent "C:\\Program Files\\EmployeeMonitoringSystem\\windows-agent"

REM Install Python dependencies
echo Installing Python dependencies...
cd "C:\\Program Files\\EmployeeMonitoringSystem\\backend"
pip install -r requirements.txt

REM Create Windows Service
echo Creating Windows Service...
sc create "EmployeeMonitoringSystem" binPath= "C:\\Program Files\\EmployeeMonitoringSystem\\backend\\main.py" start= auto DisplayName= "Employee Monitoring System"

REM Start service
echo Starting service...
sc start "EmployeeMonitoringSystem"

echo Installation completed!
echo System installed to: C:\\Program Files\\EmployeeMonitoringSystem
pause
""")
        
        # Create Linux installation script
        install_script_linux = scripts_dir / "install.sh"
        with open(install_script_linux, 'w') as f:
            f.write("""#!/bin/bash
echo "Installing Employee Monitoring System..."

# Create system directories
sudo mkdir -p /opt/EmployeeMonitoringSystem
sudo mkdir -p /var/lib/EmployeeMonitoringSystem
sudo mkdir -p /var/log/EmployeeMonitoringSystem

# Copy system files
echo "Copying system files..."
sudo cp -r backend /opt/EmployeeMonitoringSystem/
sudo cp -r frontend /opt/EmployeeMonitoringSystem/
sudo cp -r windows-agent /opt/EmployeeMonitoringSystem/

# Install Python dependencies
echo "Installing Python dependencies..."
cd /opt/EmployeeMonitoringSystem/backend
pip3 install -r requirements.txt

# Create systemd service
echo "Creating systemd service..."
sudo tee /etc/systemd/system/employee-monitoring.service > /dev/null <<EOF
[Unit]
Description=Employee Monitoring System
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/EmployeeMonitoringSystem/backend
ExecStart=/usr/bin/python3 main.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable employee-monitoring
sudo systemctl start employee-monitoring

echo "Installation completed!"
echo "System installed to: /opt/EmployeeMonitoringSystem"
""")
        
        # Make Linux script executable
        if sys.platform != "win32":
            os.chmod(install_script_linux, 0o755)
        
        logger.info("Installation scripts created successfully")
    
    def create_agent_package(self, agent_id: str, config: Dict) -> bool:
        """Create a standalone agent package"""
        try:
            logger.info(f"Creating agent package: {agent_id}")
            
            package_dir = self.deploy_dir / f"agent_{agent_id}"
            package_dir.mkdir(exist_ok=True)
            
            # Copy agent source
            agent_source_dir = package_dir / "source"
            shutil.copytree(self.agent_dir, agent_source_dir)
            
            # Create configuration
            config_file = package_dir / "agent_config.json"
            import json
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            
            # Create installation script
            install_script = package_dir / "install.bat"
            with open(install_script, 'w') as f:
                f.write(f"""@echo off
echo Installing Employee Monitoring Agent: {agent_id}

REM Copy agent files
xcopy /E /I /Y source "C:\\Program Files\\EmployeeMonitoringAgent_{agent_id}"

REM Install as Windows Service
sc create "EmployeeMonitoringAgent_{agent_id}" binPath= "C:\\Program Files\\EmployeeMonitoringAgent_{agent_id}\\EmployeeMonitoringAgent.exe" start= auto DisplayName= "Employee Monitoring Agent {agent_id}"

REM Start service
sc start "EmployeeMonitoringAgent_{agent_id}"

echo Installation completed!
pause
""")
            
            logger.info(f"Agent package created: {package_dir}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create agent package: {e}")
            return False
