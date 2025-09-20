"""
Service Manager for Employee Monitoring System

Handles starting, stopping, and monitoring of all system services.
"""

import os
import sys
import time
import signal
import subprocess
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import requests
import psutil

logger = logging.getLogger(__name__)


class ServiceManager:
    """Manages all system services"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.backend_dir = project_root / "backend"
        self.frontend_dir = project_root / "frontend"
        self.logs_dir = project_root / "logs"
        self.pids_file = project_root / "service_pids.json"
        
        # Ensure directories exist
        self.logs_dir.mkdir(exist_ok=True)
        
        # Service configurations
        self.services = {
            "backend": {
                "name": "Backend API Server",
                "port": 8000,
                "command": self._get_backend_command(),
                "cwd": str(self.backend_dir),
                "health_url": "http://localhost:8000/health",
                "pid": None
            },
            "frontend": {
                "name": "Frontend Server",
                "port": 3000,
                "command": self._get_frontend_command(),
                "cwd": str(self.frontend_dir),
                "health_url": "http://localhost:3000",
                "pid": None
            },
            "websocket": {
                "name": "WebSocket Service",
                "port": 8001,
                "command": self._get_websocket_command(),
                "cwd": str(self.backend_dir),
                "health_url": "http://localhost:8001/",
                "pid": None
            }
        }
        
        # Load existing PIDs
        self._load_pids()
    
    def _get_backend_command(self) -> List[str]:
        """Get backend service command based on OS"""
        return ["python", "simple_server.py"]
    
    def _get_frontend_command(self) -> List[str]:
        """Get frontend service command based on OS"""
        if sys.platform == "win32":
            return ["python", "-m", "http.server", "3000"]
        else:
            return ["python3", "-m", "http.server", "3000"]
    
    def _get_websocket_command(self) -> List[str]:
        """Get WebSocket service command"""
        return ["python", "websocket_server.py"]
    
    def _load_pids(self):
        """Load existing process IDs from file"""
        if self.pids_file.exists():
            try:
                with open(self.pids_file, 'r') as f:
                    pids = json.load(f)
                    for service_name, pid in pids.items():
                        if service_name in self.services:
                            self.services[service_name]["pid"] = pid
            except Exception as e:
                logger.warning(f"Failed to load PIDs: {e}")
    
    def _save_pids(self):
        """Save current process IDs to file"""
        try:
            pids = {name: info["pid"] for name, info in self.services.items() if info["pid"]}
            with open(self.pids_file, 'w') as f:
                json.dump(pids, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save PIDs: {e}")
    
    def _is_port_in_use(self, port: int) -> bool:
        """Check if a port is already in use"""
        try:
            for conn in psutil.net_connections():
                if conn.laddr.port == port and conn.status == 'LISTEN':
                    return True
            return False
        except Exception:
            return False
    
    def _is_process_running(self, pid: int) -> bool:
        """Check if a process is still running"""
        try:
            return psutil.pid_exists(pid)
        except Exception:
            return False
    
    def _start_service(self, service_name: str) -> bool:
        """Start a specific service"""
        if service_name not in self.services:
            logger.error(f"Unknown service: {service_name}")
            return False
        
        service = self.services[service_name]
        
        # Check if already running
        if service["pid"] and self._is_process_running(service["pid"]):
            logger.info(f"{service['name']} is already running (PID: {service['pid']})")
            return True
        
        # Check if port is in use
        if self._is_port_in_use(service["port"]):
            logger.error(f"Port {service['port']} is already in use")
            return False
        
        try:
            # Start the service
            logger.info(f"Starting {service['name']}...")
            
            # Create log file
            log_file = self.logs_dir / f"{service_name}.log"
            
            with open(log_file, 'w') as f:
                process = subprocess.Popen(
                    service["command"],
                    cwd=service["cwd"],
                    stdout=f,
                    stderr=subprocess.STDOUT,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0
                )
            
            service["pid"] = process.pid
            self._save_pids()
            
            # Wait a moment and check if it started successfully
            time.sleep(2)
            
            if self._is_process_running(process.pid):
                logger.info(f"[OK] {service['name']} started successfully (PID: {process.pid})")
                return True
            else:
                logger.error(f"[ERROR] {service['name']} failed to start")
                return False
                
        except Exception as e:
            logger.error(f"Failed to start {service['name']}: {e}")
            return False
    
    def _stop_service(self, service_name: str) -> bool:
        """Stop a specific service"""
        if service_name not in self.services:
            logger.error(f"Unknown service: {service_name}")
            return False
        
        service = self.services[service_name]
        
        if not service["pid"]:
            logger.info(f"{service['name']} is not running")
            return True
        
        try:
            if self._is_process_running(service["pid"]):
                logger.info(f"Stopping {service['name']} (PID: {service['pid']})...")
                
                # Try graceful termination first
                try:
                    process = psutil.Process(service["pid"])
                    process.terminate()
                    
                    # Wait for graceful shutdown
                    try:
                        process.wait(timeout=10)
                    except psutil.TimeoutExpired:
                        # Force kill if graceful shutdown fails
                        process.kill()
                        process.wait(timeout=5)
                        
                except psutil.NoSuchProcess:
                    pass  # Process already terminated
                
                logger.info(f"[OK] {service['name']} stopped successfully")
            else:
                logger.info(f"{service['name']} was not running")
            
            service["pid"] = None
            self._save_pids()
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop {service['name']}: {e}")
            return False
    
    def start_service(self, service_name: str) -> bool:
        """Start a specific service"""
        return self._start_service(service_name)
    
    def stop_service(self, service_name: str) -> bool:
        """Stop a specific service"""
        return self._stop_service(service_name)
    
    def start_all_services(self) -> bool:
        """Start all services"""
        logger.info("Starting all services...")
        success = True
        
        # Start services in order
        service_order = ["backend", "websocket", "frontend"]
        
        for service_name in service_order:
            if not self._start_service(service_name):
                success = False
                # Continue starting other services even if one fails
        
        return success
    
    def stop_all_services(self) -> bool:
        """Stop all services"""
        logger.info("Stopping all services...")
        success = True
        
        # Stop services in reverse order
        service_order = ["frontend", "websocket", "backend"]
        
        for service_name in service_order:
            if not self._stop_service(service_name):
                success = False
        
        return success
    
    def restart_all_services(self) -> bool:
        """Restart all services"""
        logger.info("Restarting all services...")
        self.stop_all_services()
        time.sleep(2)
        return self.start_all_services()
    
    def get_service_status(self) -> Dict[str, Dict]:
        """Get status of all services"""
        status = {}
        
        for service_name, service in self.services.items():
            running = False
            pid = service["pid"]
            
            if pid and self._is_process_running(pid):
                running = True
            else:
                # Clean up invalid PID
                if pid:
                    service["pid"] = None
                    self._save_pids()
            
            status[service_name] = {
                "name": service["name"],
                "port": service["port"],
                "pid": pid,
                "running": running
            }
        
        return status
    
    def health_check(self, service_name: str) -> bool:
        """Perform health check on a service"""
        if service_name not in self.services:
            return False
        
        service = self.services[service_name]
        
        if not service["pid"] or not self._is_process_running(service["pid"]):
            return False
        
        try:
            response = requests.get(service["health_url"], timeout=5)
            return response.status_code == 200
        except Exception:
            return False
