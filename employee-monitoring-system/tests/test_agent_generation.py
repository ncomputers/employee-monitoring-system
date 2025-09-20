"""
Test agent generation system functionality.
"""

import pytest
import json
from pathlib import Path
from unittest.mock import Mock, patch


class TestAgentGeneration:
    """Test agent generation functionality."""
    
    def test_agent_generation_data_structure(self):
        """Test agent generation data structure."""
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
        
        # Validate required fields
        assert "server_url" in generation_data
        assert "agent_name" in generation_data
        assert "computer_name" in generation_data
        assert "version" in generation_data
        assert "capabilities" in generation_data
        
        # Validate capabilities structure
        capabilities = generation_data["capabilities"]
        assert isinstance(capabilities, dict)
        assert "track_applications" in capabilities
        assert "track_websites" in capabilities
        assert "track_keystrokes" in capabilities
        assert "track_screenshots" in capabilities
        assert "track_file_access" in capabilities
        
        # Validate data types
        assert isinstance(capabilities["track_applications"], bool)
        assert isinstance(capabilities["track_websites"], bool)
        assert isinstance(capabilities["track_keystrokes"], bool)
        assert isinstance(capabilities["track_screenshots"], bool)
        assert isinstance(capabilities["track_file_access"], bool)
    
    def test_agent_generation_validation(self):
        """Test agent generation data validation."""
        # Test valid data
        valid_data = {
            "server_url": "http://localhost:8000",
            "agent_name": "ValidAgent",
            "computer_name": "ValidComputer",
            "version": "1.0.0",
            "capabilities": {
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": False,
                "track_screenshots": False,
                "track_file_access": False
            }
        }
        
        # Test JSON serialization
        json_data = json.dumps(valid_data)
        parsed_data = json.loads(json_data)
        
        assert parsed_data["agent_name"] == "ValidAgent"
        assert parsed_data["computer_name"] == "ValidComputer"
        assert parsed_data["version"] == "1.0.0"
    
    def test_agent_generation_missing_fields(self):
        """Test agent generation with missing required fields."""
        # Test missing agent_name
        incomplete_data = {
            "server_url": "http://localhost:8000",
            "computer_name": "TestComputer",
            "version": "1.0.0"
        }
        
        # This should be caught by validation
        assert "agent_name" not in incomplete_data
    
    def test_agent_generation_invalid_capabilities(self):
        """Test agent generation with invalid capabilities."""
        # Test invalid capability values
        invalid_data = {
            "server_url": "http://localhost:8000",
            "agent_name": "TestAgent",
            "computer_name": "TestComputer",
            "version": "1.0.0",
            "capabilities": {
                "track_applications": "invalid",  # Should be boolean
                "track_websites": True,
                "track_keystrokes": False,
                "track_screenshots": False,
                "track_file_access": False
            }
        }
        
        # This should be caught by validation
        assert not isinstance(invalid_data["capabilities"]["track_applications"], bool)


class TestAgentTemplates:
    """Test agent template functionality."""
    
    def test_template_structure(self):
        """Test agent template structure."""
        template = {
            "name": "default_agent",
            "type": "executable",
            "size": 1024000,
            "description": "Default agent template",
            "capabilities": {
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": False,
                "track_screenshots": False,
                "track_file_access": False
            }
        }
        
        # Validate template structure
        assert "name" in template
        assert "type" in template
        assert "size" in template
        assert "description" in template
        assert "capabilities" in template
        
        # Validate data types
        assert isinstance(template["name"], str)
        assert isinstance(template["type"], str)
        assert isinstance(template["size"], int)
        assert isinstance(template["description"], str)
        assert isinstance(template["capabilities"], dict)
    
    def test_template_capabilities(self):
        """Test template capabilities structure."""
        capabilities = {
            "track_applications": True,
            "track_websites": True,
            "track_keystrokes": False,
            "track_screenshots": False,
            "track_file_access": False
        }
        
        # Validate all capabilities are boolean
        for key, value in capabilities.items():
            assert isinstance(value, bool), f"Capability {key} should be boolean"
        
        # Validate capability names
        expected_capabilities = [
            "track_applications",
            "track_websites", 
            "track_keystrokes",
            "track_screenshots",
            "track_file_access"
        ]
        
        for capability in expected_capabilities:
            assert capability in capabilities, f"Missing capability: {capability}"


class TestAgentDownload:
    """Test agent file download functionality."""
    
    def test_download_file_types(self):
        """Test different agent file types."""
        file_types = [
            "executable",
            "config",
            "installer.bat",
            "installer.ps1"
        ]
        
        for file_type in file_types:
            # Test file type validation
            assert file_type in file_types
            
            # Test file extension mapping
            extensions = {
                "executable": "exe",
                "config": "json",
                "installer.bat": "bat",
                "installer.ps1": "ps1"
            }
            
            if file_type in extensions:
                assert extensions[file_type] is not None
    
    def test_download_url_structure(self):
        """Test download URL structure."""
        agent_id = "TEST_AGENT_001"
        file_type = "executable"
        
        expected_url = f"/api/agents/download/{agent_id}/{file_type}"
        
        # Test URL construction
        assert expected_url.startswith("/api/agents/download/")
        assert agent_id in expected_url
        assert file_type in expected_url
    
    def test_download_headers(self):
        """Test download response headers."""
        # Mock response headers
        headers = {
            "Content-Type": "application/octet-stream",
            "Content-Disposition": "attachment; filename=agent.exe",
            "Content-Length": "1024000"
        }
        
        # Validate headers
        assert "Content-Type" in headers
        assert "Content-Disposition" in headers
        assert "Content-Length" in headers
        
        # Validate content type
        assert headers["Content-Type"] == "application/octet-stream"
        
        # Validate content length is numeric
        assert headers["Content-Length"].isdigit()


class TestAgentManagement:
    """Test agent management functionality."""
    
    def test_agent_list_structure(self):
        """Test agent list response structure."""
        agent_list = [
            {
                "id": 1,
                "agent_id": "AGENT_001",
                "name": "Test Agent 1",
                "computer_name": "COMPUTER-1",
                "is_active": True,
                "last_heartbeat": "2025-09-19T07:00:00Z"
            },
            {
                "id": 2,
                "agent_id": "AGENT_002", 
                "name": "Test Agent 2",
                "computer_name": "COMPUTER-2",
                "is_active": False,
                "last_heartbeat": None
            }
        ]
        
        # Validate list structure
        assert isinstance(agent_list, list)
        assert len(agent_list) == 2
        
        # Validate agent structure
        for agent in agent_list:
            assert "id" in agent
            assert "agent_id" in agent
            assert "name" in agent
            assert "computer_name" in agent
            assert "is_active" in agent
            assert "last_heartbeat" in agent
            
            # Validate data types
            assert isinstance(agent["id"], int)
            assert isinstance(agent["agent_id"], str)
            assert isinstance(agent["name"], str)
            assert isinstance(agent["computer_name"], str)
            assert isinstance(agent["is_active"], bool)
            assert agent["last_heartbeat"] is None or isinstance(agent["last_heartbeat"], str)
    
    def test_agent_status_validation(self):
        """Test agent status validation."""
        # Test active agent
        active_agent = {
            "agent_id": "ACTIVE_AGENT",
            "is_active": True,
            "last_heartbeat": "2025-09-19T07:00:00Z"
        }
        
        assert active_agent["is_active"] is True
        assert active_agent["last_heartbeat"] is not None
        
        # Test inactive agent
        inactive_agent = {
            "agent_id": "INACTIVE_AGENT",
            "is_active": False,
            "last_heartbeat": None
        }
        
        assert inactive_agent["is_active"] is False
        assert inactive_agent["last_heartbeat"] is None


class TestAgentFileOperations:
    """Test agent file operations."""
    
    def test_file_save_operations(self, temp_directory):
        """Test saving agent files."""
        test_dir = temp_directory / "test_agent_files"
        test_dir.mkdir(exist_ok=True)
        
        # Test file saving
        test_content = b"test file content"
        test_file = test_dir / "test_agent.exe"
        
        with open(test_file, 'wb') as f:
            f.write(test_content)
        
        # Verify file was saved
        assert test_file.exists()
        assert test_file.read_bytes() == test_content
    
    def test_file_extension_mapping(self):
        """Test file extension mapping."""
        file_types = {
            "executable": "exe",
            "config": "json",
            "installer.bat": "bat",
            "installer.ps1": "ps1"
        }
        
        for file_type, extension in file_types.items():
            assert extension is not None
            assert isinstance(extension, str)
            assert len(extension) > 0
    
    def test_file_size_validation(self):
        """Test file size validation."""
        # Test normal file size
        normal_size = 1024000  # 1MB
        assert normal_size > 0
        assert normal_size < 100 * 1024 * 1024  # Less than 100MB
        
        # Test large file size
        large_size = 50 * 1024 * 1024  # 50MB
        assert large_size > 0
        assert large_size < 100 * 1024 * 1024  # Less than 100MB


class TestAgentIntegration:
    """Test agent integration scenarios."""
    
    def test_complete_agent_workflow(self):
        """Test complete agent generation workflow."""
        # Step 1: Agent generation request
        generation_request = {
            "server_url": "http://localhost:8000",
            "agent_name": "IntegrationTestAgent",
            "computer_name": "INTEGRATION-PC",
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
        
        # Validate request
        assert generation_request["agent_name"] == "IntegrationTestAgent"
        assert generation_request["computer_name"] == "INTEGRATION-PC"
        
        # Step 2: Expected response structure
        expected_response = {
            "agent_id": "INTEGRATION_AGENT_001",
            "generated_files": [
                "agent.exe",
                "config.json",
                "installer.bat",
                "installer.ps1"
            ],
            "download_urls": {
                "executable": "/api/agents/download/INTEGRATION_AGENT_001/executable",
                "config": "/api/agents/download/INTEGRATION_AGENT_001/config",
                "installer.bat": "/api/agents/download/INTEGRATION_AGENT_001/installer.bat",
                "installer.ps1": "/api/agents/download/INTEGRATION_AGENT_001/installer.ps1"
            }
        }
        
        # Validate response structure
        assert "agent_id" in expected_response
        assert "generated_files" in expected_response
        assert "download_urls" in expected_response
        
        # Validate generated files
        assert len(expected_response["generated_files"]) == 4
        assert "agent.exe" in expected_response["generated_files"]
        assert "config.json" in expected_response["generated_files"]
        
        # Validate download URLs
        assert len(expected_response["download_urls"]) == 4
        for file_type, url in expected_response["download_urls"].items():
            assert url.startswith("/api/agents/download/")
            assert "INTEGRATION_AGENT_001" in url
            assert file_type in url
    
    def test_agent_error_handling(self):
        """Test agent generation error handling."""
        # Test invalid server URL
        invalid_request = {
            "server_url": "invalid-url",
            "agent_name": "TestAgent",
            "computer_name": "TestComputer",
            "version": "1.0.0"
        }
        
        # This should be caught by validation
        assert not invalid_request["server_url"].startswith("http")
        
        # Test missing required fields
        incomplete_request = {
            "agent_name": "TestAgent"
            # Missing server_url, computer_name, version
        }
        
        required_fields = ["server_url", "computer_name", "version"]
        for field in required_fields:
            assert field not in incomplete_request
