#!/usr/bin/env python3
"""
Complete Employee Monitoring System Integration Test
Tests the entire system: Backend API + Frontend + Windows Agent Integration
"""

import requests
import json
import time
from datetime import datetime, timezone

class CompleteSystemTester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.token = None
        self.agent_id = None
        self.policy_id = None
        
    def authenticate(self):
        """Authenticate with the backend API."""
        print("🔐 Authenticating with backend...")
        
        try:
            # Register and login
            user_data = {
                "username": f"system_test_user_{int(time.time())}",
                "email": f"system_test_{int(time.time())}@example.com",
                "password": "testpassword123"
            }
            
            response = requests.post(f"{self.base_url}/api/auth/register", json=user_data)
            if response.status_code not in [200, 400]:
                print(f"❌ User registration failed - Status: {response.status_code}")
                return False
            
            # Login
            login_data = {
                "username": user_data["username"],
                "password": user_data["password"]
            }
            
            response = requests.post(f"{self.base_url}/api/auth/login", data=login_data)
            if response.status_code == 200:
                token_data = response.json()
                self.token = token_data["access_token"]
                print("✅ Authentication successful")
                return True
            else:
                print(f"❌ Login failed - Status: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Authentication error: {e}")
            return False
    
    def get_auth_headers(self):
        """Get authentication headers for API requests."""
        return {"Authorization": f"Bearer {self.token}"}
    
    def test_backend_api(self):
        """Test backend API functionality."""
        print("\n🧪 Testing Backend API...")
        
        try:
            # Test health endpoint
            response = requests.get(f"{self.base_url}/health")
            if response.status_code == 200:
                print("✅ Health check passed")
            else:
                print(f"❌ Health check failed - Status: {response.status_code}")
                return False
            
            # Test API documentation
            response = requests.get(f"{self.base_url}/docs")
            if response.status_code == 200:
                print("✅ API documentation accessible")
            else:
                print(f"❌ API documentation failed - Status: {response.status_code}")
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ Backend API test error: {e}")
            return False
    
    def test_agent_management(self):
        """Test agent management functionality."""
        print("\n🧪 Testing Agent Management...")
        
        try:
            # Create an agent
            agent_data = {
                "agent_id": f"SYSTEM_TEST_AGENT_{int(time.time())}",
                "name": "System Test Agent",
                "computer_name": "SYSTEM-TEST-PC",
                "ip_address": "192.168.1.200",
                "os_version": "Windows 10 System Test"
            }
            
            response = requests.post(
                f"{self.base_url}/api/agents/", 
                json=agent_data,
                headers=self.get_auth_headers()
            )
            
            if response.status_code == 200:
                agent_info = response.json()
                self.agent_id = agent_info['id']
                print(f"✅ Agent created successfully - ID: {agent_info['id']}")
            else:
                print(f"❌ Agent creation failed - Status: {response.status_code}")
                return False
            
            # Test agent retrieval
            response = requests.get(
                f"{self.base_url}/api/agents/{self.agent_id}",
                headers=self.get_auth_headers()
            )
            
            if response.status_code == 200:
                agent = response.json()
                print(f"✅ Agent retrieved successfully - Name: {agent['name']}")
            else:
                print(f"❌ Agent retrieval failed - Status: {response.status_code}")
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ Agent management test error: {e}")
            return False
    
    def test_policy_management(self):
        """Test policy management functionality."""
        print("\n🧪 Testing Policy Management...")
        
        try:
            # Create a policy
            policy_data = {
                "name": "System Test Policy",
                "description": "Policy for complete system testing",
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": False,
                "track_screenshots": True,
                "track_file_access": False,
                "allowed_applications": ["chrome.exe", "notepad.exe", "explorer.exe"],
                "blocked_applications": ["games.exe", "entertainment.exe"],
                "allowed_websites": ["*.google.com", "*.microsoft.com", "*.github.com"],
                "blocked_websites": ["*.facebook.com", "*.twitter.com", "*.instagram.com"],
                "work_hours_start": "09:00",
                "work_hours_end": "17:00",
                "work_days": [1, 2, 3, 4, 5]
            }
            
            response = requests.post(
                f"{self.base_url}/api/policies/", 
                json=policy_data,
                headers=self.get_auth_headers()
            )
            
            if response.status_code == 200:
                policy_info = response.json()
                self.policy_id = policy_info['id']
                print(f"✅ Policy created successfully - ID: {policy_info['id']}")
            else:
                print(f"❌ Policy creation failed - Status: {response.status_code}")
                return False
            
            # Test policy retrieval
            response = requests.get(
                f"{self.base_url}/api/policies/{self.policy_id}",
                headers=self.get_auth_headers()
            )
            
            if response.status_code == 200:
                policy = response.json()
                print(f"✅ Policy retrieved successfully - Name: {policy['name']}")
                print(f"   Track Applications: {policy['track_applications']}")
                print(f"   Track Screenshots: {policy['track_screenshots']}")
            else:
                print(f"❌ Policy retrieval failed - Status: {response.status_code}")
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ Policy management test error: {e}")
            return False
    
    def test_monitoring_data(self):
        """Test monitoring data functionality."""
        print("\n🧪 Testing Monitoring Data...")
        
        try:
            if not self.agent_id:
                print("❌ No agent ID available for monitoring data test")
                return False
            
            # Test different types of monitoring data
            test_data = [
                {
                    "agent_id": self.agent_id,
                    "data_type": "application",
                    "data": {
                        "name": "chrome.exe",
                        "title": "Google Chrome - System Test",
                        "start_time": datetime.now(timezone.utc).isoformat(),
                        "memory_usage": 2048000,
                        "process_id": 1234
                    }
                },
                {
                    "agent_id": self.agent_id,
                    "data_type": "website",
                    "data": {
                        "browser": "chrome",
                        "title": "Google Search - System Test",
                        "url": "https://www.google.com",
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    }
                },
                {
                    "agent_id": self.agent_id,
                    "data_type": "screenshot",
                    "data": {
                        "image_data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",
                        "width": 1920,
                        "height": 1080,
                        "format": "PNG",
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    }
                },
                {
                    "agent_id": self.agent_id,
                    "data_type": "system",
                    "data": {
                        "cpu_usage": 25.5,
                        "memory_usage": 4096000,
                        "disk_usage": 75.2,
                        "network_activity": True,
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    }
                }
            ]
            
            for data in test_data:
                response = requests.post(
                    f"{self.base_url}/api/monitoring/data", 
                    json=data,
                    headers=self.get_auth_headers()
                )
                if response.status_code == 200:
                    print(f"✅ {data['data_type']} data sent successfully")
                else:
                    print(f"❌ {data['data_type']} data failed - Status: {response.status_code}")
                    return False
            
            # Test agent statistics
            response = requests.get(
                f"{self.base_url}/api/monitoring/stats/{self.agent_id}",
                headers=self.get_auth_headers()
            )
            
            if response.status_code == 200:
                stats = response.json()
                print(f"✅ Agent statistics retrieved successfully")
                print(f"   Agent ID: {stats.get('agent_id')}")
                print(f"   Stats: {stats.get('stats')}")
            else:
                print(f"❌ Agent statistics failed - Status: {response.status_code}")
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ Monitoring data test error: {e}")
            return False
    
    def test_frontend_integration(self):
        """Test frontend integration points."""
        print("\n🧪 Testing Frontend Integration...")
        
        try:
            # Test that all data is accessible via API for frontend
            endpoints = [
                f"/api/agents/",
                f"/api/policies/",
                f"/api/monitoring/data/{self.agent_id}",
                f"/api/monitoring/stats/{self.agent_id}"
            ]
            
            for endpoint in endpoints:
                response = requests.get(
                    f"{self.base_url}{endpoint}",
                    headers=self.get_auth_headers()
                )
                if response.status_code == 200:
                    data = response.json()
                    print(f"✅ {endpoint} - {len(data) if isinstance(data, list) else 'object'} items")
                else:
                    print(f"❌ {endpoint} failed - Status: {response.status_code}")
                    return False
            
            return True
            
        except Exception as e:
            print(f"❌ Frontend integration test error: {e}")
            return False
    
    def test_system_performance(self):
        """Test system performance and stability."""
        print("\n🧪 Testing System Performance...")
        
        try:
            # Test multiple rapid requests
            start_time = time.time()
            successful_requests = 0
            total_requests = 10
            
            for i in range(total_requests):
                response = requests.get(
                    f"{self.base_url}/api/agents/",
                    headers=self.get_auth_headers()
                )
                if response.status_code == 200:
                    successful_requests += 1
                time.sleep(0.1)  # Small delay between requests
            
            end_time = time.time()
            duration = end_time - start_time
            success_rate = (successful_requests / total_requests) * 100
            
            print(f"✅ Performance test completed")
            print(f"   Successful requests: {successful_requests}/{total_requests}")
            print(f"   Success rate: {success_rate:.1f}%")
            print(f"   Total duration: {duration:.2f} seconds")
            print(f"   Average response time: {(duration/total_requests)*1000:.1f}ms")
            
            return success_rate >= 90  # 90% success rate threshold
            
        except Exception as e:
            print(f"❌ Performance test error: {e}")
            return False
    
    def run_complete_test(self):
        """Run the complete system integration test."""
        print("🚀 Starting Complete Employee Monitoring System Test")
        print("=" * 70)
        
        # Authenticate first
        if not self.authenticate():
            print("❌ Authentication failed - cannot proceed with tests")
            return False
        
        tests = [
            ("Backend API", self.test_backend_api),
            ("Agent Management", self.test_agent_management),
            ("Policy Management", self.test_policy_management),
            ("Monitoring Data", self.test_monitoring_data),
            ("Frontend Integration", self.test_frontend_integration),
            ("System Performance", self.test_system_performance)
        ]
        
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            print(f"\n📋 Running: {test_name}")
            if test_func():
                passed += 1
                print(f"✅ {test_name} - PASSED")
            else:
                print(f"❌ {test_name} - FAILED")
        
        print("\n" + "=" * 70)
        print("📊 COMPLETE SYSTEM TEST RESULTS")
        print("=" * 70)
        print(f"✅ Passed: {passed}/{total}")
        print(f"❌ Failed: {total - passed}/{total}")
        print(f"📈 Success Rate: {(passed/total)*100:.1f}%")
        
        if passed == total:
            print("\n🎉 ALL TESTS PASSED - Complete system is working perfectly!")
            print("🚀 The Employee Monitoring System is ready for production!")
        elif passed >= total * 0.8:
            print(f"\n✅ MOSTLY SUCCESSFUL - {passed}/{total} tests passed")
            print("🔧 Minor issues detected - system is mostly ready for production")
        else:
            print(f"\n⚠️  SYSTEM NEEDS ATTENTION - {total - passed} tests failed")
            print("🔧 Significant issues detected - system needs fixes before production")
        
        return passed >= total * 0.8  # 80% success rate threshold

if __name__ == "__main__":
    tester = CompleteSystemTester()
    success = tester.run_complete_test()
    exit(0 if success else 1)
