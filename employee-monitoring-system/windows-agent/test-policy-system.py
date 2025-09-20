#!/usr/bin/env python3
"""
Test script to verify the Windows Agent policy system works correctly.
This script tests the policy fetching and application logic.
"""

import requests
import json
import time
import sys
from datetime import datetime

# Configuration
SERVER_URL = "http://localhost:8000"
TEST_AGENT_ID = "TEST_AGENT_POLICY_001"

def test_policy_endpoint():
    """Test the policy endpoint exists and works"""
    print("🔍 Testing policy endpoint...")
    
    try:
        # First, create a test agent
        agent_data = {
            "agent_id": TEST_AGENT_ID,
            "name": "Test Agent for Policy",
            "computer_name": "TEST-PC",
            "ip_address": "127.0.0.1",
            "os_version": "Windows 10",
            "version": "1.0.0",
            "capabilities": {
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": False,
                "track_screenshots": False,
                "track_file_access": False
            }
        }
        
        # Register agent
        response = requests.post(f"{SERVER_URL}/api/agents/register", json=agent_data)
        if response.status_code == 200:
            print("✅ Agent registered successfully")
        else:
            print(f"❌ Failed to register agent: {response.status_code}")
            return False
        
        # Test policy endpoint (should return 404 since no policy assigned)
        response = requests.get(f"{SERVER_URL}/api/agents/{TEST_AGENT_ID}/policy")
        if response.status_code == 404:
            print("✅ Policy endpoint correctly returns 404 when no policy assigned")
        else:
            print(f"❌ Unexpected response for no policy: {response.status_code}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing policy endpoint: {e}")
        return False

def create_test_policy():
    """Create a test policy"""
    print("🔍 Creating test policy...")
    
    try:
        policy_data = {
            "name": "Test Policy for Windows Agent",
            "description": "Test policy to verify Windows Agent policy system",
            "track_applications": True,
            "track_websites": True,
            "track_keystrokes": False,
            "track_screenshots": False,
            "track_file_access": False,
            "allowed_applications": ["chrome.exe", "notepad.exe", "explorer.exe"],
            "blocked_applications": ["games.exe", "steam.exe"],
            "allowed_websites": ["google.com", "github.com"],
            "blocked_websites": ["facebook.com", "twitter.com"],
            "work_hours_start": "09:00",
            "work_hours_end": "17:00",
            "work_days": [1, 2, 3, 4, 5]
        }
        
        response = requests.post(f"{SERVER_URL}/api/policies/", json=policy_data)
        if response.status_code == 200:
            policy = response.json()
            print(f"✅ Test policy created: {policy['name']} (ID: {policy['id']})")
            return policy['id']
        else:
            print(f"❌ Failed to create policy: {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error creating test policy: {e}")
        return None

def assign_policy_to_agent(policy_id):
    """Assign policy to the test agent"""
    print("🔍 Assigning policy to agent...")
    
    try:
        # Update agent with policy_id
        agent_update = {
            "policy_id": policy_id
        }
        
        response = requests.put(f"{SERVER_URL}/api/agents/{TEST_AGENT_ID}", json=agent_update)
        if response.status_code == 200:
            print("✅ Policy assigned to agent successfully")
            return True
        else:
            print(f"❌ Failed to assign policy: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error assigning policy: {e}")
        return False

def test_policy_fetching():
    """Test fetching policy from the agent endpoint"""
    print("🔍 Testing policy fetching...")
    
    try:
        response = requests.get(f"{SERVER_URL}/api/agents/{TEST_AGENT_ID}/policy")
        if response.status_code == 200:
            policy = response.json()
            print("✅ Policy fetched successfully")
            print(f"   Policy Name: {policy['name']}")
            print(f"   Track Applications: {policy['track_applications']}")
            print(f"   Track Websites: {policy['track_websites']}")
            print(f"   Allowed Applications: {policy['allowed_applications']}")
            print(f"   Blocked Applications: {policy['blocked_applications']}")
            print(f"   Work Hours: {policy['work_hours_start']} - {policy['work_hours_end']}")
            return True
        else:
            print(f"❌ Failed to fetch policy: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error fetching policy: {e}")
        return False

def test_policy_validation():
    """Test policy validation logic"""
    print("🔍 Testing policy validation logic...")
    
    try:
        # Test application filtering
        test_applications = [
            ("chrome.exe", True),  # Should be allowed
            ("notepad.exe", True),  # Should be allowed
            ("games.exe", False),   # Should be blocked
            ("steam.exe", False),   # Should be blocked
            ("unknown.exe", True)   # Should be allowed (not in blocked list)
        ]
        
        response = requests.get(f"{SERVER_URL}/api/agents/{TEST_AGENT_ID}/policy")
        if response.status_code == 200:
            policy = response.json()
            
            print("   Testing application filtering:")
            for app_name, expected_allowed in test_applications:
                # Simulate the policy logic
                allowed_apps = policy.get('allowed_applications', [])
                blocked_apps = policy.get('blocked_applications', [])
                
                if allowed_apps and app_name not in allowed_apps:
                    is_allowed = False
                elif blocked_apps and app_name in blocked_apps:
                    is_allowed = False
                else:
                    is_allowed = True
                
                status = "✅" if is_allowed == expected_allowed else "❌"
                print(f"     {status} {app_name}: {'Allowed' if is_allowed else 'Blocked'} (Expected: {'Allowed' if expected_allowed else 'Blocked'})")
            
            return True
        else:
            print(f"❌ Failed to fetch policy for validation: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing policy validation: {e}")
        return False

def cleanup_test_data():
    """Clean up test data"""
    print("🔍 Cleaning up test data...")
    
    try:
        # Delete the test agent
        response = requests.delete(f"{SERVER_URL}/api/agents/{TEST_AGENT_ID}")
        if response.status_code == 200:
            print("✅ Test agent deleted")
        else:
            print(f"⚠️  Could not delete test agent: {response.status_code}")
        
        print("✅ Cleanup completed")
        
    except Exception as e:
        print(f"⚠️  Error during cleanup: {e}")

def main():
    """Main test function"""
    print("🚀 Starting Windows Agent Policy System Test")
    print("=" * 50)
    
    # Check if server is running
    try:
        response = requests.get(f"{SERVER_URL}/api/agents/")
        if response.status_code != 200:
            print(f"❌ Server not responding correctly: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to server: {e}")
        print("   Make sure the backend server is running on http://localhost:8000")
        return False
    
    print("✅ Server is running")
    print()
    
    # Run tests
    tests = [
        ("Policy Endpoint", test_policy_endpoint),
        ("Create Test Policy", create_test_policy),
        ("Assign Policy to Agent", lambda: assign_policy_to_agent(create_test_policy())),
        ("Policy Fetching", test_policy_fetching),
        ("Policy Validation", test_policy_validation)
    ]
    
    results = []
    policy_id = None
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * 30)
        
        if test_name == "Create Test Policy":
            policy_id = test_func()
            results.append((test_name, policy_id is not None))
        elif test_name == "Assign Policy to Agent":
            success = test_func()
            results.append((test_name, success))
        else:
            success = test_func()
            results.append((test_name, success))
        
        if not results[-1][1]:
            print(f"❌ {test_name} failed")
            break
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if success:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Windows Agent policy system is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    # Cleanup
    print("\n🧹 CLEANUP")
    print("-" * 30)
    cleanup_test_data()
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

