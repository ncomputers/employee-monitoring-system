#!/usr/bin/env python3
"""
Real Windows Agent API-Only Test Suite
=====================================

This script tests the real Windows Agent using ONLY API calls and automatic agent discovery.
No hardcoded agent names, no local file access, only HTTP/WebSocket requests.

Features tested:
- Auto-discovery of online agents
- Real agent functionality testing
- Monitoring features testing
- Policy system testing
- Real-time data flow testing
- Dashboard integration testing
- Comprehensive API testing
"""

import requests
import json
import time
import websocket
import threading
from datetime import datetime
from typing import Dict, List, Any, Optional
import urllib.parse

class RealAgentAPITester:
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
                "url": url
            }
        except requests.exceptions.RequestException as e:
            return {
                "status_code": 0,
                "error": str(e),
                "success": False,
                "url": url
            }
    
    def test_agent_discovery(self) -> bool:
        """Auto-discover online agents and identify real agent"""
        self.log("=== PHASE 1: AUTO-DISCOVER ONLINE AGENTS ===")
        
        # Test 1: Get all agents
        self.log("Testing GET /api/agents/ - Discover all online agents")
        result = self.make_request("GET", "/api/agents/")
        self.test_results["agent_discovery"] = result
        
        if not result["success"]:
            self.log(f"Failed to discover agents: {result.get('error', 'Unknown error')}", "ERROR")
            return False
            
        agents = result["data"]
        self.log(f"Discovered {len(agents)} agents")
        
        # Display discovered agents
        for i, agent in enumerate(agents):
            status = "Active" if agent.get('is_active') else "Inactive"
            self.log(f"Agent {i+1}: ID={agent.get('id')}, Name={agent.get('name')}, Status={status}")
            self.discovered_agents.append(agent)
        
        if not agents:
            self.log("No agents discovered - cannot proceed with testing", "ERROR")
            return False
            
        # Auto-identify real agent (look for active status and Windows agent)
        for agent in agents:
            if agent.get("is_active") == True and "windows" in agent.get("os_version", "").lower():
                self.real_agent_id = agent.get("id")
                self.log(f"Identified real Windows agent: {agent.get('name')} (ID: {self.real_agent_id})")
                break
        
        if not self.real_agent_id:
            # Fallback to first active agent
            for agent in agents:
                if agent.get("is_active") == True:
                    self.real_agent_id = agent.get("id")
                    self.log(f"Using first active agent: {agent.get('name')} (ID: {self.real_agent_id})")
                    break
        
        if not self.real_agent_id:
            self.log("No online agents found - cannot proceed with testing", "ERROR")
            return False
            
        return True
    
    def test_agent_core_functionality(self) -> bool:
        """Test core agent functionality via API"""
        self.log("=== PHASE 2: TEST REAL AGENT CORE FUNCTIONALITY ===")
        
        if not self.real_agent_id:
            self.log("No real agent ID available", "ERROR")
            return False
            
        # Test 1: Agent heartbeat
        self.log(f"Testing POST /api/agents/{self.real_agent_id}/heartbeat")
        heartbeat_data = {
            "timestamp": datetime.now().isoformat(),
            "status": "active",
            "system_info": {
                "platform": "windows",
                "cpu_usage": 25.5,
                "memory_usage": 60.2
            }
        }
        result = self.make_request("POST", f"/api/agents/{self.real_agent_id}/heartbeat", 
                                 json=heartbeat_data)
        self.test_results["agent_heartbeat"] = result
        
        # Test 2: Agent status
        self.log(f"Testing GET /api/agents/{self.real_agent_id}/status")
        result = self.make_request("GET", f"/api/agents/{self.real_agent_id}/status")
        self.test_results["agent_status"] = result
        
        # Test 3: Agent configuration
        self.log(f"Testing GET /api/agents/{self.real_agent_id}/config")
        result = self.make_request("GET", f"/api/agents/{self.real_agent_id}/config")
        self.test_results["agent_config"] = result
        
        # Test 4: Agent data collection
        self.log(f"Testing GET /api/monitoring/data?agent_id={self.real_agent_id}")
        result = self.make_request("GET", f"/api/monitoring/data?agent_id={self.real_agent_id}")
        self.test_results["agent_data_collection"] = result
        
        # Test 5: Agent policy assignment
        self.log(f"Testing GET /api/agents/{self.real_agent_id}/policy")
        result = self.make_request("GET", f"/api/agents/{self.real_agent_id}/policy")
        self.test_results["agent_policy"] = result
        
        # Check results
        success_count = sum(1 for r in [self.test_results["agent_heartbeat"], 
                                      self.test_results["agent_status"],
                                      self.test_results["agent_config"],
                                      self.test_results["agent_data_collection"],
                                      self.test_results["agent_policy"]] if r["success"])
        
        self.log(f"Core functionality tests: {success_count}/5 successful")
        return success_count >= 3
    
    def test_monitoring_features(self) -> bool:
        """Test real-world monitoring features via API"""
        self.log("=== PHASE 3: TEST REAL-WORLD MONITORING FEATURES ===")
        
        if not self.real_agent_id:
            self.log("No real agent ID available", "ERROR")
            return False
            
        monitoring_tests = [
            ("screenshots", "Screenshot capture"),
            ("applications", "Application monitoring"),
            ("websites", "Website monitoring"),
            ("files", "File activity monitoring"),
            ("keystrokes", "Keystroke monitoring"),
            ("mouse", "Mouse activity monitoring")
        ]
        
        success_count = 0
        for endpoint, description in monitoring_tests:
            self.log(f"Testing GET /api/monitoring/{endpoint}?agent_id={self.real_agent_id} - {description}")
            result = self.make_request("GET", f"/api/monitoring/{endpoint}?agent_id={self.real_agent_id}")
            self.test_results[f"monitoring_{endpoint}"] = result
            
            if result["success"]:
                success_count += 1
                data_count = len(result["data"]) if isinstance(result["data"], list) else 1
                self.log(f"✓ {description}: {data_count} records found")
            else:
                self.log(f"✗ {description}: Failed - {result.get('error', 'Unknown error')}")
        
        self.log(f"Monitoring features tests: {success_count}/{len(monitoring_tests)} successful")
        return success_count >= len(monitoring_tests) // 2
    
    def test_policy_system(self) -> bool:
        """Test policy system via API"""
        self.log("=== PHASE 4: TEST POLICY SYSTEM ===")
        
        if not self.real_agent_id:
            self.log("No real agent ID available", "ERROR")
            return False
            
        # Test 1: Create test policy
        self.log("Testing POST /api/policies/ - Create test policy")
        test_policy = {
            "name": f"API Test Policy {datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "description": "Test policy created via API",
            "rules": {
                "screenshot_interval": 300,
                "application_monitoring": True,
                "website_monitoring": True,
                "file_monitoring": True,
                "keystroke_monitoring": False,
                "mouse_monitoring": False
            },
            "enforcement_level": "medium"
        }
        result = self.make_request("POST", "/api/policies/", json=test_policy)
        self.test_results["policy_creation"] = result
        
        policy_id = None
        if result["success"] and "id" in result["data"]:
            policy_id = result["data"]["id"]
            self.log(f"✓ Test policy created with ID: {policy_id}")
        else:
            self.log(f"✗ Policy creation failed: {result.get('error', 'Unknown error')}")
        
        # Test 2: Assign policy to agent
        if policy_id:
            self.log(f"Testing POST /api/agents/{self.real_agent_id}/assign-policy")
            assign_data = {"policy_id": policy_id}
            result = self.make_request("POST", f"/api/agents/{self.real_agent_id}/assign-policy", 
                                     json=assign_data)
            self.test_results["policy_assignment"] = result
            
            if result["success"]:
                self.log("✓ Policy assigned to agent successfully")
            else:
                self.log(f"✗ Policy assignment failed: {result.get('error', 'Unknown error')}")
        
        # Test 3: Check policy status
        self.log(f"Testing GET /api/agents/{self.real_agent_id}/policy-status")
        result = self.make_request("GET", f"/api/agents/{self.real_agent_id}/policy-status")
        self.test_results["policy_status"] = result
        
        # Test 4: Check policy compliance
        self.log(f"Testing GET /api/monitoring/compliance?agent_id={self.real_agent_id}")
        result = self.make_request("GET", f"/api/monitoring/compliance?agent_id={self.real_agent_id}")
        self.test_results["policy_compliance"] = result
        
        # Check results
        success_count = sum(1 for r in [self.test_results["policy_creation"],
                                      self.test_results["policy_assignment"],
                                      self.test_results["policy_status"],
                                      self.test_results["policy_compliance"]] if r["success"])
        
        self.log(f"Policy system tests: {success_count}/4 successful")
        return success_count >= 2
    
    def test_realtime_data_flow(self) -> bool:
        """Test real-time data flow via WebSocket and API"""
        self.log("=== PHASE 5: TEST REAL-TIME DATA FLOW ===")
        
        if not self.real_agent_id:
            self.log("No real agent ID available", "ERROR")
            return False
            
        # Test 1: WebSocket connection
        self.log(f"Testing WebSocket connection: {self.ws_url}")
        ws_success = self.test_websocket_connection()
        self.test_results["websocket_connection"] = {"success": ws_success}
        
        # Test 2: Real-time data API
        self.log(f"Testing GET /api/monitoring/realtime?agent_id={self.real_agent_id}")
        result = self.make_request("GET", f"/api/monitoring/realtime?agent_id={self.real_agent_id}")
        self.test_results["realtime_data"] = result
        
        # Test 3: Data streaming API
        self.log(f"Testing GET /api/monitoring/stream?agent_id={self.real_agent_id}")
        result = self.make_request("GET", f"/api/monitoring/stream?agent_id={self.real_agent_id}")
        self.test_results["data_streaming"] = result
        
        # Test 4: Live activity feed
        self.log(f"Testing GET /api/monitoring/activity?agent_id={self.real_agent_id}")
        result = self.make_request("GET", f"/api/monitoring/activity?agent_id={self.real_agent_id}")
        self.test_results["activity_feed"] = result
        
        # Check results
        success_count = sum(1 for r in [self.test_results["websocket_connection"],
                                      self.test_results["realtime_data"],
                                      self.test_results["data_streaming"],
                                      self.test_results["activity_feed"]] if r["success"])
        
        self.log(f"Real-time data flow tests: {success_count}/4 successful")
        return success_count >= 2
    
    def test_websocket_connection(self) -> bool:
        """Test WebSocket connection"""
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
            
            # Run WebSocket for 5 seconds
            ws_thread = threading.Thread(target=ws.run_forever)
            ws_thread.daemon = True
            ws_thread.start()
            
            time.sleep(5)
            ws.close()
            
            return self.ws_connected and len(self.ws_messages) > 0
            
        except Exception as e:
            self.log(f"WebSocket test failed: {e}", "ERROR")
            return False
    
    def test_dashboard_integration(self) -> bool:
        """Test dashboard integration via API"""
        self.log("=== PHASE 6: TEST DASHBOARD INTEGRATION ===")
        
        dashboard_tests = [
            ("/api/dashboard/overview", "Dashboard overview"),
            ("/api/dashboard/agents", "Agent list"),
            ("/api/dashboard/monitoring", "Monitoring summary"),
            ("/api/dashboard/policies", "Policy summary"),
            ("/api/dashboard/realtime", "Real-time updates")
        ]
        
        success_count = 0
        for endpoint, description in dashboard_tests:
            self.log(f"Testing GET {endpoint} - {description}")
            result = self.make_request("GET", endpoint)
            self.test_results[f"dashboard_{endpoint.split('/')[-1]}"] = result
            
            if result["success"]:
                success_count += 1
                self.log(f"✓ {description}: Data retrieved successfully")
            else:
                self.log(f"✗ {description}: Failed - {result.get('error', 'Unknown error')}")
        
        self.log(f"Dashboard integration tests: {success_count}/{len(dashboard_tests)} successful")
        return success_count >= len(dashboard_tests) // 2
    
    def test_comprehensive_api(self) -> bool:
        """Test comprehensive API functionality"""
        self.log("=== PHASE 7: COMPREHENSIVE API TESTING ===")
        
        # Test error handling
        self.log("Testing error handling - Invalid agent ID")
        result = self.make_request("GET", "/api/agents/invalid_id/status")
        self.test_results["error_handling"] = result
        
        # Test authentication (if implemented)
        self.log("Testing authentication - Unauthorized request")
        result = self.make_request("GET", "/api/agents/", headers={"Authorization": "Bearer invalid_token"})
        self.test_results["authentication"] = result
        
        # Test concurrent requests
        self.log("Testing concurrent requests")
        import concurrent.futures
        
        def make_concurrent_request():
            return self.make_request("GET", f"/api/agents/{self.real_agent_id}/status")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(make_concurrent_request) for _ in range(5)]
            concurrent_results = [future.result() for future in concurrent.futures.as_completed(futures)]
        
        self.test_results["concurrent_requests"] = {
            "success": all(r["success"] for r in concurrent_results),
            "results": concurrent_results
        }
        
        # Test performance
        self.log("Testing performance - Response times")
        start_time = time.time()
        result = self.make_request("GET", f"/api/agents/{self.real_agent_id}/status")
        response_time = time.time() - start_time
        
        self.test_results["performance"] = {
            "response_time": response_time,
            "success": result["success"],
            "acceptable": response_time < 2.0  # Less than 2 seconds
        }
        
        self.log(f"Performance test: {response_time:.3f}s response time")
        
        return True
    
    def generate_final_report(self) -> Dict[str, Any]:
        """Generate comprehensive final report"""
        self.log("=== PHASE 8: GENERATING FINAL REPORT ===")
        
        report = {
            "test_timestamp": datetime.now().isoformat(),
            "discovered_agents": self.discovered_agents,
            "real_agent_id": self.real_agent_id,
            "test_results": self.test_results,
            "summary": {
                "total_tests": len(self.test_results),
                "successful_tests": sum(1 for r in self.test_results.values() if r.get("success", False)),
                "failed_tests": sum(1 for r in self.test_results.values() if not r.get("success", False)),
                "websocket_messages": len(self.ws_messages),
                "production_ready": False
            },
            "recommendations": [],
            "issues": []
        }
        
        # Calculate success rate
        success_rate = report["summary"]["successful_tests"] / report["summary"]["total_tests"] if report["summary"]["total_tests"] > 0 else 0
        report["summary"]["success_rate"] = success_rate
        
        # Determine production readiness
        if success_rate >= 0.8 and self.real_agent_id and len(self.discovered_agents) > 0:
            report["summary"]["production_ready"] = True
            report["recommendations"].append("System appears production-ready with high success rate")
        else:
            report["summary"]["production_ready"] = False
            report["issues"].append("System not production-ready due to low success rate or missing components")
        
        # Add specific recommendations
        if not self.real_agent_id:
            report["issues"].append("No real agent discovered - check agent deployment")
        
        if not self.ws_connected:
            report["issues"].append("WebSocket connection failed - check WebSocket server")
        
        if report["summary"]["failed_tests"] > 0:
            report["recommendations"].append("Review failed tests and fix underlying issues")
        
        # Log summary
        self.log("=== FINAL TEST SUMMARY ===")
        self.log(f"Discovered Agents: {len(self.discovered_agents)}")
        self.log(f"Real Agent ID: {self.real_agent_id}")
        self.log(f"Total Tests: {report['summary']['total_tests']}")
        self.log(f"Successful Tests: {report['summary']['successful_tests']}")
        self.log(f"Failed Tests: {report['summary']['failed_tests']}")
        self.log(f"Success Rate: {success_rate:.2%}")
        self.log(f"Production Ready: {report['summary']['production_ready']}")
        self.log(f"WebSocket Messages: {len(self.ws_messages)}")
        
        if report["issues"]:
            self.log("Issues Found:")
            for issue in report["issues"]:
                self.log(f"  - {issue}", "ERROR")
        
        if report["recommendations"]:
            self.log("Recommendations:")
            for rec in report["recommendations"]:
                self.log(f"  - {rec}")
        
        return report
    
    def run_complete_test(self) -> Dict[str, Any]:
        """Run complete test suite"""
        self.log("Starting Real Windows Agent API-Only Test Suite")
        self.log("=" * 60)
        
        try:
            # Phase 1: Auto-discover agents
            if not self.test_agent_discovery():
                self.log("Agent discovery failed - cannot proceed", "ERROR")
                return self.generate_final_report()
            
            # Phase 2: Test core functionality
            self.test_agent_core_functionality()
            
            # Phase 3: Test monitoring features
            self.test_monitoring_features()
            
            # Phase 4: Test policy system
            self.test_policy_system()
            
            # Phase 5: Test real-time data flow
            self.test_realtime_data_flow()
            
            # Phase 6: Test dashboard integration
            self.test_dashboard_integration()
            
            # Phase 7: Test comprehensive API
            self.test_comprehensive_api()
            
            # Phase 8: Generate final report
            report = self.generate_final_report()
            
            # Save report to file
            report_file = f"real_agent_api_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2)
            
            self.log(f"Test report saved to: {report_file}")
            self.log("Real Windows Agent API-Only Test Suite completed!")
            
            return report
            
        except Exception as e:
            self.log(f"Test suite failed with error: {e}", "ERROR")
            return self.generate_final_report()

def main():
    """Main function to run the test suite"""
    print("Real Windows Agent API-Only Test Suite")
    print("=" * 50)
    print("This test suite will:")
    print("- Auto-discover online agents")
    print("- Test real agent functionality via API only")
    print("- Test monitoring features")
    print("- Test policy system")
    print("- Test real-time data flow")
    print("- Test dashboard integration")
    print("- Generate comprehensive report")
    print("=" * 50)
    
    tester = RealAgentAPITester()
    report = tester.run_complete_test()
    
    print("\n" + "=" * 50)
    print("TEST COMPLETED")
    print("=" * 50)
    print(f"Success Rate: {report['summary']['success_rate']:.2%}")
    print(f"Production Ready: {report['summary']['production_ready']}")
    print(f"Real Agent ID: {report['real_agent_id']}")
    print(f"Discovered Agents: {len(report['discovered_agents'])}")

if __name__ == "__main__":
    main()
