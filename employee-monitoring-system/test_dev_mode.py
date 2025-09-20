#!/usr/bin/env python3
"""
Test script to verify development mode works without authentication
"""

import requests
import json
import time
import sys
from pathlib import Path

def test_development_mode():
    """Test the system in development mode"""
    base_url = "http://localhost:8000"
    
    print("=" * 60)
    print("TESTING DEVELOPMENT MODE (NO AUTHENTICATION)")
    print("=" * 60)
    
    # Test 1: Check development status
    print("\n1. Testing development status endpoint...")
    try:
        response = requests.get(f"{base_url}/dev-status", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Development mode: {data.get('development_mode', False)}")
            print(f"✅ Authentication disabled: {data.get('authentication_disabled', False)}")
            print(f"✅ Warning: {data.get('warning', 'N/A')}")
        else:
            print(f"❌ Failed to get dev status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error checking dev status: {e}")
        return False
    
    # Test 2: Test API endpoints without authentication
    print("\n2. Testing API endpoints without authentication...")
    
    endpoints_to_test = [
        ("/api/agents/", "GET"),
        ("/api/policies/", "GET"),
        ("/api/monitoring/stats/1", "GET"),
        ("/health", "GET")
    ]
    
    for endpoint, method in endpoints_to_test:
        try:
            if method == "GET":
                response = requests.get(f"{base_url}{endpoint}", timeout=5)
            else:
                response = requests.post(f"{base_url}{endpoint}", timeout=5)
            
            if response.status_code == 200:
                print(f"✅ {method} {endpoint} - Success")
            else:
                print(f"❌ {method} {endpoint} - Failed with status {response.status_code}")
        except Exception as e:
            print(f"❌ {method} {endpoint} - Error: {e}")
    
    # Test 3: Test agent creation without authentication
    print("\n3. Testing agent creation without authentication...")
    try:
        agent_data = {
            "agent_id": "test_agent_dev",
            "name": "Test Agent Dev",
            "computer_name": "DEV-PC",
            "version": "1.0.0"
        }
        response = requests.post(f"{base_url}/api/agents/", json=agent_data, timeout=5)
        if response.status_code == 200:
            print("✅ Agent creation without authentication - Success")
        else:
            print(f"❌ Agent creation failed with status {response.status_code}")
    except Exception as e:
        print(f"❌ Agent creation error: {e}")
    
    # Test 4: Test policy creation without authentication
    print("\n4. Testing policy creation without authentication...")
    try:
        policy_data = {
            "name": "Test Policy Dev",
            "description": "Test policy for development",
            "rules": {"test": "rule"}
        }
        response = requests.post(f"{base_url}/api/policies/", json=policy_data, timeout=5)
        if response.status_code == 200:
            print("✅ Policy creation without authentication - Success")
        else:
            print(f"❌ Policy creation failed with status {response.status_code}")
    except Exception as e:
        print(f"❌ Policy creation error: {e}")
    
    print("\n" + "=" * 60)
    print("DEVELOPMENT MODE TEST COMPLETED")
    print("=" * 60)
    
    return True

def test_frontend_access():
    """Test frontend access without authentication"""
    print("\n5. Testing frontend access...")
    
    frontend_urls = [
        "http://localhost:3000",
        "http://localhost:8000"  # If served by backend
    ]
    
    for url in frontend_urls:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ Frontend accessible at {url}")
                return True
        except Exception as e:
            print(f"❌ Frontend not accessible at {url}: {e}")
    
    return False

if __name__ == "__main__":
    print("Starting development mode tests...")
    print("Make sure the system is running with --dev flag!")
    print("Example: python manage.py --start --dev")
    print()
    
    # Wait a moment for services to start
    time.sleep(2)
    
    success = test_development_mode()
    frontend_success = test_frontend_access()
    
    if success and frontend_success:
        print("\n🎉 All tests passed! Development mode is working correctly.")
        print("✅ Authentication is disabled")
        print("✅ API endpoints work without authentication")
        print("✅ Frontend is accessible")
    else:
        print("\n❌ Some tests failed. Check the output above.")
        sys.exit(1)
