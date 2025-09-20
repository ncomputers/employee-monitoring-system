#!/usr/bin/env python3
"""
Comprehensive API Testing Script
Tests all API endpoints and creates a comprehensive dashboard
"""

import requests
import json
import time
import sys
from datetime import datetime

# API Base URL
BASE_URL = "http://localhost:8000"

def test_endpoint(method, endpoint, data=None, expected_status=200):
    """Test a single API endpoint"""
    url = f"{BASE_URL}{endpoint}"
    try:
        if method.upper() == "GET":
            response = requests.get(url, timeout=10)
        elif method.upper() == "POST":
            response = requests.post(url, json=data, timeout=10)
        elif method.upper() == "PUT":
            response = requests.put(url, json=data, timeout=10)
        elif method.upper() == "DELETE":
            response = requests.delete(url, timeout=10)
        
        success = response.status_code == expected_status
        return {
            "success": success,
            "status_code": response.status_code,
            "data": response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text,
            "error": None
        }
    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "status_code": None,
            "data": None,
            "error": str(e)
        }

def run_comprehensive_api_tests():
    """Run comprehensive API tests"""
    print("🚀 Starting Comprehensive API Testing...")
    print("=" * 60)
    
    # Test results storage
    test_results = {
        "timestamp": datetime.now().isoformat(),
        "total_tests": 0,
        "passed_tests": 0,
        "failed_tests": 0,
        "results": []
    }
    
    # Define all API endpoints to test
    api_tests = [
        # Health and basic endpoints
        ("GET", "/health", None, 200),
        ("GET", "/", None, 200),
        
        # Authentication endpoints
        ("POST", "/api/auth/register", {
            "username": "test_user",
            "email": "test@example.com",
            "password": "test_password"
        }, 200),
        
        # Agent endpoints
        ("GET", "/api/agents/", None, 200),
        ("POST", "/api/agents/", {
            "agent_id": "TEST_AGENT_API",
            "name": "Test Agent API",
            "computer_name": "TEST-PC-API",
            "ip_address": "192.168.1.200",
            "os_version": "Windows 10",
            "version": "1.0.0"
        }, 200),
        ("GET", "/api/agents/templates", None, 200),
        ("GET", "/api/agents/download/config", None, 200),
        
        # Policy endpoints
        ("GET", "/api/policies/", None, 200),
        ("POST", "/api/policies/", {
            "name": "Test Policy API",
            "description": "Test policy created via API",
            "monitoring_level": "basic",
            "track_applications": True,
            "track_websites": True,
            "track_keystrokes": False,
            "track_screenshots": False,
            "work_hours_start": "09:00",
            "work_hours_end": "17:00",
            "work_days": [1, 2, 3, 4, 5],
            "is_active": True
        }, 200),
        ("GET", "/api/policies/templates/", None, 200),
        
        # Monitoring endpoints
        ("GET", "/api/monitoring/data/1", None, 200),  # Assuming agent ID 1 exists
        ("POST", "/api/monitoring/data", {
            "agent_id": 1,
            "data_type": "test",
            "data": {"test": "data"},
            "timestamp": datetime.now().isoformat()
        }, 200),
    ]
    
    # Run all tests
    for method, endpoint, data, expected_status in api_tests:
        test_results["total_tests"] += 1
        print(f"Testing {method} {endpoint}...")
        
        result = test_endpoint(method, endpoint, data, expected_status)
        test_results["results"].append({
            "method": method,
            "endpoint": endpoint,
            "expected_status": expected_status,
            "result": result
        })
        
        if result["success"]:
            test_results["passed_tests"] += 1
            print(f"✅ PASSED - Status: {result['status_code']}")
        else:
            test_results["failed_tests"] += 1
            print(f"❌ FAILED - Status: {result['status_code']}, Error: {result['error']}")
        
        time.sleep(0.5)  # Small delay between requests
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 API TEST SUMMARY")
    print("=" * 60)
    print(f"Total Tests: {test_results['total_tests']}")
    print(f"Passed: {test_results['passed_tests']}")
    print(f"Failed: {test_results['failed_tests']}")
    print(f"Success Rate: {(test_results['passed_tests'] / test_results['total_tests'] * 100):.1f}%")
    
    # Save results to file
    with open("api_test_results.json", "w") as f:
        json.dump(test_results, f, indent=2)
    
    print(f"\n📁 Results saved to: api_test_results.json")
    
    return test_results

if __name__ == "__main__":
    try:
        results = run_comprehensive_api_tests()
        if results["failed_tests"] == 0:
            print("\n🎉 All API tests passed! Ready to create dashboard.")
            sys.exit(0)
        else:
            print(f"\n⚠️  {results['failed_tests']} tests failed. Check the results above.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Testing interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        sys.exit(1)
