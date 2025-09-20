#!/usr/bin/env python3
"""
Test script to verify Windows Agent integration with the backend API.
This script includes authentication and tests the complete integration.
"""

import requests
import json
import time
import websocket
import threading
from datetime import datetime, timezone

class AgentIntegrationTester:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.ws_url = base_url.replace("http", "ws") + "/ws"
        self.agent_id = f"TEST_AGENT_{int(time.time())}"
        self.computer_name = "TEST-PC"
        self.ws = None
        self.connected = False
        self.token = None
        self.agent_db_id = None
        
    def authenticate(self):
        """Authenticate with the backend API."""
        print("🔐 Authenticating with backend...")
        
        try:
            # First, register a test user
            user_data = {
                "username": f"agent_test_user_{int(time.time())}",
                "email": f"agent_test_{int(time.time())}@example.com",
                "password": "testpassword123"
            }
            
            response = requests.post(f"{self.base_url}/api/auth/register", json=user_data)
            if response.status_code not in [200, 400]:  # 400 means user already exists
                print(f"❌ User registration failed - Status: {response.status_code}")
                return False
            
            # Login to get token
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
    
    def test_agent_registration(self):
        """Test agent registration with the backend API."""
        print("🧪 Testing Agent Registration...")
        
        try:
            agent_data = {
                "agent_id": self.agent_id,
                "name": "Test Agent",
                "computer_name": self.computer_name,
                "ip_address": "192.168.1.100",
                "os_version": "Windows 10 Test"
            }
            
            response = requests.post(
                f"{self.base_url}/api/agents/", 
                json=agent_data,
                headers=self.get_auth_headers()
            )
            
            if response.status_code == 200:
                agent_info = response.json()
                self.agent_db_id = agent_info['id']
                print(f"✅ Agent registered successfully - ID: {agent_info['id']}")
                return True
            else:
                print(f"❌ Agent registration failed - Status: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Agent registration error: {e}")
            return False
    
    def test_websocket_connection(self):
        """Test WebSocket connection for real-time communication."""
        print("🧪 Testing WebSocket Connection...")
        
        try:
            def on_message(ws, message):
                print(f"📨 Received WebSocket message: {message}")
                
            def on_error(ws, error):
                print(f"❌ WebSocket error: {error}")
                
            def on_close(ws, close_status_code, close_msg):
                print("🔌 WebSocket connection closed")
                self.connected = False
                
            def on_open(ws):
                print("✅ WebSocket connected successfully")
                self.connected = True
                
                # Send agent heartbeat
                heartbeat = {
                    "type": "agent_heartbeat",
                    "agent_id": self.agent_id,
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
                ws.send(json.dumps(heartbeat))
                print("💓 Sent heartbeat message")
                
                # Send monitoring data
                monitoring_data = {
                    "type": "monitoring_data",
                    "agent_id": self.agent_id,
                    "data": [
                        {
                            "data_type": "application",
                            "data": {
                                "name": "test_app.exe",
                                "title": "Test Application",
                                "start_time": datetime.now(timezone.utc).isoformat(),
                                "memory_usage": 1024000
                            },
                            "timestamp": datetime.now(timezone.utc).isoformat()
                        }
                    ]
                }
                ws.send(json.dumps(monitoring_data))
                print("📊 Sent monitoring data")
            
            # Connect to WebSocket
            self.ws = websocket.WebSocketApp(
                self.ws_url,
                on_open=on_open,
                on_message=on_message,
                on_error=on_error,
                on_close=on_close
            )
            
            # Run WebSocket in a separate thread
            ws_thread = threading.Thread(target=self.ws.run_forever)
            ws_thread.daemon = True
            ws_thread.start()
            
            # Wait for connection
            time.sleep(2)
            
            if self.connected:
                print("✅ WebSocket connection test passed")
                return True
            else:
                print("❌ WebSocket connection test failed")
                return False
                
        except Exception as e:
            print(f"❌ WebSocket connection error: {e}")
            return False
    
    def test_monitoring_data_transmission(self):
        """Test sending monitoring data to the backend."""
        print("🧪 Testing Monitoring Data Transmission...")
        
        try:
            if not self.agent_db_id:
                print("❌ No agent ID available for monitoring data test")
                return False
            
            # Test different types of monitoring data
            test_data = [
                {
                    "agent_id": self.agent_db_id,
                    "data_type": "application",
                    "data": {
                        "name": "chrome.exe",
                        "title": "Google Chrome",
                        "start_time": datetime.now(timezone.utc).isoformat(),
                        "memory_usage": 2048000
                    }
                },
                {
                    "agent_id": self.agent_db_id,
                    "data_type": "website",
                    "data": {
                        "browser": "chrome",
                        "title": "Google Search",
                        "url": "https://www.google.com"
                    }
                },
                {
                    "agent_id": self.agent_db_id,
                    "data_type": "screenshot",
                    "data": {
                        "image_data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",  # 1x1 PNG
                        "width": 1920,
                        "height": 1080,
                        "format": "PNG"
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
                    print(f"   Response: {response.text}")
                    return False
            
            print("✅ All monitoring data transmission tests passed")
            return True
            
        except Exception as e:
            print(f"❌ Monitoring data transmission error: {e}")
            return False
    
    def test_agent_stats_retrieval(self):
        """Test retrieving agent statistics from the backend."""
        print("🧪 Testing Agent Stats Retrieval...")
        
        try:
            if not self.agent_db_id:
                print("❌ No agent ID available for stats test")
                return False
                
            response = requests.get(
                f"{self.base_url}/api/monitoring/stats/{self.agent_db_id}",
                headers=self.get_auth_headers()
            )
            
            if response.status_code == 200:
                stats = response.json()
                print(f"✅ Agent stats retrieved successfully")
                print(f"   Agent ID: {stats.get('agent_id')}")
                print(f"   Stats: {stats.get('stats')}")
                return True
            else:
                print(f"❌ Agent stats retrieval failed - Status: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Agent stats retrieval error: {e}")
            return False
    
    def test_policy_enforcement(self):
        """Test policy enforcement capabilities."""
        print("🧪 Testing Policy Enforcement...")
        
        try:
            # Create a test policy
            policy_data = {
                "name": "Test Agent Policy",
                "description": "Policy for testing agent integration",
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": False,
                "track_screenshots": True,
                "allowed_applications": ["chrome.exe", "notepad.exe"],
                "blocked_applications": ["games.exe"],
                "allowed_websites": ["*.google.com", "*.microsoft.com"],
                "blocked_websites": ["*.facebook.com", "*.twitter.com"]
            }
            
            response = requests.post(
                f"{self.base_url}/api/policies/", 
                json=policy_data,
                headers=self.get_auth_headers()
            )
            
            if response.status_code == 200:
                policy_info = response.json()
                print(f"✅ Test policy created - ID: {policy_info['id']}")
                
                # Test policy retrieval
                response = requests.get(
                    f"{self.base_url}/api/policies/{policy_info['id']}",
                    headers=self.get_auth_headers()
                )
                if response.status_code == 200:
                    policy = response.json()
                    print(f"✅ Policy retrieved successfully")
                    print(f"   Policy: {policy['name']}")
                    print(f"   Track Applications: {policy['track_applications']}")
                    print(f"   Track Screenshots: {policy['track_screenshots']}")
                    return True
                else:
                    print(f"❌ Policy retrieval failed - Status: {response.status_code}")
                    return False
            else:
                print(f"❌ Policy creation failed - Status: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Policy enforcement test error: {e}")
            return False
    
    def run_all_tests(self):
        """Run all integration tests."""
        print("🚀 Starting Windows Agent Integration Tests")
        print("=" * 60)
        
        # First authenticate
        if not self.authenticate():
            print("❌ Authentication failed - cannot proceed with tests")
            return False
        
        tests = [
            ("Agent Registration", self.test_agent_registration),
            ("WebSocket Connection", self.test_websocket_connection),
            ("Monitoring Data Transmission", self.test_monitoring_data_transmission),
            ("Agent Stats Retrieval", self.test_agent_stats_retrieval),
            ("Policy Enforcement", self.test_policy_enforcement)
        ]
        
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            print(f"\n📋 Running: {test_name}")
            if test_func():
                passed += 1
            time.sleep(1)  # Brief pause between tests
        
        print("\n" + "=" * 60)
        print("📊 INTEGRATION TEST RESULTS")
        print("=" * 60)
        print(f"✅ Passed: {passed}/{total}")
        print(f"❌ Failed: {total - passed}/{total}")
        print(f"📈 Success Rate: {(passed/total)*100:.1f}%")
        
        if passed == total:
            print("\n🎉 ALL TESTS PASSED - Agent integration is working perfectly!")
        else:
            print(f"\n⚠️  {total - passed} tests failed - Agent integration needs attention")
        
        # Cleanup
        if self.ws:
            self.ws.close()
        
        return passed == total

if __name__ == "__main__":
    tester = AgentIntegrationTester()
    success = tester.run_all_tests()
    exit(0 if success else 1)
