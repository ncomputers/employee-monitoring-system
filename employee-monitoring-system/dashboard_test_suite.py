#!/usr/bin/env python3
"""
Comprehensive Dashboard Test Suite
Tests all dashboard functionality, API integrations, and user interactions
"""

import requests
import json
import time
import sys
import subprocess
import threading
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

class DashboardTestSuite:
    def __init__(self):
        self.api_base = "http://localhost:8000"
        self.dashboard_url = "http://localhost:8000/comprehensive_dashboard.html"
        self.test_results = {
            "timestamp": datetime.now().isoformat(),
            "total_tests": 0,
            "passed_tests": 0,
            "failed_tests": 0,
            "api_tests": [],
            "ui_tests": [],
            "integration_tests": [],
            "errors": []
        }
        self.driver = None
        self.server_process = None

    def log_test(self, test_name, success, error=None, test_type="api"):
        """Log test result"""
        self.test_results["total_tests"] += 1
        if success:
            self.test_results["passed_tests"] += 1
            print(f"✅ {test_name}")
        else:
            self.test_results["failed_tests"] += 1
            print(f"❌ {test_name}: {error}")
            self.test_results["errors"].append(f"{test_name}: {error}")

        # Add to appropriate test list
        test_result = {
            "name": test_name,
            "success": success,
            "error": error,
            "timestamp": datetime.now().isoformat()
        }
        
        if test_type == "api":
            self.test_results["api_tests"].append(test_result)
        elif test_type == "ui":
            self.test_results["ui_tests"].append(test_result)
        elif test_type == "integration":
            self.test_results["integration_tests"].append(test_result)

    def start_server(self):
        """Start the backend server"""
        try:
            print("🚀 Starting backend server...")
            self.server_process = subprocess.Popen(
                ["python", "main.py"],
                cwd="backend",
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Wait for server to start
            for i in range(30):
                try:
                    response = requests.get(f"{self.api_base}/health", timeout=2)
                    if response.status_code == 200:
                        print("✅ Server started successfully")
                        return True
                except:
                    time.sleep(1)
            
            print("❌ Server failed to start within 30 seconds")
            return False
        except Exception as e:
            print(f"❌ Error starting server: {e}")
            return False

    def stop_server(self):
        """Stop the backend server"""
        if self.server_process:
            self.server_process.terminate()
            self.server_process.wait()
            print("🛑 Server stopped")

    def setup_selenium(self):
        """Setup Selenium WebDriver"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.implicitly_wait(10)
            print("✅ Selenium WebDriver initialized")
            return True
        except Exception as e:
            print(f"❌ Error setting up Selenium: {e}")
            return False

    def teardown_selenium(self):
        """Cleanup Selenium WebDriver"""
        if self.driver:
            self.driver.quit()
            print("🛑 Selenium WebDriver closed")

    def test_api_endpoints(self):
        """Test all API endpoints"""
        print("\n📡 Testing API Endpoints...")
        print("=" * 50)

        # Health check
        try:
            response = requests.get(f"{self.api_base}/health", timeout=10)
            self.log_test("Health Check", response.status_code == 200, 
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
        except Exception as e:
            self.log_test("Health Check", False, str(e))

        # Root endpoint
        try:
            response = requests.get(f"{self.api_base}/", timeout=10)
            self.log_test("Root Endpoint", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
        except Exception as e:
            self.log_test("Root Endpoint", False, str(e))

        # Agents endpoints
        try:
            response = requests.get(f"{self.api_base}/api/agents/", timeout=10)
            self.log_test("Get Agents", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
        except Exception as e:
            self.log_test("Get Agents", False, str(e))

        # Create agent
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

        # Policies endpoints
        try:
            response = requests.get(f"{self.api_base}/api/policies/", timeout=10)
            self.log_test("Get Policies", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
        except Exception as e:
            self.log_test("Get Policies", False, str(e))

        # Create policy
        try:
            policy_data = {
                "name": f"Test Policy {int(time.time())}",
                "description": "Test policy",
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

        # Monitoring endpoints
        try:
            response = requests.get(f"{self.api_base}/api/monitoring/data/1", timeout=10)
            self.log_test("Get Monitoring Data", response.status_code in [200, 404],
                         f"Status: {response.status_code}" if response.status_code not in [200, 404] else None)
        except Exception as e:
            self.log_test("Get Monitoring Data", False, str(e))

        # Agent templates
        try:
            response = requests.get(f"{self.api_base}/api/agents/templates", timeout=10)
            self.log_test("Get Agent Templates", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
        except Exception as e:
            self.log_test("Get Agent Templates", False, str(e))

        # Policy templates
        try:
            response = requests.get(f"{self.api_base}/api/policies/templates/", timeout=10)
            self.log_test("Get Policy Templates", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
        except Exception as e:
            self.log_test("Get Policy Templates", False, str(e))

        # Download config
        try:
            response = requests.get(f"{self.api_base}/api/agents/download/config", timeout=10)
            self.log_test("Download Agent Config", response.status_code == 200,
                         f"Status: {response.status_code}" if response.status_code != 200 else None)
        except Exception as e:
            self.log_test("Download Agent Config", False, str(e))

    def test_dashboard_ui(self):
        """Test dashboard UI functionality"""
        print("\n🖥️ Testing Dashboard UI...")
        print("=" * 50)

        if not self.driver:
            print("❌ Selenium WebDriver not initialized")
            return

        try:
            # Load dashboard
            self.driver.get(self.dashboard_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            self.log_test("Dashboard Loads", True, test_type="ui")
        except Exception as e:
            self.log_test("Dashboard Loads", False, str(e), test_type="ui")

        try:
            # Check header
            header = self.driver.find_element(By.TAG_NAME, "h1")
            self.log_test("Header Present", "Employee Monitoring System" in header.text, test_type="ui")
        except Exception as e:
            self.log_test("Header Present", False, str(e), test_type="ui")

        try:
            # Check status bar
            status_items = self.driver.find_elements(By.CLASS_NAME, "status-item")
            self.log_test("Status Bar Present", len(status_items) >= 4, test_type="ui")
        except Exception as e:
            self.log_test("Status Bar Present", False, str(e), test_type="ui")

        try:
            # Check cards
            cards = self.driver.find_elements(By.CLASS_NAME, "card")
            self.log_test("Dashboard Cards Present", len(cards) >= 4, test_type="ui")
        except Exception as e:
            self.log_test("Dashboard Cards Present", False, str(e), test_type="ui")

        try:
            # Test create agent button
            create_agent_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Add Agent')]")
            create_agent_btn.click()
            
            # Check if modal opens
            modal = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.ID, "createAgentModal"))
            )
            self.log_test("Create Agent Modal Opens", modal.is_displayed(), test_type="ui")
            
            # Close modal
            close_btn = self.driver.find_element(By.CLASS_NAME, "close")
            close_btn.click()
        except Exception as e:
            self.log_test("Create Agent Modal Opens", False, str(e), test_type="ui")

        try:
            # Test create policy button
            create_policy_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Add Policy')]")
            create_policy_btn.click()
            
            # Check if modal opens
            modal = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.ID, "createPolicyModal"))
            )
            self.log_test("Create Policy Modal Opens", modal.is_displayed(), test_type="ui")
            
            # Close modal
            close_btn = self.driver.find_element(By.CLASS_NAME, "close")
            close_btn.click()
        except Exception as e:
            self.log_test("Create Policy Modal Opens", False, str(e), test_type="ui")

        try:
            # Test refresh buttons
            refresh_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Refresh')]")
            self.log_test("Refresh Buttons Present", len(refresh_buttons) >= 3, test_type="ui")
        except Exception as e:
            self.log_test("Refresh Buttons Present", False, str(e), test_type="ui")

    def test_api_integration(self):
        """Test API integration from dashboard"""
        print("\n🔗 Testing API Integration...")
        print("=" * 50)

        if not self.driver:
            print("❌ Selenium WebDriver not initialized")
            return

        try:
            # Load dashboard
            self.driver.get(self.dashboard_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # Wait for data to load
            time.sleep(3)

            # Check if agents are loaded
            agents_list = self.driver.find_element(By.ID, "agentsList")
            has_agents = "Loading agents" not in agents_list.text and "Failed to load" not in agents_list.text
            self.log_test("Agents Data Loaded", has_agents, test_type="integration")

            # Check if policies are loaded
            policies_list = self.driver.find_element(By.ID, "policiesList")
            has_policies = "Loading policies" not in policies_list.text and "Failed to load" not in policies_list.text
            self.log_test("Policies Data Loaded", has_policies, test_type="integration")

            # Check if monitoring data is loaded
            monitoring_data = self.driver.find_element(By.ID, "monitoringData")
            has_monitoring = "Loading monitoring data" not in monitoring_data.text and "Failed to load" not in monitoring_data.text
            self.log_test("Monitoring Data Loaded", has_monitoring, test_type="integration")

            # Check if system health is loaded
            system_health = self.driver.find_element(By.ID, "systemHealthInfo")
            has_health = "Checking system health" not in system_health.text and "Failed to check" not in system_health.text
            self.log_test("System Health Loaded", has_health, test_type="integration")

        except Exception as e:
            self.log_test("API Integration Test", False, str(e), test_type="integration")

    def test_form_submissions(self):
        """Test form submissions"""
        print("\n📝 Testing Form Submissions...")
        print("=" * 50)

        if not self.driver:
            print("❌ Selenium WebDriver not initialized")
            return

        try:
            # Test agent creation form
            self.driver.get(self.dashboard_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # Open create agent modal
            create_agent_btn = self.driver.find_element(By.XPATH, "//button[contains(text(), 'Add Agent')]")
            create_agent_btn.click()

            # Fill form
            agent_name = self.driver.find_element(By.ID, "agentName")
            agent_name.send_keys("Test Agent Form")

            computer_name = self.driver.find_element(By.ID, "computerName")
            computer_name.send_keys("TEST-PC-FORM")

            ip_address = self.driver.find_element(By.ID, "ipAddress")
            ip_address.send_keys("192.168.1.200")

            os_version = self.driver.find_element(By.ID, "osVersion")
            os_version.send_keys("Windows 10")

            # Submit form
            submit_btn = self.driver.find_element(By.XPATH, "//button[@type='submit']")
            submit_btn.click()

            # Wait for response
            time.sleep(2)

            # Check for success message
            success_elements = self.driver.find_elements(By.CLASS_NAME, "success")
            has_success = len(success_elements) > 0
            self.log_test("Agent Form Submission", has_success, test_type="integration")

        except Exception as e:
            self.log_test("Agent Form Submission", False, str(e), test_type="integration")

    def test_websocket_connection(self):
        """Test WebSocket connection"""
        print("\n🔌 Testing WebSocket Connection...")
        print("=" * 50)

        if not self.driver:
            print("❌ Selenium WebDriver not initialized")
            return

        try:
            # Load dashboard
            self.driver.get(self.dashboard_url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # Check WebSocket status indicator
            ws_status = self.driver.find_element(By.ID, "websocketStatus")
            time.sleep(3)  # Wait for WebSocket connection attempt

            # Check if WebSocket connected
            is_connected = "Connected" in ws_status.text or "🟢" in ws_status.text
            self.log_test("WebSocket Connection", is_connected, test_type="integration")

        except Exception as e:
            self.log_test("WebSocket Connection", False, str(e), test_type="integration")

    def test_error_handling(self):
        """Test error handling"""
        print("\n⚠️ Testing Error Handling...")
        print("=" * 50)

        # Test invalid API endpoint
        try:
            response = requests.get(f"{self.api_base}/api/invalid", timeout=5)
            self.log_test("Invalid Endpoint Handling", response.status_code == 404, test_type="api")
        except Exception as e:
            self.log_test("Invalid Endpoint Handling", False, str(e), test_type="api")

        # Test invalid agent ID
        try:
            response = requests.get(f"{self.api_base}/api/agents/99999", timeout=5)
            self.log_test("Invalid Agent ID Handling", response.status_code == 404, test_type="api")
        except Exception as e:
            self.log_test("Invalid Agent ID Handling", False, str(e), test_type="api")

    def run_all_tests(self):
        """Run all tests"""
        print("🚀 Starting Comprehensive Dashboard Test Suite...")
        print("=" * 60)

        # Start server
        if not self.start_server():
            print("❌ Cannot run tests without server")
            return False

        try:
            # Setup Selenium
            self.setup_selenium()

            # Run all test suites
            self.test_api_endpoints()
            self.test_dashboard_ui()
            self.test_api_integration()
            self.test_form_submissions()
            self.test_websocket_connection()
            self.test_error_handling()

            # Print summary
            self.print_summary()

            # Save results
            self.save_results()

            return self.test_results["failed_tests"] == 0

        finally:
            # Cleanup
            self.teardown_selenium()
            self.stop_server()

    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {self.test_results['total_tests']}")
        print(f"Passed: {self.test_results['passed_tests']}")
        print(f"Failed: {self.test_results['failed_tests']}")
        print(f"Success Rate: {(self.test_results['passed_tests'] / self.test_results['total_tests'] * 100):.1f}%")

        print(f"\n📡 API Tests: {len(self.test_results['api_tests'])}")
        print(f"🖥️ UI Tests: {len(self.test_results['ui_tests'])}")
        print(f"🔗 Integration Tests: {len(self.test_results['integration_tests'])}")

        if self.test_results['errors']:
            print(f"\n❌ Errors:")
            for error in self.test_results['errors']:
                print(f"  - {error}")

    def save_results(self):
        """Save test results to file"""
        filename = f"dashboard_test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(self.test_results, f, indent=2)
        print(f"\n📁 Results saved to: {filename}")

def main():
    """Main function"""
    test_suite = DashboardTestSuite()
    
    try:
        success = test_suite.run_all_tests()
        if success:
            print("\n🎉 All tests passed! Dashboard is ready for production.")
            sys.exit(0)
        else:
            print(f"\n⚠️ {test_suite.test_results['failed_tests']} tests failed. Check the results above.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⏹️ Testing interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
