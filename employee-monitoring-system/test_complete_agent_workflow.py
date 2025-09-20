#!/usr/bin/env python3
"""
Complete test script for the agent generation and management system
"""

import requests
import json
import time
import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:8000"
USERNAME = "admin"
PASSWORD = "admin123"

class CompleteAgentWorkflowTester:
    def __init__(self):
        self.session = requests.Session()
        self.token = None
        self.base_url = BASE_URL
        self.test_results = []
        self.generated_agent_id = None
    
    def log_test(self, test_name: str, success: bool, message: str = ""):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "timestamp": datetime.now().isoformat()
        })
        return success
    
    def login(self):
        """Test login functionality"""
        print("\n🔐 Testing Authentication...")
        
        login_data = {
            "username": USERNAME,
            "password": PASSWORD
        }
        
        try:
            response = self.session.post(f"{self.base_url}/api/auth/login", data=login_data)
            if response.status_code == 200:
                data = response.json()
                self.token = data["access_token"]
                self.session.headers.update({"Authorization": f"Bearer {self.token}"})
                return self.log_test("Login", True, "Authentication successful")
            else:
                return self.log_test("Login", False, f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            return self.log_test("Login", False, str(e))
    
    def test_agent_templates(self):
        """Test agent templates endpoint"""
        print("\n📋 Testing Agent Templates...")
        
        try:
            response = self.session.get(f"{self.base_url}/api/agents/templates")
            if response.status_code == 200:
                data = response.json()
                templates = data.get("templates", [])
                return self.log_test("Agent Templates", True, f"Found {len(templates)} templates")
            else:
                return self.log_test("Agent Templates", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.log_test("Agent Templates", False, str(e))
    
    def test_agent_generation(self):
        """Test agent generation"""
        print("\n🚀 Testing Agent Generation...")
        
        generation_data = {
            "server_url": "http://localhost:8000",
            "agent_name": "TestWorkflowAgent",
            "computer_name": "TestWorkflowComputer",
            "version": "1.0.0",
            "capabilities": {
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": False,
                "track_screenshots": False,
                "track_file_access": False
            },
            "include_installer": True,
            "include_config": True
        }
        
        try:
            response = self.session.post(f"{self.base_url}/api/agents/generate", json=generation_data)
            if response.status_code == 200:
                result = response.json()
                if result.get("success"):
                    self.generated_agent_id = result.get("agent_id")
                    files = result.get("generated_files", [])
                    return self.log_test("Agent Generation", True, f"Generated agent {self.generated_agent_id} with {len(files)} files")
                else:
                    return self.log_test("Agent Generation", False, result.get("error", "Unknown error"))
            else:
                return self.log_test("Agent Generation", False, f"HTTP {response.status_code}: {response.text}")
        except Exception as e:
            return self.log_test("Agent Generation", False, str(e))
    
    def test_agent_downloads(self):
        """Test downloading agent files"""
        print("\n📥 Testing Agent Downloads...")
        
        if not self.generated_agent_id:
            return self.log_test("Agent Downloads", False, "No agent ID available")
        
        file_types = ["executable", "config", "installer.bat", "installer.ps1"]
        download_success = True
        
        for file_type in file_types:
            try:
                response = self.session.get(f"{self.base_url}/api/agents/download/{self.generated_agent_id}/{file_type}")
                if response.status_code == 200:
                    self.log_test(f"Download {file_type}", True, f"{len(response.content)} bytes")
                else:
                    self.log_test(f"Download {file_type}", False, f"HTTP {response.status_code}")
                    download_success = False
            except Exception as e:
                self.log_test(f"Download {file_type}", False, str(e))
                download_success = False
        
        return download_success
    
    def test_agent_management(self):
        """Test agent management features"""
        print("\n🔧 Testing Agent Management...")
        
        if not self.generated_agent_id:
            return self.log_test("Agent Management", False, "No agent ID available")
        
        # Test statistics
        try:
            response = self.session.get(f"{self.base_url}/api/agents/management/statistics")
            if response.status_code == 200:
                stats = response.json()
                self.log_test("Management Statistics", True, f"Total agents: {stats.get('total_agents', 0)}")
            else:
                self.log_test("Management Statistics", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Management Statistics", False, str(e))
        
        # Test agent metadata
        try:
            response = self.session.get(f"{self.base_url}/api/agents/management/{self.generated_agent_id}/metadata")
            if response.status_code == 200:
                metadata = response.json()
                self.log_test("Agent Metadata", True, f"Agent {metadata.get('agent_id')} metadata retrieved")
            else:
                self.log_test("Agent Metadata", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Agent Metadata", False, str(e))
        
        # Test agent health
        try:
            response = self.session.get(f"{self.base_url}/api/agents/management/{self.generated_agent_id}/health")
            if response.status_code == 200:
                health = response.json()
                self.log_test("Agent Health", True, f"Status: {health.get('status')}")
            else:
                self.log_test("Agent Health", False, f"HTTP {response.status_code}")
        except Exception as e:
            self.log_test("Agent Health", False, str(e))
        
        return True
    
    def test_agents_list(self):
        """Test agents list endpoint"""
        print("\n📊 Testing Agents List...")
        
        try:
            response = self.session.get(f"{self.base_url}/api/agents")
            if response.status_code == 200:
                agents = response.json()
                return self.log_test("Agents List", True, f"Retrieved {len(agents)} agents")
            else:
                return self.log_test("Agents List", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.log_test("Agents List", False, str(e))
    
    def test_agent_compilation(self):
        """Test if .NET SDK is available for compilation"""
        print("\n🔨 Testing .NET Compilation...")
        
        try:
            result = subprocess.run(["dotnet", "--version"], capture_output=True, text=True, timeout=10)
            if result.returncode == 0:
                version = result.stdout.strip()
                return self.log_test(".NET SDK", True, f"Version {version} available")
            else:
                return self.log_test(".NET SDK", False, "dotnet command failed")
        except subprocess.TimeoutExpired:
            return self.log_test(".NET SDK", False, "dotnet command timed out")
        except FileNotFoundError:
            return self.log_test(".NET SDK", False, ".NET SDK not found - compilation will be skipped")
        except Exception as e:
            return self.log_test(".NET SDK", False, str(e))
    
    def test_file_generation(self):
        """Test if agent files were actually generated"""
        print("\n📁 Testing File Generation...")
        
        if not self.generated_agent_id:
            return self.log_test("File Generation", False, "No agent ID available")
        
        try:
            # Check if generated_agents directory exists
            agents_dir = Path("generated_agents")
            if not agents_dir.exists():
                return self.log_test("File Generation", False, "Generated agents directory not found")
            
            agent_dir = agents_dir / self.generated_agent_id
            if not agent_dir.exists():
                return self.log_test("File Generation", False, f"Agent directory {agent_dir} not found")
            
            # Check for expected files
            expected_files = [
                "EmployeeMonitoringAgent.exe",
                "appsettings.json",
                "install-agent.bat",
                "install-agent.ps1"
            ]
            
            found_files = []
            missing_files = []
            
            for filename in expected_files:
                file_path = agent_dir / filename
                if file_path.exists():
                    found_files.append(filename)
                else:
                    missing_files.append(filename)
            
            if missing_files:
                return self.log_test("File Generation", False, f"Missing files: {', '.join(missing_files)}")
            else:
                return self.log_test("File Generation", True, f"All {len(found_files)} files generated successfully")
                
        except Exception as e:
            return self.log_test("File Generation", False, str(e))
    
    def test_cleanup(self):
        """Test cleanup functionality"""
        print("\n🧹 Testing Cleanup...")
        
        if not self.generated_agent_id:
            return self.log_test("Cleanup", False, "No agent ID available")
        
        try:
            # Test cleanup endpoint
            response = self.session.post(f"{self.base_url}/api/agents/management/cleanup", params={"days_old": 0})
            if response.status_code == 200:
                result = response.json()
                return self.log_test("Cleanup", True, result.get("message", "Cleanup completed"))
            else:
                return self.log_test("Cleanup", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.log_test("Cleanup", False, str(e))
    
    def generate_test_report(self):
        """Generate a comprehensive test report"""
        print("\n" + "="*60)
        print("📋 COMPLETE AGENT WORKFLOW TEST REPORT")
        print("="*60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests} ✅")
        print(f"Failed: {failed_tests} ❌")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        print("\n📝 Detailed Results:")
        for result in self.test_results:
            status = "✅" if result["success"] else "❌"
            print(f"  {status} {result['test']}: {result['message']}")
        
        print(f"\n🕒 Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Save report to file
        report_file = Path("agent_workflow_test_report.json")
        with open(report_file, "w") as f:
            json.dump({
                "summary": {
                    "total_tests": total_tests,
                    "passed_tests": passed_tests,
                    "failed_tests": failed_tests,
                    "success_rate": (passed_tests/total_tests)*100
                },
                "results": self.test_results,
                "timestamp": datetime.now().isoformat()
            }, f, indent=2)
        
        print(f"📄 Detailed report saved to: {report_file}")
        
        return passed_tests == total_tests
    
    def run_complete_test_suite(self):
        """Run the complete test suite"""
        print("🧪 Starting Complete Agent Workflow Test Suite")
        print("="*60)
        
        # Run all tests
        tests = [
            self.login,
            self.test_agent_templates,
            self.test_agent_compilation,
            self.test_agent_generation,
            self.test_file_generation,
            self.test_agent_downloads,
            self.test_agent_management,
            self.test_agents_list,
            self.test_cleanup
        ]
        
        for test in tests:
            try:
                test()
            except Exception as e:
                self.log_test(test.__name__, False, f"Test error: {str(e)}")
        
        # Generate report
        success = self.generate_test_report()
        
        return success

def main():
    """Main test function"""
    print("🚀 Employee Monitoring System - Complete Agent Workflow Tester")
    print("="*60)
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/docs", timeout=5)
        if response.status_code != 200:
            print("❌ Server is not running or not accessible")
            print(f"   Please start the server at {BASE_URL}")
            sys.exit(1)
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to server")
        print(f"   Please start the server at {BASE_URL}")
        sys.exit(1)
    
    # Run tests
    tester = CompleteAgentWorkflowTester()
    
    try:
        success = tester.run_complete_test_suite()
        if success:
            print("\n🎉 All tests passed! The agent generation system is working correctly.")
            sys.exit(0)
        else:
            print("\n⚠️ Some tests failed. Please check the report above for details.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n⏹️ Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Test suite error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
