"""
System Monitor for Employee Monitoring System

Handles system health monitoring and performance tracking.
"""

import time
import logging
import psutil
from typing import Dict, List, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class SystemMonitor:
    """Monitors system health and performance"""
    
    def __init__(self, service_manager):
        self.service_manager = service_manager
        self.monitoring = False
        self.monitor_thread = None
    
    def start_monitoring(self):
        """Start system monitoring"""
        if self.monitoring:
            logger.info("Monitoring is already running")
            return
        
        self.monitoring = True
        logger.info("Starting system monitoring...")
        
        # Start monitoring in a separate thread
        import threading
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
    
    def stop_monitoring(self):
        """Stop system monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        logger.info("System monitoring stopped")
    
    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.monitoring:
            try:
                self._check_system_health()
                time.sleep(30)  # Check every 30 seconds
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
                time.sleep(10)
    
    def _check_system_health(self):
        """Check system health and log issues"""
        try:
            # Check service status
            status = self.service_manager.get_service_status()
            
            for service_name, info in status.items():
                if not info["running"]:
                    logger.warning(f"Service {service_name} is not running")
                else:
                    # Perform health check
                    if not self.service_manager.health_check(service_name):
                        logger.warning(f"Service {service_name} health check failed")
            
            # Check system resources
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            if cpu_percent > 80:
                logger.warning(f"High CPU usage: {cpu_percent}%")
            
            if memory.percent > 80:
                logger.warning(f"High memory usage: {memory.percent}%")
            
            if disk.percent > 90:
                logger.warning(f"High disk usage: {disk.percent}%")
                
        except Exception as e:
            logger.error(f"Health check failed: {e}")
    
    def get_detailed_status(self) -> Dict:
        """Get detailed system status"""
        try:
            # System resources
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # Process information
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    proc_info = proc.info
                    if proc_info['cpu_percent'] > 0 or proc_info['memory_percent'] > 1:
                        processes.append(proc_info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            # Sort by CPU usage
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
            
            # Service status
            service_status = self.service_manager.get_service_status()
            
            return {
                "timestamp": datetime.now().isoformat(),
                "system": {
                    "cpu_percent": cpu_percent,
                    "memory": {
                        "total": memory.total,
                        "available": memory.available,
                        "percent": memory.percent,
                        "used": memory.used
                    },
                    "disk": {
                        "total": disk.total,
                        "used": disk.used,
                        "free": disk.free,
                        "percent": disk.percent
                    },
                    "uptime": time.time() - psutil.boot_time()
                },
                "processes": processes[:10],  # Top 10 processes
                "services": service_status
            }
            
        except Exception as e:
            logger.error(f"Failed to get detailed status: {e}")
            return {"error": str(e)}
    
    def get_agent_status(self) -> List[Dict]:
        """Get status of all agents"""
        try:
            # This would typically query the database for agent status
            # For now, return mock data
            return [
                {
                    "agent_id": "agent_001",
                    "name": "Desktop-001",
                    "status": "online",
                    "last_heartbeat": datetime.now().isoformat(),
                    "cpu_usage": 15.2,
                    "memory_usage": 45.8
                },
                {
                    "agent_id": "agent_002", 
                    "name": "Laptop-002",
                    "status": "offline",
                    "last_heartbeat": (datetime.now() - timedelta(minutes=5)).isoformat(),
                    "cpu_usage": 0,
                    "memory_usage": 0
                }
            ]
        except Exception as e:
            logger.error(f"Failed to get agent status: {e}")
            return []
    
    def get_system_alerts(self) -> List[Dict]:
        """Get system alerts and warnings"""
        alerts = []
        
        try:
            # Check system resources
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            if cpu_percent > 90:
                alerts.append({
                    "type": "critical",
                    "message": f"CPU usage is critically high: {cpu_percent}%",
                    "timestamp": datetime.now().isoformat()
                })
            elif cpu_percent > 80:
                alerts.append({
                    "type": "warning",
                    "message": f"CPU usage is high: {cpu_percent}%",
                    "timestamp": datetime.now().isoformat()
                })
            
            if memory.percent > 90:
                alerts.append({
                    "type": "critical",
                    "message": f"Memory usage is critically high: {memory.percent}%",
                    "timestamp": datetime.now().isoformat()
                })
            elif memory.percent > 80:
                alerts.append({
                    "type": "warning",
                    "message": f"Memory usage is high: {memory.percent}%",
                    "timestamp": datetime.now().isoformat()
                })
            
            if disk.percent > 95:
                alerts.append({
                    "type": "critical",
                    "message": f"Disk usage is critically high: {disk.percent}%",
                    "timestamp": datetime.now().isoformat()
                })
            elif disk.percent > 90:
                alerts.append({
                    "type": "warning",
                    "message": f"Disk usage is high: {disk.percent}%",
                    "timestamp": datetime.now().isoformat()
                })
            
            # Check service status
            service_status = self.service_manager.get_service_status()
            for service_name, info in service_status.items():
                if not info["running"]:
                    alerts.append({
                        "type": "critical",
                        "message": f"Service {service_name} is not running",
                        "timestamp": datetime.now().isoformat()
                    })
            
        except Exception as e:
            logger.error(f"Failed to get system alerts: {e}")
            alerts.append({
                "type": "error",
                "message": f"Failed to check system status: {e}",
                "timestamp": datetime.now().isoformat()
            })
        
        return alerts
