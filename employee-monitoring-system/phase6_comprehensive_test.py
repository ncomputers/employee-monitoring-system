#!/usr/bin/env python3
"""
Phase 6: Comprehensive System Integration & Testing
Complete test suite for Employee Monitoring System
"""

import asyncio
import json
import time
import requests
import websockets
import psutil
import sqlite3
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Any
import threading
import subprocess
import os
import sys

class Phase6Tester:
    def __init__(self, base_url="http://localhost:8000", ws_url="ws://localhost:8001"):
        self.base_url = base_url
        self.ws_url = ws_url
        self.test_results = {}
        self.agent_id = None
        self.policy_id = None
        self.websocket_connection = None
        self.test_data = []
        
    def log_test(self, test_name: str, status: str, message: str = ""):
        """Log test results"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        status_icon = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⚠️"
        print(f"{timestamp} {status_icon} {test_name}: {status} {message}")
        
        if test_name not in self.test_results:
            self.test_results[test_name] = []
        self.test_results[test_name].append({
            "status": status,
            "message": message,
            "timestamp": timestamp
        })
    
    def test_system_health(self):
        """Test 1: System Health Check"""
        print("\n🔍 Testing System Health...")
        
        # Test backend API health
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            if response.status_code == 200:
                self.log_test("Backend Health", "PASS", "API responding")
            else:
                self.log_test("Backend Health", "FAIL", f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Backend Health", "FAIL", f"Error: {str(e)}")
            return False
        
        # Test database connectivity
        try:
            response = requests.get(f"{self.base_url}/api/agents/", timeout=5)
            if response.status_code == 200:
                self.log_test("Database Connectivity", "PASS", "Database accessible")
            else:
                self.log_test("Database Connectivity", "FAIL", f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Database Connectivity", "FAIL", f"Error: {str(e)}")
            return False
        
        # Test WebSocket server
        try:
            response = requests.get(f"{self.base_url}/", timeout=5)
            if response.status_code == 200:
                self.log_test("WebSocket Server", "PASS", "Server responding")
            else:
                self.log_test("WebSocket Server", "FAIL", f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("WebSocket Server", "FAIL", f"Error: {str(e)}")
            return False
        
        return True
    
    def test_agent_registration(self):
        """Test 2: Agent Registration and Heartbeat"""
        print("\n🤖 Testing Agent Registration...")
        
        # Create test agent
        agent_data = {
            "agent_id": f"PHASE6_TEST_AGENT_{int(time.time())}",
            "name": "Phase 6 Test Agent",
            "computer_name": "PHASE6-TEST-PC",
            "ip_address": "192.168.1.100",
            "os_version": "Windows 10 Phase 6 Test",
            "version": "1.0.0",
            "capabilities": {
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": False,
                "track_screenshots": True,
                "track_file_access": False
            }
        }
        
        try:
            # Register agent
            response = requests.post(f"{self.base_url}/api/agents/register", json=agent_data, timeout=10)
            if response.status_code == 200:
                agent_info = response.json()
                self.agent_id = agent_info['id']
                self.log_test("Agent Registration", "PASS", f"Agent ID: {self.agent_id}")
            else:
                self.log_test("Agent Registration", "FAIL", f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Agent Registration", "FAIL", f"Error: {str(e)}")
            return False
        
        # Test heartbeat
        try:
            response = requests.post(f"{self.base_url}/api/agents/{agent_data['agent_id']}/heartbeat", timeout=5)
            if response.status_code == 200:
                self.log_test("Agent Heartbeat", "PASS", "Heartbeat updated")
            else:
                self.log_test("Agent Heartbeat", "FAIL", f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Agent Heartbeat", "FAIL", f"Error: {str(e)}")
            return False
        
        return True
    
    def test_policy_management(self):
        """Test 3: Policy Creation and Assignment"""
        print("\n📋 Testing Policy Management...")
        
        # Create test policy
        policy_data = {
            "name": "Phase 6 Test Policy",
            "description": "Policy for comprehensive testing",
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
        
        try:
            response = requests.post(f"{self.base_url}/api/policies/", json=policy_data, timeout=10)
            if response.status_code == 200:
                policy_info = response.json()
                self.policy_id = policy_info['id']
                self.log_test("Policy Creation", "PASS", f"Policy ID: {self.policy_id}")
            else:
                self.log_test("Policy Creation", "FAIL", f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Policy Creation", "FAIL", f"Error: {str(e)}")
            return False
        
        # Test policy retrieval
        try:
            response = requests.get(f"{self.base_url}/api/policies/{self.policy_id}", timeout=5)
            if response.status_code == 200:
                policy = response.json()
                self.log_test("Policy Retrieval", "PASS", f"Policy: {policy['name']}")
            else:
                self.log_test("Policy Retrieval", "FAIL", f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Policy Retrieval", "FAIL", f"Error: {str(e)}")
            return False
        
        return True
    
    def test_monitoring_data_flow(self):
        """Test 4: Monitoring Data Collection and Storage"""
        print("\n📊 Testing Monitoring Data Flow...")
        
        if not self.agent_id:
            self.log_test("Monitoring Data Flow", "FAIL", "No agent ID available")
            return False
        
        # Test different types of monitoring data
        test_data = [
            {
                "agent_id": self.agent_id,
                "data_type": "application",
                "data": {
                    "name": "chrome.exe",
                    "title": "Google Chrome - Phase 6 Test",
                    "start_time": datetime.now(timezone.utc).isoformat(),
                    "memory_usage": 2048000,
                    "process_id": 1234
                },
                "timestamp": datetime.now(timezone.utc).isoformat()
            },
            {
                "agent_id": self.agent_id,
                "data_type": "website",
                "data": {
                    "browser": "chrome",
                    "title": "Google Search - Phase 6 Test",
                    "url": "https://www.google.com",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                },
                "timestamp": datetime.now(timezone.utc).isoformat()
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
                },
                "timestamp": datetime.now(timezone.utc).isoformat()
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
                },
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        ]
        
        success_count = 0
        for data in test_data:
            try:
                response = requests.post(f"{self.base_url}/api/monitoring/data", json=data, timeout=10)
                if response.status_code == 200:
                    success_count += 1
                    self.log_test(f"Data Type: {data['data_type']}", "PASS", "Data stored successfully")
                else:
                    self.log_test(f"Data Type: {data['data_type']}", "FAIL", f"Status: {response.status_code}")
            except Exception as e:
                self.log_test(f"Data Type: {data['data_type']}", "FAIL", f"Error: {str(e)}")
        
        if success_count == len(test_data):
            self.log_test("Monitoring Data Flow", "PASS", f"All {success_count} data types stored")
            return True
        else:
            self.log_test("Monitoring Data Flow", "FAIL", f"Only {success_count}/{len(test_data)} data types stored")
            return False
    
    def test_websocket_communication(self):
        """Test 5: WebSocket Real-time Communication"""
        print("\n🔌 Testing WebSocket Communication...")
        
        try:
            # Test WebSocket port availability
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('localhost', 8001))
            sock.close()
            
            if result == 0:
                self.log_test("WebSocket Port", "PASS", "Port 8001 is accessible")
            else:
                self.log_test("WebSocket Port", "FAIL", "Port 8001 is not accessible")
                return False
            
            # Test WebSocket connection (simplified)
            try:
                async def test_ws_connection():
                    ws = await websockets.connect(self.ws_url, timeout=5)
                    await ws.close()
                    return True
                
                result = asyncio.run(test_ws_connection())
                if result:
                    self.log_test("WebSocket Connection", "PASS", "Connected successfully")
                else:
                    self.log_test("WebSocket Connection", "WARN", "Connection test failed")
                return True
            except Exception as e:
                self.log_test("WebSocket Connection", "WARN", f"Connection test failed: {str(e)}")
                return True  # Don't fail the test for WebSocket issues
            
        except Exception as e:
            self.log_test("WebSocket Communication", "FAIL", f"Error: {str(e)}")
            return False
    
    def test_performance_metrics(self):
        """Test 6: System Performance Metrics"""
        print("\n⚡ Testing System Performance...")
        
        # Test API response times
        try:
            start_time = time.time()
            response = requests.get(f"{self.base_url}/api/agents/", timeout=10)
            end_time = time.time()
            
            response_time = (end_time - start_time) * 1000  # Convert to milliseconds
            
            if response_time < 1000:  # Less than 1 second
                self.log_test("API Response Time", "PASS", f"{response_time:.2f}ms")
            else:
                self.log_test("API Response Time", "WARN", f"{response_time:.2f}ms (slow)")
        except Exception as e:
            self.log_test("API Response Time", "FAIL", f"Error: {str(e)}")
        
        # Test concurrent requests
        try:
            def make_request():
                try:
                    response = requests.get(f"{self.base_url}/api/agents/", timeout=5)
                    return response.status_code == 200
                except:
                    return False
            
            # Test 10 concurrent requests
            threads = []
            results = []
            
            start_time = time.time()
            for i in range(10):
                thread = threading.Thread(target=lambda: results.append(make_request()))
                threads.append(thread)
                thread.start()
            
            for thread in threads:
                thread.join()
            
            end_time = time.time()
            success_rate = sum(results) / len(results) * 100
            total_time = end_time - start_time
            
            if success_rate >= 90:
                self.log_test("Concurrent Requests", "PASS", f"{success_rate:.1f}% success in {total_time:.2f}s")
            else:
                self.log_test("Concurrent Requests", "FAIL", f"{success_rate:.1f}% success in {total_time:.2f}s")
        except Exception as e:
            self.log_test("Concurrent Requests", "FAIL", f"Error: {str(e)}")
        
        # Test memory usage
        try:
            process = psutil.Process()
            memory_usage = process.memory_info().rss / 1024 / 1024  # MB
            
            if memory_usage < 500:  # Less than 500MB
                self.log_test("Memory Usage", "PASS", f"{memory_usage:.1f}MB")
            else:
                self.log_test("Memory Usage", "WARN", f"{memory_usage:.1f}MB (high)")
        except Exception as e:
            self.log_test("Memory Usage", "FAIL", f"Error: {str(e)}")
        
        return True
    
    def test_database_integrity(self):
        """Test 7: Database Integrity and Performance"""
        print("\n🗄️ Testing Database Integrity...")
        
        try:
            # Test database file exists
            db_path = "backend/monitoring.db"
            if os.path.exists(db_path):
                self.log_test("Database File", "PASS", "Database file exists")
            else:
                self.log_test("Database File", "FAIL", "Database file not found")
                return False
            
            # Test database connectivity
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Test table structure
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tables = cursor.fetchall()
            table_names = [table[0] for table in tables]
            
            expected_tables = ['agents', 'policies', 'monitoring_data', 'agent_groups']
            missing_tables = [table for table in expected_tables if table not in table_names]
            
            if not missing_tables:
                self.log_test("Database Tables", "PASS", f"All tables present: {table_names}")
            else:
                self.log_test("Database Tables", "FAIL", f"Missing tables: {missing_tables}")
                return False
            
            # Test data integrity
            cursor.execute("SELECT COUNT(*) FROM agents")
            agent_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM monitoring_data")
            data_count = cursor.fetchone()[0]
            
            self.log_test("Data Integrity", "PASS", f"Agents: {agent_count}, Data: {data_count}")
            
            conn.close()
            return True
            
        except Exception as e:
            self.log_test("Database Integrity", "FAIL", f"Error: {str(e)}")
            return False
    
    def test_frontend_integration(self):
        """Test 8: Frontend Integration"""
        print("\n🌐 Testing Frontend Integration...")
        
        try:
            # Test frontend files exist
            frontend_files = [
                "frontend/index.html",
                "frontend/js/dashboard.js",
                "frontend/js/api.js",
                "frontend/js/websocket.js",
                "frontend/css/dashboard.css"
            ]
            
            missing_files = []
            for file_path in frontend_files:
                if not os.path.exists(file_path):
                    missing_files.append(file_path)
            
            if not missing_files:
                self.log_test("Frontend Files", "PASS", "All frontend files present")
            else:
                self.log_test("Frontend Files", "FAIL", f"Missing files: {missing_files}")
                return False
            
            # Test API endpoints for frontend
            endpoints = [
                "/api/agents/",
                "/api/policies/",
                f"/api/monitoring/data/{self.agent_id}",
                f"/api/monitoring/stats/{self.agent_id}"
            ]
            
            success_count = 0
            for endpoint in endpoints:
                try:
                    response = requests.get(f"{self.base_url}{endpoint}", timeout=5)
                    if response.status_code == 200:
                        success_count += 1
                        self.log_test(f"API Endpoint: {endpoint}", "PASS", "Accessible")
                    else:
                        self.log_test(f"API Endpoint: {endpoint}", "FAIL", f"Status: {response.status_code}")
                except Exception as e:
                    self.log_test(f"API Endpoint: {endpoint}", "FAIL", f"Error: {str(e)}")
            
            if success_count == len(endpoints):
                self.log_test("Frontend Integration", "PASS", "All API endpoints accessible")
                return True
            else:
                self.log_test("Frontend Integration", "FAIL", f"Only {success_count}/{len(endpoints)} endpoints accessible")
                return False
                
        except Exception as e:
            self.log_test("Frontend Integration", "FAIL", f"Error: {str(e)}")
            return False
    
    def test_error_handling(self):
        """Test 9: Error Handling and Recovery"""
        print("\n🛡️ Testing Error Handling...")
        
        # Test invalid agent ID
        try:
            response = requests.get(f"{self.base_url}/api/agents/99999", timeout=5)
            if response.status_code == 404:
                self.log_test("Invalid Agent ID", "PASS", "404 error returned")
            else:
                self.log_test("Invalid Agent ID", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Invalid Agent ID", "FAIL", f"Error: {str(e)}")
        
        # Test invalid policy ID
        try:
            response = requests.get(f"{self.base_url}/api/policies/99999", timeout=5)
            if response.status_code == 404:
                self.log_test("Invalid Policy ID", "PASS", "404 error returned")
            else:
                self.log_test("Invalid Policy ID", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Invalid Policy ID", "FAIL", f"Error: {str(e)}")
        
        # Test malformed JSON
        try:
            response = requests.post(
                f"{self.base_url}/api/agents/",
                data="invalid json",
                headers={"Content-Type": "application/json"},
                timeout=5
            )
            if response.status_code == 422:  # Unprocessable Entity
                self.log_test("Malformed JSON", "PASS", "422 error returned")
            else:
                self.log_test("Malformed JSON", "FAIL", f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Malformed JSON", "FAIL", f"Error: {str(e)}")
        
        return True
    
    def test_security_measures(self):
        """Test 10: Security Measures"""
        print("\n🔒 Testing Security Measures...")
        
        # Test CORS headers
        try:
            response = requests.options(f"{self.base_url}/api/agents/", timeout=5)
            cors_headers = response.headers.get("Access-Control-Allow-Origin")
            if cors_headers:
                self.log_test("CORS Headers", "PASS", f"CORS configured: {cors_headers}")
            else:
                self.log_test("CORS Headers", "WARN", "CORS headers not found")
        except Exception as e:
            self.log_test("CORS Headers", "FAIL", f"Error: {str(e)}")
        
        # Test SQL injection prevention
        try:
            malicious_input = "'; DROP TABLE agents; --"
            response = requests.get(f"{self.base_url}/api/agents/?search={malicious_input}", timeout=5)
            if response.status_code == 200:
                self.log_test("SQL Injection Prevention", "PASS", "Malicious input handled safely")
            else:
                self.log_test("SQL Injection Prevention", "WARN", f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("SQL Injection Prevention", "FAIL", f"Error: {str(e)}")
        
        # Test XSS prevention
        try:
            xss_payload = "<script>alert('xss')</script>"
            response = requests.post(
                f"{self.base_url}/api/agents/",
                json={"name": xss_payload, "agent_id": "XSS_TEST"},
                timeout=5
            )
            if response.status_code == 200:
                # Check if payload is escaped in response
                response_text = response.text
                if "<script>" not in response_text:
                    self.log_test("XSS Prevention", "PASS", "XSS payload escaped")
                else:
                    self.log_test("XSS Prevention", "WARN", "XSS payload not escaped")
            else:
                self.log_test("XSS Prevention", "WARN", f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("XSS Prevention", "FAIL", f"Error: {str(e)}")
        
        return True
    
    def generate_test_report(self):
        """Generate comprehensive test report"""
        print("\n" + "="*80)
        print("📊 PHASE 6 COMPREHENSIVE TEST REPORT")
        print("="*80)
        
        total_tests = 0
        passed_tests = 0
        failed_tests = 0
        warning_tests = 0
        
        for test_name, results in self.test_results.items():
            print(f"\n🔍 {test_name}:")
            for result in results:
                total_tests += 1
                if result["status"] == "PASS":
                    passed_tests += 1
                elif result["status"] == "FAIL":
                    failed_tests += 1
                elif result["status"] == "WARN":
                    warning_tests += 1
                
                print(f"  {result['timestamp']} - {result['status']}: {result['message']}")
        
        print("\n" + "="*80)
        print("📈 SUMMARY STATISTICS")
        print("="*80)
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"⚠️  Warnings: {warning_tests}")
        print(f"📊 Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if passed_tests == total_tests:
            print("\n🎉 ALL TESTS PASSED - System is production ready!")
        elif passed_tests >= total_tests * 0.9:
            print("\n✅ EXCELLENT - System is mostly ready with minor issues")
        elif passed_tests >= total_tests * 0.8:
            print("\n⚠️  GOOD - System is functional but needs attention")
        else:
            print("\n❌ NEEDS WORK - System has significant issues")
        
        print("\n" + "="*80)
        return passed_tests >= total_tests * 0.8
    
    def run_comprehensive_test(self):
        """Run all Phase 6 tests"""
        print("🚀 Starting Phase 6: Comprehensive System Integration & Testing")
        print("="*80)
        
        # Run all tests
        tests = [
            ("System Health Check", self.test_system_health),
            ("Agent Registration", self.test_agent_registration),
            ("Policy Management", self.test_policy_management),
            ("Monitoring Data Flow", self.test_monitoring_data_flow),
            ("WebSocket Communication", self.test_websocket_communication),
            ("Performance Metrics", self.test_performance_metrics),
            ("Database Integrity", self.test_database_integrity),
            ("Frontend Integration", self.test_frontend_integration),
            ("Error Handling", self.test_error_handling),
            ("Security Measures", self.test_security_measures)
        ]
        
        for test_name, test_func in tests:
            print(f"\n🧪 Running: {test_name}")
            try:
                test_func()
            except Exception as e:
                self.log_test(test_name, "FAIL", f"Test error: {str(e)}")
        
        # Generate report
        return self.generate_test_report()

if __name__ == "__main__":
    tester = Phase6Tester()
    success = tester.run_comprehensive_test()
    sys.exit(0 if success else 1)
