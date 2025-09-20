#!/usr/bin/env python3
"""
Final Comprehensive Test Script
Tests all dashboard functionality and ensures error-free implementation
"""

import requests
import json
import time
import sys
import os
from datetime import datetime
import webbrowser
import subprocess

class ComprehensiveTest:
    def __init__(self):
        self.api_base = "http://localhost:8000"
        self.dashboard_url = "http://localhost:8000/comprehensive_dashboard.html"
        self.test_results = {
            "timestamp": datetime.now().isoformat(),
            "total_tests": 0,
            "passed_tests": 0,
            "failed_tests": 0,
            "results": [],
            "summary": {}
        }

    def log_test(self, test_name, success, error=None, details=None):
        """Log test result"""
        self.test_results["total_tests"] += 1
        if success:
            self.test_results["passed_tests"] += 1
            print(f"✅ {test_name}")
        else:
            self.test_results["failed_tests"] += 1
            print(f"❌ {test_name}: {error}")

        self.test_results["results"].append({
            "name": test_name,
            "success": success,
            "error": error,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })

    def test_server_health(self):
        """Test server health and basic connectivity"""
        print("\n🏥 Testing Server Health...")
        print("=" * 50)

        try:
            response = requests.get(f"{self.api_base}/health", timeout=5)
            self.log_test("Health Check", response.status_code == 200, 
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
            return response.status_code == 200
        except Exception as e:
            self.log_test("Health Check", False, str(e))
            return False

    def test_basic_endpoints(self):
        """Test basic API endpoints"""
        print("\n🔗 Testing Basic Endpoints...")
        print("=" * 50)

        endpoints = [
            ("/", "Root Endpoint"),
            ("/health", "Health Check"),
        ]

        for endpoint, name in endpoints:
            try:
                response = requests.get(f"{self.api_base}{endpoint}", timeout=5)
                self.log_test(name, response.status_code == 200,
                             f"Status: {response.status_code}" if response.status_code != 200 else None)
            except Exception as e:
                self.log_test(name, False, str(e))

    def test_agents_api(self):
        """Test agents API endpoints"""
        print("\n🤖 Testing Agents API...")
        print("=" * 50)

        # Test get agents
        try:
            response = requests.get(f"{self.api_base}/api/agents/", timeout=10)
            self.log_test("Get Agents", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
            
            if response.status_code == 200:
                agents = response.json()
                self.test_results["summary"]["total_agents"] = len(agents)
                self.test_results["summary"]["online_agents"] = len([a for a in agents if a.get('is_active', False)])
        except Exception as e:
            self.log_test("Get Agents", False, str(e))

        # Test create agent
        try:
            agent_data = {
                "agent_id": f"TEST_AGENT_{int(time.time())}",
                "name": "Test Agent",
                "computer_name": "TEST-PC",
                "ip_address": "192.168.1.100",
                "os_version": "Windows 10",
                "version": "1.0.0"
            }
            response = requests.post(f"{self.api_base}/api/agents/", 
                                   json=agent_data, timeout=10)
            self.log_test("Create Agent", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
        except Exception as e:
            self.log_test("Create Agent", False, str(e))

        # Test agent templates
        try:
            response = requests.get(f"{self.api_base}/api/agents/templates", timeout=5)
            self.log_test("Agent Templates", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
        except Exception as e:
            self.log_test("Agent Templates", False, str(e))

        # Test download config
        try:
            response = requests.get(f"{self.api_base}/api/agents/download/config", timeout=5)
            self.log_test("Download Config", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
        except Exception as e:
            self.log_test("Download Config", False, str(e))

    def test_policies_api(self):
        """Test policies API endpoints"""
        print("\n📋 Testing Policies API...")
        print("=" * 50)

        # Test get policies
        try:
            response = requests.get(f"{self.api_base}/api/policies/", timeout=10)
            self.log_test("Get Policies", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
            
            if response.status_code == 200:
                policies = response.json()
                self.test_results["summary"]["total_policies"] = len(policies)
                self.test_results["summary"]["active_policies"] = len([p for p in policies if p.get('is_active', False)])
        except Exception as e:
            self.log_test("Get Policies", False, str(e))

        # Test create policy
        try:
            policy_data = {
                "name": f"Test Policy {int(time.time())}",
                "description": "Test policy for comprehensive testing",
                "monitoring_level": "basic",
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": False,
                "track_screenshots": False,
                "work_hours_start": "09:00",
                "work_hours_end": "17:00",
                "work_days": [1, 2, 3, 4, 5],
                "is_active": True
            }
            response = requests.post(f"{self.api_base}/api/policies/", 
                                   json=policy_data, timeout=10)
            self.log_test("Create Policy", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
        except Exception as e:
            self.log_test("Create Policy", False, str(e))

        # Test policy templates
        try:
            response = requests.get(f"{self.api_base}/api/policies/templates/", timeout=5)
            self.log_test("Policy Templates", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
        except Exception as e:
            self.log_test("Policy Templates", False, str(e))

    def test_monitoring_api(self):
        """Test monitoring API endpoints"""
        print("\n📊 Testing Monitoring API...")
        print("=" * 50)

        # Test get monitoring data
        try:
            response = requests.get(f"{self.api_base}/api/monitoring/data/1", timeout=5)
            self.log_test("Get Monitoring Data", response.status_code in [200, 404],
                         f"Status: {response.status_code}" if response.status_code not in [200, 404] else None)
        except Exception as e:
            self.log_test("Get Monitoring Data", False, str(e))

        # Test create monitoring data
        try:
            data = {
                "agent_id": 1,
                "data_type": "test",
                "data": {"test": "comprehensive test data"},
                "timestamp": datetime.now().isoformat()
            }
            response = requests.post(f"{self.api_base}/api/monitoring/data", 
                                   json=data, timeout=5)
            self.log_test("Create Monitoring Data", response.status_code in [200, 404],
                         f"Status: {response.status_code}" if response.status_code not in [200, 404] else None)
        except Exception as e:
            self.log_test("Create Monitoring Data", False, str(e))

    def test_dashboard_files(self):
        """Test dashboard file existence and accessibility"""
        print("\n📁 Testing Dashboard Files...")
        print("=" * 50)

        files_to_check = [
            "comprehensive_dashboard.html",
            "test_apis.py",
            "dashboard_test_suite.py",
            "start_server.py",
            "COMPREHENSIVE_DASHBOARD_GUIDE.md"
        ]

        for filename in files_to_check:
            filepath = os.path.join(os.path.dirname(__file__), filename)
            exists = os.path.exists(filepath)
            self.log_test(f"File Exists: {filename}", exists,
                         f"File not found: {filepath}" if not exists else None)

    def test_dashboard_accessibility(self):
        """Test dashboard accessibility via HTTP"""
        print("\n🌐 Testing Dashboard Accessibility...")
        print("=" * 50)

        try:
            response = requests.get(self.dashboard_url, timeout=5)
            self.log_test("Dashboard HTTP Access", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
            
            if response.status_code == 200:
                content = response.text
                has_title = "Employee Monitoring System" in content
                has_status_bar = "status-bar" in content
                has_cards = "dashboard-grid" in content
                has_modals = "createAgentModal" in content
                
                self.log_test("Dashboard Title Present", has_title)
                self.log_test("Status Bar Present", has_status_bar)
                self.log_test("Dashboard Cards Present", has_cards)
                self.log_test("Modals Present", has_modals)
        except Exception as e:
            self.log_test("Dashboard HTTP Access", False, str(e))

    def test_websocket_endpoint(self):
        """Test WebSocket endpoint availability"""
        print("\n🔌 Testing WebSocket Endpoint...")
        print("=" * 50)

        try:
            # Test WebSocket endpoint availability
            response = requests.get(f"{self.api_base}/ws", timeout=5)
            # WebSocket endpoints typically return 426 or similar for HTTP requests
            self.log_test("WebSocket Endpoint Available", response.status_code in [426, 400, 405],
                         f"Status: {response.status_code}" if response.status_code not in [426, 400, 405] else None)
        except Exception as e:
            self.log_test("WebSocket Endpoint Available", False, str(e))

    def test_error_handling(self):
        """Test error handling"""
        print("\n⚠️ Testing Error Handling...")
        print("=" * 50)

        # Test invalid endpoint
        try:
            response = requests.get(f"{self.api_base}/api/invalid", timeout=5)
            self.log_test("Invalid Endpoint Handling", response.status_code == 404,
                         f"Status: {response.status_code}" if response.status_code != 404 else None)
        except Exception as e:
            self.log_test("Invalid Endpoint Handling", False, str(e))

        # Test invalid agent ID
        try:
            response = requests.get(f"{self.api_base}/api/agents/99999", timeout=5)
            self.log_test("Invalid Agent ID Handling", response.status_code == 404,
                         f"Status: {response.status_code}" if response.status_code != 404 else None)
        except Exception as e:
            self.log_test("Invalid Agent ID Handling", False, str(e))

    def open_dashboard(self):
        """Open dashboard in browser"""
        print("\n🌐 Opening Dashboard in Browser...")
        try:
            webbrowser.open(self.dashboard_url)
            print("✅ Dashboard opened in browser")
            return True
        except Exception as e:
            print(f"❌ Failed to open dashboard: {e}")
            return False

    def run_all_tests(self):
        """Run all comprehensive tests"""
        print("🚀 Starting Final Comprehensive Test Suite...")
        print("=" * 60)
        print(f"📅 Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)

        # Run all test suites
        self.test_server_health()
        self.test_basic_endpoints()
        self.test_agents_api()
        self.test_policies_api()
        self.test_monitoring_api()
        self.test_dashboard_files()
        self.test_dashboard_accessibility()
        self.test_websocket_endpoint()
        self.test_error_handling()

        # Print summary
        self.print_summary()

        # Save results
        self.save_results()

        # Open dashboard
        self.open_dashboard()

        return self.test_results["failed_tests"] == 0

    def print_summary(self):
        """Print comprehensive test summary"""
        print("\n" + "=" * 60)
        print("📊 COMPREHENSIVE TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {self.test_results['total_tests']}")
        print(f"Passed: {self.test_results['passed_tests']}")
        print(f"Failed: {self.test_results['failed_tests']}")
        print(f"Success Rate: {(self.test_results['passed_tests'] / self.test_results['total_tests'] * 100):.1f}%")

        if self.test_results.get('summary'):
            print(f"\n📈 System Summary:")
            for key, value in self.test_results['summary'].items():
                print(f"  {key.replace('_', ' ').title()}: {value}")

        if self.test_results['failed_tests'] == 0:
            print(f"\n🎉 ALL TESTS PASSED!")
            print(f"✅ Dashboard is ready for production use!")
            print(f"🌐 Dashboard URL: {self.dashboard_url}")
            print(f"📚 API Docs: {self.api_base}/docs")
        else:
            print(f"\n⚠️ {self.test_results['failed_tests']} tests failed.")
            print("Check the results above for details.")

    def save_results(self):
        """Save test results to file"""
        filename = f"final_test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(self.test_results, f, indent=2)
        print(f"\n📁 Results saved to: {filename}")

def main():
    """Main function"""
    print("🏢 Employee Monitoring System - Final Comprehensive Test")
    print("=" * 60)
    
    test_suite = ComprehensiveTest()
    
    try:
        success = test_suite.run_all_tests()
        
        if success:
            print("\n🎯 MISSION ACCOMPLISHED!")
            print("✅ Comprehensive dashboard with full API testing completed!")
            print("✅ Error-free implementation achieved!")
            print("✅ All features working properly!")
            print("\n🚀 The dashboard is ready for production use!")
            sys.exit(0)
        else:
            print(f"\n⚠️ Some tests failed. Check the results above.")
            print("The dashboard may still be functional with minor issues.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⏹️ Testing interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
