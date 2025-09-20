#!/usr/bin/env python3
"""
Debug the agent_policies endpoint
"""

import requests
import json

def debug_agent_policies():
    """Debug the agent_policies endpoint"""
    print("🔍 Debugging agent_policies endpoint...")
    
    # Test the agent_policies endpoint
    print("\n1. Testing agent_policies endpoint...")
    try:
        response = requests.get("http://localhost:8000/api/agents/1/policy")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✅ Agent policies endpoint working!")
        else:
            print("❌ Agent policies endpoint failed")
    except Exception as e:
        print(f"❌ Error testing agent_policies: {e}")
    
    # Test the policy endpoint directly
    print("\n2. Testing policy endpoint directly...")
    try:
        response = requests.get("http://localhost:8000/api/policies/11")
        print(f"Policy 11 status: {response.status_code}")
        if response.status_code == 200:
            policy = response.json()
            print(f"Policy name: {policy['name']}")
        else:
            print(f"Policy 11 error: {response.text}")
    except Exception as e:
        print(f"❌ Error testing policy: {e}")
    
    # Test agent endpoint
    print("\n3. Testing agent endpoint...")
    try:
        response = requests.get("http://localhost:8000/api/agents/1")
        print(f"Agent 1 status: {response.status_code}")
        if response.status_code == 200:
            agent = response.json()
            print(f"Agent name: {agent['name']}")
            print(f"Agent policy_id: {agent['policy_id']}")
        else:
            print(f"Agent 1 error: {response.text}")
    except Exception as e:
        print(f"❌ Error testing agent: {e}")

if __name__ == "__main__":
    debug_agent_policies()

