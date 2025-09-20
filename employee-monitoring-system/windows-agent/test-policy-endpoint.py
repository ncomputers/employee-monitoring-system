#!/usr/bin/env python3
"""
Test the policy endpoint with correct agent ID
"""

import requests
import json

def get_agent_id():
    """Get the first agent's integer ID"""
    try:
        response = requests.get("http://localhost:8000/api/agents/")
        if response.status_code == 200:
            agents = response.json()
            if agents:
                agent = agents[0]
                print(f"Using agent: {agent['agent_id']} (ID: {agent['id']})")
                return agent['id'], agent['agent_id']
        return None, None
    except Exception as e:
        print(f"Error getting agents: {e}")
        return None, None

def assign_policy_to_agent(agent_id, policy_id):
    """Assign policy to agent using integer ID"""
    url = f"http://localhost:8000/api/agents/{agent_id}"
    
    agent_data = {
        "policy_id": policy_id
    }
    
    try:
        response = requests.put(url, json=agent_data)
        if response.status_code == 200:
            print(f"✅ Policy {policy_id} assigned to agent {agent_id}")
            return True
        else:
            print(f"❌ Failed to assign policy: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error assigning policy: {e}")
        return False

def test_policy_endpoint(agent_string_id):
    """Test the policy endpoint using agent string ID"""
    url = f"http://localhost:8000/api/agents/{agent_string_id}/policy"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            policy = response.json()
            print(f"✅ Policy fetched successfully!")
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

if __name__ == "__main__":
    print("🚀 Testing Windows Agent Policy Endpoint")
    print("=" * 50)
    
    # Get agent info
    agent_id, agent_string_id = get_agent_id()
    if not agent_id:
        print("❌ No agents found")
        exit(1)
    
    # Create policy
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
    
    try:
        response = requests.post("http://localhost:8000/api/policies/", json=policy_data)
        if response.status_code == 200:
            policy = response.json()
            policy_id = policy['id']
            print(f"✅ Policy created: {policy['name']} (ID: {policy_id})")
        else:
            print(f"❌ Failed to create policy: {response.status_code}")
            print(f"Response: {response.text}")
            exit(1)
    except Exception as e:
        print(f"❌ Error creating policy: {e}")
        exit(1)
    
    print()
    
    # Assign policy to agent
    if assign_policy_to_agent(agent_id, policy_id):
        print()
        
        # Test policy endpoint
        test_policy_endpoint(agent_string_id)
    
    print("\n✅ Test completed!")

