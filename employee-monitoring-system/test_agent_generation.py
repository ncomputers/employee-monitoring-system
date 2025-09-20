#!/usr/bin/env python3
"""
Test script for the agent generation system
"""

import requests
import json
import time
import os
from pathlib import Path

# Configuration
BASE_URL = "http://localhost:8000"
USERNAME = "admin"
PASSWORD = "admin123"

class AgentGenerationTester:
    def __init__(self):
        self.session = requests.Session()
        self.token = None
        self.base_url = BASE_URL
    
    def login(self):
        """Login to get authentication token"""
        print("🔐 Logging in...")
        
        login_data = {
            "username": USERNAME,
            "password": PASSWORD
        }
        
        response = self.session.post(f"{self.base_url}/api/auth/login", data=login_data)
        
        if response.status_code == 200:
            data = response.json()
            self.token = data["access_token"]
            self.session.headers.update({"Authorization": f"Bearer {self.token}"})
            print("✅ Login successful")
            return True
        else:
            print(f"❌ Login failed: {response.status_code} - {response.text}")
            return False
    
    def test_agent_generation(self):
        """Test the agent generation endpoint"""
        print("\n🚀 Testing agent generation...")
        
        generation_data = {
            "server_url": "http://localhost:8000",
            "agent_name": "TestAgent",
            "computer_name": "TestComputer",
            "version": "1.0.0",
            "capabilities": {
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": False,
                "track_screenshots": False,
                "track_file_access": False
            },
            "include_installer": True,
            "include_config": True
        }
        
        response = self.session.post(f"{self.base_url}/api/agents/generate", json=generation_data)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Agent generation successful")
            print(f"   Agent ID: {result.get('agent_id')}")
            print(f"   Generated files: {result.get('generated_files', [])}")
            print(f"   Download URLs: {result.get('download_urls', {})}")
            return result
        else:
            print(f"❌ Agent generation failed: {response.status_code} - {response.text}")
            return None
    
    def test_agent_download(self, agent_id, file_type):
        """Test downloading a specific agent file"""
        print(f"\n📥 Testing download of {file_type}...")
        
        response = self.session.get(f"{self.base_url}/api/agents/download/{agent_id}/{file_type}")
        
        if response.status_code == 200:
            print(f"✅ Download successful for {file_type}")
            print(f"   Content-Type: {response.headers.get('content-type')}")
            print(f"   Content-Length: {len(response.content)} bytes")
            return response.content
        else:
            print(f"❌ Download failed for {file_type}: {response.status_code} - {response.text}")
            return None
    
    def test_agent_templates(self):
        """Test getting available agent templates"""
        print("\n📋 Testing agent templates...")
        
        response = self.session.get(f"{self.base_url}/api/agents/templates")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Templates retrieved successfully")
            print(f"   Available templates: {len(result.get('templates', []))}")
            for template in result.get('templates', []):
                print(f"   - {template.get('name')}.{template.get('type')} ({template.get('size')} bytes)")
            return result
        else:
            print(f"❌ Templates retrieval failed: {response.status_code} - {response.text}")
            return None
    
    def test_agents_list(self):
        """Test getting the list of agents"""
        print("\n📊 Testing agents list...")
        
        response = self.session.get(f"{self.base_url}/api/agents")
        
        if response.status_code == 200:
            agents = response.json()
            print(f"✅ Agents list retrieved successfully ({len(agents)} agents)")
            for agent in agents:
                print(f"   - {agent.get('name')} ({agent.get('agent_id')}) - {'Active' if agent.get('is_active') else 'Inactive'}")
            return agents
        else:
            print(f"❌ Agents list failed: {response.status_code} - {response.text}")
            return None
    
    def save_test_files(self, agent_id, files_data):
        """Save downloaded files for inspection"""
        print(f"\n💾 Saving test files for agent {agent_id}...")
        
        test_dir = Path("test_agent_files") / agent_id
        test_dir.mkdir(parents=True, exist_ok=True)
        
        for file_type, content in files_data.items():
            if content:
                file_path = test_dir / f"{file_type}.{self.get_file_extension(file_type)}"
                with open(file_path, 'wb') as f:
                    f.write(content)
                print(f"   Saved: {file_path}")
    
    def get_file_extension(self, file_type):
        """Get file extension for file type"""
        extensions = {
            "executable": "exe",
            "config": "json",
            "installer.bat": "bat",
            "installer.ps1": "ps1"
        }
        return extensions.get(file_type, "bin")
    
    def run_all_tests(self):
        """Run all tests"""
        print("🧪 Starting Agent Generation System Tests")
        print("=" * 50)
        
        # Login
        if not self.login():
            return False
        
        # Test templates
        self.test_agent_templates()
        
        # Test agent generation
        generation_result = self.test_agent_generation()
        if not generation_result:
            return False
        
        agent_id = generation_result.get('agent_id')
        if not agent_id:
            print("❌ No agent ID returned from generation")
            return False
        
        # Test file downloads
        files_data = {}
        file_types = ["executable", "config", "installer.bat", "installer.ps1"]
        
        for file_type in file_types:
            content = self.test_agent_download(agent_id, file_type)
            if content:
                files_data[file_type] = content
        
        # Save files for inspection
        if files_data:
            self.save_test_files(agent_id, files_data)
        
        # Test agents list
        self.test_agents_list()
        
        print("\n" + "=" * 50)
        print("🎉 All tests completed!")
        
        return True

def main():
    """Main test function"""
    tester = AgentGenerationTester()
    
    try:
        success = tester.run_all_tests()
        if success:
            print("\n✅ All tests passed successfully!")
            exit(0)
        else:
            print("\n❌ Some tests failed!")
            exit(1)
    except KeyboardInterrupt:
        print("\n⏹️ Tests interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n💥 Test error: {e}")
        exit(1)

if __name__ == "__main__":
    main()
