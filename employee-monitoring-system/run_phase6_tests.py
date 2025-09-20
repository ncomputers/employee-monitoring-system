#!/usr/bin/env python3
"""
Phase 6 Test Runner
Executes comprehensive system integration tests
"""

import subprocess
import sys
import os
import time
import requests
import json
from datetime import datetime

class Phase6TestRunner:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.test_results = []
        self.services = {
            'backend': {'port': 8000, 'process': None, 'started': False},
            'websocket': {'port': 8001, 'process': None, 'started': False},
            'frontend': {'port': 3000, 'process': None, 'started': False}
        }
    
    def log(self, message, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"{timestamp} [{level}] {message}")
    
    def start_services(self):
        """Start all required services"""
        self.log("Starting services for Phase 6 testing...")
        
        # Start backend API
        try:
            self.log("Starting backend API server...")
            backend_cmd = [
                sys.executable, "-m", "uvicorn", 
                "employee-monitoring-system.backend.main:app",
                "--host", "0.0.0.0",
                "--port", "8000",
                "--reload"
            ]
            self.services['backend']['process'] = subprocess.Popen(
                backend_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=os.getcwd()
            )
            self.services['backend']['started'] = True
            self.log("Backend API started on port 8000")
        except Exception as e:
            self.log(f"Failed to start backend API: {e}", "ERROR")
            return False
        
        # Start WebSocket server
        try:
            self.log("Starting WebSocket server...")
            ws_cmd = [
                sys.executable,
                "employee-monitoring-system/backend/websocket_server.py"
            ]
            self.services['websocket']['process'] = subprocess.Popen(
                ws_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=os.getcwd()
            )
            self.services['websocket']['started'] = True
            self.log("WebSocket server started on port 8001")
        except Exception as e:
            self.log(f"Failed to start WebSocket server: {e}", "ERROR")
            return False
        
        # Wait for services to start
        self.log("Waiting for services to initialize...")
        time.sleep(5)
        
        # Verify services are running
        if self.verify_services():
            self.log("All services started successfully")
            return True
        else:
            self.log("Service verification failed", "ERROR")
            return False
    
    def verify_services(self):
        """Verify that all services are running"""
        self.log("Verifying services...")
        
        # Check backend API
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            if response.status_code == 200:
                self.log("✅ Backend API is responding")
            else:
                self.log(f"❌ Backend API returned status {response.status_code}", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ Backend API not responding: {e}", "ERROR")
            return False
        
        # Check WebSocket server (basic port check)
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('localhost', 8001))
            sock.close()
            if result == 0:
                self.log("✅ WebSocket server port is open")
            else:
                self.log("❌ WebSocket server port is not accessible", "ERROR")
                return False
        except Exception as e:
            self.log(f"❌ WebSocket server check failed: {e}", "ERROR")
            return False
        
        return True
    
    def run_comprehensive_tests(self):
        """Run the comprehensive test suite"""
        self.log("Running comprehensive Phase 6 tests...")
        
        try:
            # Run the comprehensive test script
            test_cmd = [
                sys.executable,
                "employee-monitoring-system/phase6_comprehensive_test.py"
            ]
            
            result = subprocess.run(
                test_cmd,
                capture_output=True,
                text=True,
                cwd=os.getcwd()
            )
            
            # Print test output
            if result.stdout:
                print("\n" + "="*80)
                print("TEST OUTPUT")
                print("="*80)
                print(result.stdout)
            
            if result.stderr:
                print("\n" + "="*80)
                print("TEST ERRORS")
                print("="*80)
                print(result.stderr)
            
            # Return test result
            if result.returncode == 0:
                self.log("✅ All tests passed successfully")
                return True
            else:
                self.log(f"❌ Tests failed with return code {result.returncode}", "ERROR")
                return False
                
        except Exception as e:
            self.log(f"❌ Failed to run tests: {e}", "ERROR")
            return False
    
    def run_quick_tests(self):
        """Run quick smoke tests"""
        self.log("Running quick smoke tests...")
        
        tests = [
            ("Health Check", self.test_health_endpoint),
            ("API Endpoints", self.test_api_endpoints),
            ("Database", self.test_database),
            ("WebSocket", self.test_websocket)
        ]
        
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            try:
                if test_func():
                    self.log(f"✅ {test_name} - PASSED")
                    passed += 1
                else:
                    self.log(f"❌ {test_name} - FAILED", "ERROR")
            except Exception as e:
                self.log(f"❌ {test_name} - ERROR: {e}", "ERROR")
        
        success_rate = (passed / total) * 100
        self.log(f"Quick tests: {passed}/{total} passed ({success_rate:.1f}%)")
        
        return success_rate >= 80
    
    def test_health_endpoint(self):
        """Test health endpoint"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def test_api_endpoints(self):
        """Test basic API endpoints"""
        endpoints = [
            "/api/agents/",
            "/api/policies/",
            "/docs"
        ]
        
        for endpoint in endpoints:
            try:
                response = requests.get(f"{self.base_url}{endpoint}", timeout=5)
                if response.status_code not in [200, 404]:  # 404 is OK for some endpoints
                    return False
            except:
                return False
        return True
    
    def test_database(self):
        """Test database connectivity"""
        try:
            response = requests.get(f"{self.base_url}/api/agents/", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def test_websocket(self):
        """Test WebSocket server"""
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            result = sock.connect_ex(('localhost', 8001))
            sock.close()
            return result == 0
        except:
            return False
    
    def stop_services(self):
        """Stop all services"""
        self.log("Stopping services...")
        
        for service_name, service_info in self.services.items():
            if service_info['process'] and service_info['started']:
                try:
                    self.log(f"Stopping {service_name}...")
                    service_info['process'].terminate()
                    service_info['process'].wait(timeout=10)
                    self.log(f"✅ {service_name} stopped")
                except subprocess.TimeoutExpired:
                    self.log(f"Force killing {service_name}...", "WARN")
                    service_info['process'].kill()
                except Exception as e:
                    self.log(f"Error stopping {service_name}: {e}", "ERROR")
    
    def run(self, test_type="quick"):
        """Run Phase 6 tests"""
        self.log("="*80)
        self.log("PHASE 6: SYSTEM INTEGRATION & TESTING")
        self.log("="*80)
        
        try:
            # Start services
            if not self.start_services():
                self.log("Failed to start services", "ERROR")
                return False
            
            # Run tests
            if test_type == "quick":
                success = self.run_quick_tests()
            elif test_type == "comprehensive":
                success = self.run_comprehensive_tests()
            else:
                self.log(f"Unknown test type: {test_type}", "ERROR")
                return False
            
            # Generate summary
            self.log("="*80)
            if success:
                self.log("🎉 PHASE 6 TESTING COMPLETED SUCCESSFULLY!")
                self.log("✅ System is ready for production deployment")
            else:
                self.log("❌ PHASE 6 TESTING FAILED")
                self.log("🔧 System needs fixes before production")
            self.log("="*80)
            
            return success
            
        except KeyboardInterrupt:
            self.log("Testing interrupted by user", "WARN")
            return False
        except Exception as e:
            self.log(f"Testing failed with error: {e}", "ERROR")
            return False
        finally:
            self.stop_services()

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Phase 6 Test Runner")
    parser.add_argument(
        "--test-type", 
        choices=["quick", "comprehensive"], 
        default="quick",
        help="Type of tests to run"
    )
    
    args = parser.parse_args()
    
    runner = Phase6TestRunner()
    success = runner.run(args.test_type)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
