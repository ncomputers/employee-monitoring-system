#!/usr/bin/env python3
"""
Debug the policy endpoint issue
"""

import requests
import json

def debug_policy_endpoint():
    """Debug the policy endpoint step by step"""
    print("🔍 Debugging policy endpoint...")
    
    # Step 1: Get agent by string ID
    print("\n1. Getting agent by string ID...")
    try:
        response = requests.get("http://localhost:8000/api/agents/")
        agents = response.json()
        agent = next((a for a in agents if a['agent_id'] == 'AGENT_DESKTOP001_20240101_1234'), None)
        
        if agent:
            print(f"✅ Agent found: {agent['agent_id']}")
            print(f"   ID: {agent['id']}")
            print(f"   Policy ID: {agent['policy_id']}")
        else:
            print("❌ Agent not found")
            return
    except Exception as e:
        print(f"❌ Error getting agents: {e}")
        return
    
    # Step 2: Check if policy exists
    print("\n2. Checking if policy exists...")
    try:
        response = requests.get(f"http://localhost:8000/api/policies/{agent['policy_id']}")
        if response.status_code == 200:
            policy = response.json()
            print(f"✅ Policy found: {policy['name']}")
        else:
            print(f"❌ Policy not found: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Error getting policy: {e}")
        return
    
    # Step 3: Test the policy endpoint
    print("\n3. Testing policy endpoint...")
    try:
        response = requests.get(f"http://localhost:8000/api/agents/{agent['agent_id']}/policy")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            print("✅ Policy endpoint working!")
        else:
            print("❌ Policy endpoint failed")
    except Exception as e:
        print(f"❌ Error testing policy endpoint: {e}")
    
    # Step 4: Test with different agent
    print("\n4. Testing with different agent...")
    try:
        # Try with the first agent that has a policy
        agents_with_policy = [a for a in agents if a.get('policy_id')]
        if agents_with_policy:
            test_agent = agents_with_policy[0]
            print(f"Testing with agent: {test_agent['agent_id']} (policy_id: {test_agent['policy_id']})")
            
            response = requests.get(f"http://localhost:8000/api/agents/{test_agent['agent_id']}/policy")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.text}")
        else:
            print("No agents with policies found")
    except Exception as e:
        print(f"❌ Error testing with different agent: {e}")

if __name__ == "__main__":
    debug_policy_endpoint()

