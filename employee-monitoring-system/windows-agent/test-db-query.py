#!/usr/bin/env python3
"""
Test database query directly
"""

import requests
import json

def test_database_query():
    """Test the database query logic"""
    print("🔍 Testing database query logic...")
    
    # Test the exact query that should work
    agent_id = "AGENT_DESKTOP001_20240101_1234"
    
    # Step 1: Test agent query
    print(f"\n1. Testing agent query for: {agent_id}")
    try:
        # This should work based on the heartbeat endpoint
        response = requests.post(f"http://localhost:8000/api/agents/{agent_id}/heartbeat")
        print(f"Heartbeat status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Agent found by heartbeat endpoint")
        else:
            print(f"❌ Agent not found by heartbeat: {response.text}")
    except Exception as e:
        print(f"❌ Error testing heartbeat: {e}")
    
    # Step 2: Test policy query
    print(f"\n2. Testing policy query...")
    try:
        response = requests.get("http://localhost:8000/api/policies/11")
        print(f"Policy 11 status: {response.status_code}")
        if response.status_code == 200:
            print("✅ Policy found")
        else:
            print(f"❌ Policy not found: {response.text}")
    except Exception as e:
        print(f"❌ Error testing policy: {e}")
    
    # Step 3: Test the policy endpoint with debug info
    print(f"\n3. Testing policy endpoint with debug...")
    try:
        response = requests.get(f"http://localhost:8000/api/agents/{agent_id}/policy")
        print(f"Policy endpoint status: {response.status_code}")
        print(f"Response: {response.text}")
        
        # Check if it's a 404 with "Agent not found" or "No policy assigned"
        if response.status_code == 404:
            if "Agent not found" in response.text:
                print("❌ Issue: Agent not found in database query")
            elif "No policy assigned" in response.text:
                print("❌ Issue: No policy assigned to agent")
            elif "Policy not found" in response.text:
                print("❌ Issue: Policy not found in database query")
            else:
                print("❌ Issue: Unknown 404 error")
    except Exception as e:
        print(f"❌ Error testing policy endpoint: {e}")

if __name__ == "__main__":
    test_database_query()

