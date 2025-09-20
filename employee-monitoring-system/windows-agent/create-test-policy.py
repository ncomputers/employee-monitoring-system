#!/usr/bin/env python3
"""
Simple script to create a test policy for the Windows Agent
"""

import requests
import json

def create_test_policy():
    """Create a test policy"""
    url = "http://localhost:8000/api/policies/"
    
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
        response = requests.post(url, json=policy_data)
        if response.status_code == 200:
            policy = response.json()
            print(f"✅ Policy created successfully!")
            print(f"   ID: {policy['id']}")
            print(f"   Name: {policy['name']}")
            return policy['id']
        else:
            print(f"❌ Failed to create policy: {response.status_code}")
            print(f"Response: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error creating policy: {e}")
        return None

def assign_policy_to_agent(agent_id, policy_id):
    """Assign policy to agent"""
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

def test_policy_endpoint(agent_id):
    """Test the policy endpoint"""
    url = f"http://localhost:8000/api/agents/{agent_id}/policy"
    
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
    print("🚀 Creating test policy for Windows Agent")
    print("=" * 50)
    
    # Create policy
    policy_id = create_test_policy()
    if not policy_id:
        exit(1)
    
    print()
    
    # Assign to an existing agent
    agent_id = "AGENT_DESKTOP001_20240101_1234"
    if assign_policy_to_agent(agent_id, policy_id):
        print()
        
        # Test policy endpoint
        test_policy_endpoint(agent_id)
    
    print("\n✅ Test completed!")

