#!/usr/bin/env python3
"""
Complete Agent Workflow Test
Tests the entire agent workflow from download to data collection
"""

import requests
import json
import time
import subprocess
import os
import sys
from datetime import datetime

class AgentWorkflowTester:
    def __init__(self, server_url="http://localhost:8000"):
        self.server_url = server_url
        self.test_results = []
        
    def log_test(self, test_name, success, message=""):
        """Log test result"""
        status = "PASS" if success else "FAIL"
        timestamp = datetime.now().strftime("%H:%M:%S")
        result = f"[{timestamp}] {test_name}: {status}"
        if message:
            result += f" - {message}"
        print(result)
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": timestamp
        })
        
    def test_server_connectivity(self):
        """Test if server is running and accessible"""
        try:
            response = requests.get(f"{self.server_url}/api/agents/", timeout=5)
            if response.status_code == 200:
                self.log_test("Server Connectivity", True, f"Server responded with status {response.status_code}")
                return True
            else:
                self.log_test("Server Connectivity", False, f"Server responded with status {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Server Connectivity", False, f"Error: {str(e)}")
            return False
    
    def test_agent_download_endpoints(self):
        """Test agent download endpoints"""
        try:
            # Test PowerShell installer download
            response = requests.get(f"{self.server_url}/api/agents/download/powershell-installer", 
                                  params={"server_url": self.server_url})
            if response.status_code == 200:
                self.log_test("PowerShell Installer Download", True, f"Downloaded {len(response.content)} bytes")
            else:
                self.log_test("PowerShell Installer Download", False, f"Status: {response.status_code}")
                
            # Test Batch installer download
            response = requests.get(f"{self.server_url}/api/agents/download/installer", 
                                  params={"server_url": self.server_url})
            if response.status_code == 200:
                self.log_test("Batch Installer Download", True, f"Downloaded {len(response.content)} bytes")
            else:
                self.log_test("Batch Installer Download", False, f"Status: {response.status_code}")
                
            return True
        except Exception as e:
            self.log_test("Agent Download Endpoints", False, f"Error: {str(e)}")
            return False
    
    def test_agent_registration(self):
        """Test agent registration endpoint"""
        try:
            agent_data = {
                "agent_id": "TEST_AGENT_123",
                "name": "Test Agent",
                "computer_name": "TEST-COMPUTER",
                "ip_address": "127.0.0.1",
                "os_version": "Windows 10",
                "version": "1.0.0",
                "capabilities": {
                    "track_applications": True,
                    "track_websites": True,
                    "track_keystrokes": False,
                    "track_screenshots": False,
                    "track_file_access": False
                }
            }
            
            response = requests.post(f"{self.server_url}/api/agents/register", json=agent_data)
            if response.status_code == 200:
                self.log_test("Agent Registration", True, f"Agent registered successfully")
                return True
            else:
                self.log_test("Agent Registration", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Agent Registration", False, f"Error: {str(e)}")
            return False
    
    def test_monitoring_data_endpoint(self):
        """Test monitoring data submission endpoint"""
        try:
            data = {
                "agent_id": "TEST_AGENT_123",
                "timestamp": datetime.now().isoformat(),
                "data": [
                    {
                        "data_type": "application",
                        "data": {
                            "name": "notepad.exe",
                            "title": "Untitled - Notepad",
                            "process_id": 1234
                        },
                        "timestamp": datetime.now().isoformat()
                    }
                ]
            }
            
            response = requests.post(f"{self.server_url}/api/monitoring/data/bulk", json=data)
            if response.status_code == 200:
                self.log_test("Monitoring Data Submission", True, f"Data submitted successfully")
                return True
            else:
                self.log_test("Monitoring Data Submission", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Monitoring Data Submission", False, f"Error: {str(e)}")
            return False
    
    def test_agent_build(self):
        """Test agent build process"""
        try:
            # Check if we're in the agent directory
            if not os.path.exists("EmployeeMonitoringAgent.csproj"):
                self.log_test("Agent Build", False, "Not in agent directory")
                return False
            
            # Try to build the agent
            result = subprocess.run(["dotnet", "build", "--configuration", "Release"], 
                                  capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                self.log_test("Agent Build", True, "Agent built successfully")
                return True
            else:
                self.log_test("Agent Build", False, f"Build failed: {result.stderr}")
                return False
        except Exception as e:
            self.log_test("Agent Build", False, f"Error: {str(e)}")
            return False
    
    def test_agent_execution(self):
        """Test agent execution (if built)"""
        try:
            if not os.path.exists("bin/Release/net6.0/EmployeeMonitoringAgent.exe"):
                self.log_test("Agent Execution", False, "Agent executable not found")
                return False
            
            # Start agent in background
            process = subprocess.Popen([
                "bin/Release/net6.0/EmployeeMonitoringAgent.exe"
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Wait a bit for agent to start
            time.sleep(5)
            
            # Check if process is still running
            if process.poll() is None:
                self.log_test("Agent Execution", True, "Agent started successfully")
                
                # Stop the agent
                process.terminate()
                process.wait(timeout=5)
                return True
            else:
                self.log_test("Agent Execution", False, "Agent process terminated unexpectedly")
                return False
        except Exception as e:
            self.log_test("Agent Execution", False, f"Error: {str(e)}")
            return False
    
    def test_frontend_agent_management(self):
        """Test frontend agent management features"""
        try:
            # Test agent download page
            response = requests.get(f"{self.server_url}/agent-download.html")
            if response.status_code == 200:
                self.log_test("Frontend Agent Download Page", True, "Page accessible")
            else:
                self.log_test("Frontend Agent Download Page", False, f"Status: {response.status_code}")
            
            # Test main dashboard
            response = requests.get(f"{self.server_url}/")
            if response.status_code == 200:
                self.log_test("Frontend Dashboard", True, "Dashboard accessible")
            else:
                self.log_test("Frontend Dashboard", False, f"Status: {response.status_code}")
            
            return True
        except Exception as e:
            self.log_test("Frontend Agent Management", False, f"Error: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run all tests"""
        print("=" * 60)
        print("Employee Monitoring Agent Workflow Test")
        print("=" * 60)
        print(f"Testing against server: {self.server_url}")
        print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        # Run tests
        tests = [
            self.test_server_connectivity,
            self.test_agent_download_endpoints,
            self.test_agent_registration,
            self.test_monitoring_data_endpoint,
            self.test_agent_build,
            self.test_agent_execution,
            self.test_frontend_agent_management
        ]
        
        passed = 0
        total = len(tests)
        
        for test in tests:
            try:
                if test():
                    passed += 1
            except Exception as e:
                print(f"Test {test.__name__} failed with exception: {e}")
            time.sleep(1)  # Brief pause between tests
        
        # Print summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if passed == total:
            print("\n🎉 All tests passed! The agent workflow is working correctly.")
        else:
            print(f"\n⚠️  {total - passed} test(s) failed. Please check the issues above.")
        
        print("=" * 60)
        
        return passed == total

def main():
    """Main function"""
    server_url = "http://localhost:8000"
    
    # Check if server URL is provided as argument
    if len(sys.argv) > 1:
        server_url = sys.argv[1]
    
    # Create tester and run tests
    tester = AgentWorkflowTester(server_url)
    success = tester.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
