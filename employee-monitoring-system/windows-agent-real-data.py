#!/usr/bin/env python3
"""
Real Windows Agent - Sends Actual Monitoring Data
=================================================

This agent collects real monitoring data from the Windows system and sends it to the server.
It implements all the monitoring features required for the Employee Monitoring System.
"""

import requests
import json
import time
import psutil
import win32gui
import win32process
import win32api
import win32con
import os
import threading
from datetime import datetime, timezone
import base64
from PIL import ImageGrab
import io
import subprocess
import socket
import platform

class RealWindowsAgent:
    def __init__(self, server_url="http://localhost:8000", agent_id="REAL_WINDOWS_AGENT"):
        self.server_url = server_url
        self.agent_id = agent_id
        self.running = False
        self.monitoring_threads = []
        self.last_heartbeat = None
        self.monitoring_data = []
        
        # Get system information
        self.computer_name = os.environ.get('COMPUTERNAME', 'Unknown')
        self.user_name = os.environ.get('USERNAME', 'Unknown')
        self.os_version = platform.platform()
        
        # Register with server
        self.register_agent()
    
    def register_agent(self):
        """Register this agent with the server"""
        try:
            agent_data = {
                "agent_id": self.agent_id,
                "name": f"Real Agent - {self.computer_name}",
                "computer_name": self.computer_name,
                "ip_address": self.get_local_ip(),
                "os_version": self.os_version,
                "version": "1.0.0",
                "capabilities": {
                    "screenshot_capture": True,
                    "application_monitoring": True,
                    "website_monitoring": True,
                    "file_monitoring": True,
                    "keystroke_monitoring": False,  # Disabled for privacy
                    "mouse_monitoring": False,      # Disabled for privacy
                    "system_monitoring": True
                }
            }
            
            response = requests.post(f"{self.server_url}/api/agents/register", json=agent_data)
            if response.status_code == 200:
                print(f"✓ Agent registered successfully: {self.agent_id}")
                return True
            else:
                print(f"✗ Failed to register agent: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"✗ Error registering agent: {e}")
            return False
    
    def get_local_ip(self):
        """Get local IP address"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
    
    def send_heartbeat(self):
        """Send heartbeat to server"""
        try:
            # Get system information
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            heartbeat_data = {
                "system_info": {
                    "cpu_usage": cpu_percent,
                    "memory_usage": memory.percent,
                    "memory_total": memory.total,
                    "memory_available": memory.available,
                    "disk_usage": disk.percent,
                    "disk_total": disk.total,
                    "disk_free": disk.free,
                    "processes": len(psutil.pids()),
                    "boot_time": psutil.boot_time(),
                    "user": self.user_name,
                    "computer": self.computer_name
                }
            }
            
            # Find agent ID from server
            agents_response = requests.get(f"{self.server_url}/api/agents/")
            if agents_response.status_code == 200:
                agents = agents_response.json()
                for agent in agents:
                    if agent.get('agent_id') == self.agent_id:
                        agent_db_id = agent['id']
                        break
                else:
                    print("✗ Agent not found in server database")
                    return False
            else:
                print("✗ Failed to get agents list")
                return False
            
            response = requests.post(f"{self.server_url}/api/agents/{agent_db_id}/heartbeat", json=heartbeat_data)
            if response.status_code == 200:
                self.last_heartbeat = datetime.now(timezone.utc)
                print(f"✓ Heartbeat sent: CPU {cpu_percent:.1f}%, Memory {memory.percent:.1f}%")
                return True
            else:
                print(f"✗ Heartbeat failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"✗ Error sending heartbeat: {e}")
            return False
    
    def get_active_window(self):
        """Get currently active window information"""
        try:
            window = win32gui.GetForegroundWindow()
            window_title = win32gui.GetWindowText(window)
            
            # Get process information
            _, pid = win32process.GetWindowThreadProcessId(window)
            try:
                process = psutil.Process(pid)
                process_name = process.name()
                process_path = process.exe()
            except:
                process_name = "Unknown"
                process_path = "Unknown"
            
            return {
                "window_title": window_title,
                "process_name": process_name,
                "process_path": process_path,
                "process_id": pid,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        except:
            return None
    
    def collect_application_data(self):
        """Collect application usage data"""
        try:
            active_window = self.get_active_window()
            if active_window and active_window['process_name'] != 'Unknown':
                app_data = {
                    "data_type": "application",
                    "data": {
                        "name": active_window['process_name'],
                        "window_title": active_window['window_title'],
                        "process_id": active_window['process_id'],
                        "process_path": active_window['process_path'],
                        "start_time": datetime.now(timezone.utc).isoformat(),
                        "duration": 30  # Assume 30 seconds per collection
                    },
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
                self.monitoring_data.append(app_data)
                print(f"📱 Application: {active_window['process_name']} - {active_window['window_title'][:50]}")
        except Exception as e:
            print(f"✗ Error collecting application data: {e}")
    
    def collect_website_data(self):
        """Collect website usage data"""
        try:
            active_window = self.get_active_window()
            if active_window and 'browser' in active_window['process_name'].lower():
                # Extract URL from window title (basic implementation)
                window_title = active_window['window_title']
                if ' - ' in window_title:
                    url = window_title.split(' - ')[-1]
                    if '.' in url and not url.startswith('http'):
                        url = f"http://{url}"
                    
                    website_data = {
                        "data_type": "website",
                        "data": {
                            "url": url,
                            "domain": url.split('/')[2] if '://' in url else url.split('/')[0],
                            "title": window_title,
                            "visit_duration": 30,
                            "browser": active_window['process_name']
                        },
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    }
                    self.monitoring_data.append(website_data)
                    print(f"🌐 Website: {url}")
        except Exception as e:
            print(f"✗ Error collecting website data: {e}")
    
    def collect_screenshot_data(self):
        """Collect screenshot data"""
        try:
            # Take screenshot
            screenshot = ImageGrab.grab()
            
            # Convert to base64
            buffer = io.BytesIO()
            screenshot.save(buffer, format='PNG')
            img_base64 = base64.b64encode(buffer.getvalue()).decode()
            
            screenshot_data = {
                "data_type": "screenshot",
                "data": {
                    "file_path": f"screenshots/screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
                    "file_size": len(buffer.getvalue()),
                    "resolution": f"{screenshot.width}x{screenshot.height}",
                    "window_title": self.get_active_window()['window_title'] if self.get_active_window() else "Unknown",
                    "image_data": img_base64[:100] + "..."  # Truncate for demo
                },
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            self.monitoring_data.append(screenshot_data)
            print(f"📸 Screenshot: {screenshot.width}x{screenshot.height}")
        except Exception as e:
            print(f"✗ Error collecting screenshot data: {e}")
    
    def collect_file_data(self):
        """Collect file activity data"""
        try:
            # Get recently accessed files (simplified)
            recent_files = []
            try:
                # Get files from user's recent documents
                recent_path = os.path.expanduser("~/Recent")
                if os.path.exists(recent_path):
                    files = os.listdir(recent_path)[:5]  # Get 5 most recent
                    for file in files:
                        file_path = os.path.join(recent_path, file)
                        if os.path.isfile(file_path):
                            stat = os.stat(file_path)
                            recent_files.append({
                                "file_path": file_path,
                                "file_name": file,
                                "action": "accessed",
                                "file_size": stat.st_size,
                                "file_type": os.path.splitext(file)[1],
                                "modified_time": datetime.fromtimestamp(stat.st_mtime).isoformat()
                            })
            except:
                pass
            
            if recent_files:
                file_data = {
                    "data_type": "file",
                    "data": recent_files[0],  # Send most recent file
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
                self.monitoring_data.append(file_data)
                print(f"📁 File: {recent_files[0]['file_name']}")
        except Exception as e:
            print(f"✗ Error collecting file data: {e}")
    
    def collect_system_data(self):
        """Collect system monitoring data"""
        try:
            # Get running processes
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    processes.append({
                        "pid": proc.info['pid'],
                        "name": proc.info['name'],
                        "cpu_percent": proc.info['cpu_percent'],
                        "memory_percent": proc.info['memory_percent']
                    })
                except:
                    continue
            
            system_data = {
                "data_type": "system",
                "data": {
                    "processes": processes[:10],  # Top 10 processes
                    "cpu_count": psutil.cpu_count(),
                    "memory_total": psutil.virtual_memory().total,
                    "disk_usage": psutil.disk_usage('/').percent,
                    "network_connections": len(psutil.net_connections())
                },
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            self.monitoring_data.append(system_data)
            print(f"💻 System: {len(processes)} processes")
        except Exception as e:
            print(f"✗ Error collecting system data: {e}")
    
    def send_monitoring_data(self):
        """Send collected monitoring data to server"""
        if not self.monitoring_data:
            return
        
        try:
            # Find agent ID from server
            agents_response = requests.get(f"{self.server_url}/api/agents/")
            if agents_response.status_code == 200:
                agents = agents_response.json()
                for agent in agents:
                    if agent.get('agent_id') == self.agent_id:
                        agent_db_id = agent['id']
                        break
                else:
                    print("✗ Agent not found in server database")
                    return False
            else:
                print("✗ Failed to get agents list")
                return False
            
            # Send bulk data
            bulk_data = {
                "agent_id": self.agent_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "data": self.monitoring_data
            }
            
            response = requests.post(f"{self.server_url}/api/monitoring/data/bulk", json=bulk_data)
            if response.status_code == 200:
                print(f"✓ Sent {len(self.monitoring_data)} monitoring data entries")
                self.monitoring_data.clear()
                return True
            else:
                print(f"✗ Failed to send monitoring data: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"✗ Error sending monitoring data: {e}")
            return False
    
    def monitoring_loop(self):
        """Main monitoring loop"""
        print("🔄 Starting monitoring loop...")
        
        while self.running:
            try:
                # Collect different types of data
                self.collect_application_data()
                time.sleep(2)
                
                self.collect_website_data()
                time.sleep(2)
                
                self.collect_file_data()
                time.sleep(2)
                
                self.collect_system_data()
                time.sleep(2)
                
                # Take screenshot every 5th iteration
                if len(self.monitoring_data) % 5 == 0:
                    self.collect_screenshot_data()
                
                # Send data every 10 iterations
                if len(self.monitoring_data) >= 10:
                    self.send_monitoring_data()
                
                time.sleep(5)  # Wait 5 seconds between collections
                
            except Exception as e:
                print(f"✗ Error in monitoring loop: {e}")
                time.sleep(10)
    
    def heartbeat_loop(self):
        """Heartbeat loop"""
        print("💓 Starting heartbeat loop...")
        
        while self.running:
            try:
                self.send_heartbeat()
                time.sleep(30)  # Send heartbeat every 30 seconds
            except Exception as e:
                print(f"✗ Error in heartbeat loop: {e}")
                time.sleep(30)
    
    def start(self):
        """Start the agent"""
        print("🚀 Starting Real Windows Agent...")
        print(f"   Server: {self.server_url}")
        print(f"   Agent ID: {self.agent_id}")
        print(f"   Computer: {self.computer_name}")
        print(f"   User: {self.user_name}")
        print("=" * 50)
        
        self.running = True
        
        # Start monitoring thread
        monitoring_thread = threading.Thread(target=self.monitoring_loop)
        monitoring_thread.daemon = True
        monitoring_thread.start()
        self.monitoring_threads.append(monitoring_thread)
        
        # Start heartbeat thread
        heartbeat_thread = threading.Thread(target=self.heartbeat_loop)
        heartbeat_thread.daemon = True
        heartbeat_thread.start()
        self.monitoring_threads.append(heartbeat_thread)
        
        print("✓ Agent started successfully!")
        print("   Monitoring: Active")
        print("   Heartbeat: Active")
        print("   Press Ctrl+C to stop")
        
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Stopping agent...")
            self.stop()
    
    def stop(self):
        """Stop the agent"""
        self.running = False
        
        # Send final data
        if self.monitoring_data:
            self.send_monitoring_data()
        
        print("✓ Agent stopped")

def main():
    """Main function"""
    print("Real Windows Agent for Employee Monitoring System")
    print("=" * 50)
    
    # Check if required packages are installed
    try:
        import psutil
        import win32gui
        import win32process
        from PIL import ImageGrab
    except ImportError as e:
        print(f"✗ Missing required package: {e}")
        print("Please install required packages:")
        print("pip install psutil pywin32 pillow requests")
        return
    
    # Create and start agent
    agent = RealWindowsAgent()
    agent.start()

if __name__ == "__main__":
    main()

