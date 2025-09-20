#!/usr/bin/env python3
"""
Realistic API Test Suite for Employee Monitoring System
=====================================================

This test suite tests the actual implemented API endpoints and provides
realistic feedback on what's working and what needs to be implemented.
"""

import requests
import json
import time
import websocket
import threading
from datetime import datetime
from typing import Dict, List, Any, Optional
import urllib.parse

class RealisticAPITester:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.ws_url = "ws://localhost:8000/ws"
        self.session = requests.Session()
        self.test_results = {}
        self.discovered_agents = []
        self.real_agent_id = None
        self.ws_connected = False
        self.ws_messages = []
        
    def log(self, message: str, level: str = "INFO"):
        """Log messages with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
        
    def make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make HTTP request and return response data"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = self.session.request(method, url, timeout=30, **kwargs)
            return {
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "data": response.json() if response.content else {},
                "success": response.status_code < 400,
                "url": url,
                "error": None
            }
        except requests.exceptions.RequestException as e:
            return {
                "status_code": 0,
                "error": str(e),
                "success": False,
                "url": url,
                "data": {}
            }
    
    def test_working_endpoints(self) -> bool:
        """Test endpoints that are known to work"""
        self.log("=== TESTING WORKING ENDPOINTS ===")
        
        # Test 1: Health check
        self.log("Testing GET /health - Health check")
        result = self.make_request("GET", "/health")
        self.test_results["health_check"] = result
        
        # Test 2: Root endpoint
        self.log("Testing GET / - Root endpoint")
        result = self.make_request("GET", "/")
        self.test_results["root_endpoint"] = result
        
        # Test 3: Agents list
        self.log("Testing GET /api/agents/ - Agents list")
        result = self.make_request("GET", "/api/agents/")
        self.test_results["agents_list"] = result
        
        if result["success"]:
            agents = result["data"]
            self.log(f"✓ Found {len(agents)} agents")
            
            # Find active agents
            active_agents = [a for a in agents if a.get("is_active")]
            self.log(f"✓ Found {len(active_agents)} active agents")
            
            if active_agents:
                self.real_agent_id = active_agents[0]["id"]
                self.log(f"✓ Using agent ID {self.real_agent_id} for testing")
                self.discovered_agents = agents
        else:
            self.log("✗ Failed to get agents list", "ERROR")
            return False
            
        return True
    
    def test_agent_policy_system(self) -> bool:
        """Test agent policy system (known to work)"""
        self.log("=== TESTING AGENT POLICY SYSTEM ===")
        
        if not self.real_agent_id:
            self.log("No agent ID available", "ERROR")
            return False
            
        # Test 1: Get agent policy
        self.log(f"Testing GET /api/agents/{self.real_agent_id}/policy")
        result = self.make_request("GET", f"/api/agents/{self.real_agent_id}/policy")
        self.test_results["agent_policy"] = result
        
        if result["success"]:
            policy_data = result["data"]
            self.log(f"✓ Agent policy: {policy_data.get('policy_name', 'Unknown')}")
            self.log(f"✓ Compliance status: {policy_data.get('compliance_status', 'Unknown')}")
            self.log(f"✓ Compliance score: {policy_data.get('compliance_score', 0)}%")
        
        # Test 2: Get policy status
        self.log(f"Testing GET /api/agents/{self.real_agent_id}/policy-status")
        result = self.make_request("GET", f"/api/agents/{self.real_agent_id}/policy-status")
        self.test_results["policy_status"] = result
        
        if result["success"]:
            status_data = result["data"]
            self.log(f"✓ Policy status: {status_data.get('status', 'Unknown')}")
            self.log(f"✓ Violations count: {status_data.get('violations_count', 0)}")
        
        # Test 3: Create new policy
        self.log("Testing POST /api/policies/ - Create policy")
        test_policy = {
            "name": f"Test Policy {datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "description": "Test policy for API testing",
            "monitoring_level": "standard",
            "screenshot_interval": 300,
            "data_retention_days": 30,
            "track_applications": True,
            "track_websites": True,
            "track_keystrokes": False,
            "track_screenshots": False,
            "track_file_access": False,
            "work_hours_start": "09:00",
            "work_hours_end": "17:00",
            "work_days": [1, 2, 3, 4, 5]
        }
        result = self.make_request("POST", "/api/policies/", json=test_policy)
        self.test_results["policy_creation"] = result
        
        if result["success"]:
            policy_id = result["data"].get("id")
            self.log(f"✓ Policy created with ID: {policy_id}")
        else:
            self.log(f"✗ Policy creation failed: {result.get('error', 'Unknown error')}")
        
        return True
    
    def test_websocket_connection(self) -> bool:
        """Test WebSocket connection"""
        self.log("=== TESTING WEBSOCKET CONNECTION ===")
        
        try:
            def on_message(ws, message):
                self.ws_messages.append(json.loads(message))
                self.log(f"WebSocket message received: {len(self.ws_messages)} messages")
            
            def on_error(ws, error):
                self.log(f"WebSocket error: {error}", "ERROR")
            
            def on_close(ws, close_status_code, close_msg):
                self.log("WebSocket connection closed")
            
            def on_open(ws):
                self.log("WebSocket connection opened")
                self.ws_connected = True
                # Send test message
                test_msg = {
                    "type": "test",
                    "agent_id": self.real_agent_id,
                    "timestamp": datetime.now().isoformat()
                }
                ws.send(json.dumps(test_msg))
            
            ws = websocket.WebSocketApp(self.ws_url,
                                      on_open=on_open,
                                      on_message=on_message,
                                      on_error=on_error,
                                      on_close=on_close)
            
            # Run WebSocket for 3 seconds
            ws_thread = threading.Thread(target=ws.run_forever)
            ws_thread.daemon = True
            ws_thread.start()
            
            time.sleep(3)
            ws.close()
            
            self.test_results["websocket_connection"] = {
                "success": self.ws_connected,
                "messages_received": len(self.ws_messages)
            }
            
            if self.ws_connected:
                self.log(f"✓ WebSocket connected successfully")
                self.log(f"✓ Received {len(self.ws_messages)} messages")
            else:
                self.log("✗ WebSocket connection failed")
            
            return self.ws_connected
            
        except Exception as e:
            self.log(f"WebSocket test failed: {e}", "ERROR")
            self.test_results["websocket_connection"] = {"success": False, "error": str(e)}
            return False
    
    def test_missing_endpoints(self) -> bool:
        """Test endpoints that are missing (return 404)"""
        self.log("=== TESTING MISSING ENDPOINTS ===")
        
        if not self.real_agent_id:
            self.log("No agent ID available", "ERROR")
            return False
            
        missing_endpoints = [
            ("/api/agents/{}/status", "Agent status"),
            ("/api/agents/{}/config", "Agent config"),
            ("/api/agents/{}/heartbeat", "Agent heartbeat"),
            ("/api/monitoring/data", "Monitoring data"),
            ("/api/monitoring/screenshots", "Screenshots"),
            ("/api/monitoring/applications", "Applications"),
            ("/api/monitoring/websites", "Websites"),
            ("/api/monitoring/files", "File activity"),
            ("/api/monitoring/keystrokes", "Keystrokes"),
            ("/api/monitoring/mouse", "Mouse activity"),
            ("/api/monitoring/realtime", "Real-time data"),
            ("/api/monitoring/stream", "Data stream"),
            ("/api/monitoring/activity", "Activity feed"),
            ("/api/monitoring/compliance", "Compliance data"),
            ("/api/dashboard/overview", "Dashboard overview"),
            ("/api/dashboard/agents", "Dashboard agents"),
            ("/api/dashboard/monitoring", "Dashboard monitoring"),
            ("/api/dashboard/policies", "Dashboard policies"),
            ("/api/dashboard/realtime", "Dashboard real-time")
        ]
        
        missing_count = 0
        for endpoint_template, description in missing_endpoints:
            endpoint = endpoint_template.format(self.real_agent_id)
            if "?" in endpoint:
                endpoint += f"&agent_id={self.real_agent_id}"
            elif "agent_id" not in endpoint:
                endpoint += f"?agent_id={self.real_agent_id}"
                
            self.log(f"Testing {endpoint} - {description}")
            result = self.make_request("GET", endpoint)
            
            if result["status_code"] == 404:
                missing_count += 1
                self.log(f"✗ {description}: Not implemented (404)")
            else:
                self.log(f"✓ {description}: Available (Status: {result['status_code']})")
        
        self.log(f"Missing endpoints: {missing_count}/{len(missing_endpoints)}")
        return True
    
    def test_performance(self) -> bool:
        """Test API performance"""
        self.log("=== TESTING API PERFORMANCE ===")
        
        # Test response times for working endpoints
        endpoints = [
            ("/health", "Health check"),
            ("/", "Root endpoint"),
            ("/api/agents/", "Agents list"),
            (f"/api/agents/{self.real_agent_id}/policy", "Agent policy"),
            (f"/api/agents/{self.real_agent_id}/policy-status", "Policy status")
        ]
        
        performance_results = {}
        for endpoint, description in endpoints:
            start_time = time.time()
            result = self.make_request("GET", endpoint)
            response_time = time.time() - start_time
            
            performance_results[description] = {
                "response_time": response_time,
                "success": result["success"],
                "status_code": result["status_code"]
            }
            
            status = "✓" if result["success"] else "✗"
            self.log(f"{status} {description}: {response_time:.3f}s (Status: {result['status_code']})")
        
        self.test_results["performance"] = performance_results
        return True
    
    def generate_comprehensive_report(self) -> Dict[str, Any]:
        """Generate comprehensive test report"""
        self.log("=== GENERATING COMPREHENSIVE REPORT ===")
        
        # Calculate statistics
        total_tests = len(self.test_results)
        successful_tests = sum(1 for r in self.test_results.values() if r.get("success", False))
        failed_tests = total_tests - successful_tests
        success_rate = successful_tests / total_tests if total_tests > 0 else 0
        
        # Categorize results
        working_endpoints = []
        missing_endpoints = []
        error_endpoints = []
        
        for test_name, result in self.test_results.items():
            if result.get("success", False):
                working_endpoints.append(test_name)
            elif result.get("status_code") == 404:
                missing_endpoints.append(test_name)
            else:
                error_endpoints.append(test_name)
        
        report = {
            "test_timestamp": datetime.now().isoformat(),
            "summary": {
                "total_tests": total_tests,
                "successful_tests": successful_tests,
                "failed_tests": failed_tests,
                "success_rate": success_rate,
                "working_endpoints": len(working_endpoints),
                "missing_endpoints": len(missing_endpoints),
                "error_endpoints": len(error_endpoints)
            },
            "discovered_agents": self.discovered_agents,
            "real_agent_id": self.real_agent_id,
            "working_endpoints": working_endpoints,
            "missing_endpoints": missing_endpoints,
            "error_endpoints": error_endpoints,
            "test_results": self.test_results,
            "recommendations": [],
            "implementation_status": {
                "core_system": "Working" if "agents_list" in working_endpoints else "Not Working",
                "policy_system": "Working" if "agent_policy" in working_endpoints else "Not Working",
                "monitoring_system": "Not Implemented" if len(missing_endpoints) > 10 else "Partially Implemented",
                "dashboard_system": "Not Implemented" if any("dashboard" in ep for ep in missing_endpoints) else "Working",
                "websocket_system": "Working" if self.ws_connected else "Not Working"
            }
        }
        
        # Add recommendations
        if len(missing_endpoints) > 10:
            report["recommendations"].append("Implement missing monitoring endpoints for full functionality")
        
        if not self.ws_connected:
            report["recommendations"].append("Fix WebSocket connection for real-time features")
        
        if success_rate < 0.5:
            report["recommendations"].append("Review and fix failing endpoints")
        
        if len(working_endpoints) < 5:
            report["recommendations"].append("Implement basic agent management endpoints")
        
        # Log summary
        self.log("=== FINAL TEST SUMMARY ===")
        self.log(f"Total Tests: {total_tests}")
        self.log(f"Successful: {successful_tests}")
        self.log(f"Failed: {failed_tests}")
        self.log(f"Success Rate: {success_rate:.2%}")
        self.log(f"Working Endpoints: {len(working_endpoints)}")
        self.log(f"Missing Endpoints: {len(missing_endpoints)}")
        self.log(f"Error Endpoints: {len(error_endpoints)}")
        self.log(f"Discovered Agents: {len(self.discovered_agents)}")
        self.log(f"Real Agent ID: {self.real_agent_id}")
        self.log(f"WebSocket Connected: {self.ws_connected}")
        
        if working_endpoints:
            self.log("Working Endpoints:")
            for ep in working_endpoints:
                self.log(f"  ✓ {ep}")
        
        if missing_endpoints:
            self.log("Missing Endpoints:")
            for ep in missing_endpoints:
                self.log(f"  ✗ {ep}")
        
        if report["recommendations"]:
            self.log("Recommendations:")
            for rec in report["recommendations"]:
                self.log(f"  - {rec}")
        
        return report
    
    def run_complete_test(self) -> Dict[str, Any]:
        """Run complete realistic test suite"""
        self.log("Starting Realistic API Test Suite")
        self.log("=" * 50)
        
        try:
            # Test working endpoints
            if not self.test_working_endpoints():
                self.log("Basic functionality test failed", "ERROR")
                return self.generate_comprehensive_report()
            
            # Test agent policy system
            self.test_agent_policy_system()
            
            # Test WebSocket connection
            self.test_websocket_connection()
            
            # Test missing endpoints
            self.test_missing_endpoints()
            
            # Test performance
            self.test_performance()
            
            # Generate report
            report = self.generate_comprehensive_report()
            
            # Save report
            report_file = f"realistic_api_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2)
            
            self.log(f"Test report saved to: {report_file}")
            self.log("Realistic API Test Suite completed!")
            
            return report
            
        except Exception as e:
            self.log(f"Test suite failed with error: {e}", "ERROR")
            return self.generate_comprehensive_report()

def main():
    """Main function to run the test suite"""
    print("Realistic API Test Suite for Employee Monitoring System")
    print("=" * 60)
    print("This test suite will:")
    print("- Test working API endpoints")
    print("- Test agent policy system")
    print("- Test WebSocket connection")
    print("- Identify missing endpoints")
    print("- Test performance")
    print("- Generate comprehensive report")
    print("=" * 60)
    
    tester = RealisticAPITester()
    report = tester.run_complete_test()
    
    print("\n" + "=" * 60)
    print("TEST COMPLETED")
    print("=" * 60)
    print(f"Success Rate: {report['summary']['success_rate']:.2%}")
    print(f"Working Endpoints: {report['summary']['working_endpoints']}")
    print(f"Missing Endpoints: {report['summary']['missing_endpoints']}")
    print(f"Real Agent ID: {report['real_agent_id']}")
    print(f"Discovered Agents: {len(report['discovered_agents'])}")
    print(f"WebSocket Connected: {report['test_results'].get('websocket_connection', {}).get('success', False)}")

if __name__ == "__main__":
    main()
