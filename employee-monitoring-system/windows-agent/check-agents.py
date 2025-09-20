#!/usr/bin/env python3
"""
Check available agents
"""

import requests

def check_agents():
    """Check available agents"""
    try:
        response = requests.get("http://localhost:8000/api/agents/")
        if response.status_code == 200:
            agents = response.json()
            print(f"Found {len(agents)} agents:")
            for i, agent in enumerate(agents[:5]):
                print(f"  {i+1}. ID: {agent['id']}, Name: {agent['name']}, Policy ID: {agent.get('policy_id', 'None')}")
            return agents
        else:
            print(f"Failed to get agents: {response.status_code}")
            return []
    except Exception as e:
        print(f"Error getting agents: {e}")
        return []

if __name__ == "__main__":
    check_agents()

