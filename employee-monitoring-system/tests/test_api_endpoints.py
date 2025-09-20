#!/usr/bin/env python3
"""
Comprehensive API endpoint tests for Employee Monitoring System.
Tests all API endpoints, authentication, and database integration.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from app.core.database import get_db, Base
# from app.main import app  # Commented out for testing without running server
import tempfile
import os

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_api.db"
test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

# app.dependency_overrides[get_db] = override_get_db  # Commented out for testing without running server

# Create test client (commented out for testing without running server)
# client = TestClient(app)

@pytest.fixture(scope="function")
def test_db():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)

@pytest.fixture
def auth_headers(test_db):
    """Create a test user and return auth headers."""
    # Register test user
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpassword123"
    }
    response = client.post("/api/auth/register", json=user_data)
    assert response.status_code == 200
    
    # Login and get token
    login_data = {
        "username": "testuser",
        "password": "testpassword123"
    }
    response = client.post("/api/auth/login", data=login_data)
    assert response.status_code == 200
    
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

class TestBasicEndpoints:
    """Test basic API endpoints."""
    
    def test_root_endpoint(self, test_db):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["message"] == "Employee Monitoring System API"
    
    def test_health_endpoint(self, test_db):
        """Test health endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_openapi_schema(self, test_db):
        """Test OpenAPI schema endpoint."""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        schema = response.json()
        assert "paths" in schema
        assert len(schema["paths"]) > 0
    
    def test_swagger_ui(self, test_db):
        """Test Swagger UI endpoint."""
        response = client.get("/docs")
        assert response.status_code == 200

class TestAuthentication:
    """Test authentication endpoints."""
    
    def test_user_registration(self, test_db):
        """Test user registration."""
        user_data = {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "password123"
        }
        response = client.post("/api/auth/register", json=user_data)
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@example.com"
        assert "id" in data
    
    def test_user_registration_duplicate(self, test_db):
        """Test user registration with duplicate username."""
        user_data = {
            "username": "duplicate",
            "email": "duplicate@example.com",
            "password": "password123"
        }
        # First registration
        response = client.post("/api/auth/register", json=user_data)
        assert response.status_code == 200
        
        # Second registration with same username
        response = client.post("/api/auth/register", json=user_data)
        assert response.status_code == 400
    
    def test_user_login(self, test_db, auth_headers):
        """Test user login."""
        login_data = {
            "username": "testuser",
            "password": "testpassword123"
        }
        response = client.post("/api/auth/login", data=login_data)
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
    
    def test_user_login_invalid_credentials(self, test_db):
        """Test user login with invalid credentials."""
        login_data = {
            "username": "nonexistent",
            "password": "wrongpassword"
        }
        response = client.post("/api/auth/login", data=login_data)
        assert response.status_code == 401

class TestPolicyEndpoints:
    """Test policy management endpoints."""
    
    def test_get_policies_unauthorized(self, test_db):
        """Test getting policies without authentication."""
        response = client.get("/api/policies/")
        assert response.status_code == 401
    
    def test_get_policies_authorized(self, test_db, auth_headers):
        """Test getting policies with authentication."""
        response = client.get("/api/policies/", headers=auth_headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_create_policy(self, test_db, auth_headers):
        """Test creating a policy."""
        policy_data = {
            "name": "Test Policy",
            "description": "Test policy for monitoring",
            "track_applications": True,
            "track_websites": True,
            "allowed_applications": ["chrome.exe", "notepad.exe"],
            "blocked_applications": ["games.exe"]
        }
        response = client.post("/api/policies/", json=policy_data, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Test Policy"
        assert data["track_applications"] == True
        assert "id" in data
    
    def test_get_policy_by_id(self, test_db, auth_headers):
        """Test getting a specific policy."""
        # Create policy first
        policy_data = {
            "name": "Test Policy",
            "description": "Test policy for monitoring"
        }
        response = client.post("/api/policies/", json=policy_data, headers=auth_headers)
        assert response.status_code == 200
        policy_id = response.json()["id"]
        
        # Get policy by ID
        response = client.get(f"/api/policies/{policy_id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Test Policy"
    
    def test_update_policy(self, test_db, auth_headers):
        """Test updating a policy."""
        # Create policy first
        policy_data = {
            "name": "Original Policy",
            "description": "Original description"
        }
        response = client.post("/api/policies/", json=policy_data, headers=auth_headers)
        assert response.status_code == 200
        policy_id = response.json()["id"]
        
        # Update policy
        update_data = {
            "name": "Updated Policy",
            "description": "Updated description"
        }
        response = client.put(f"/api/policies/{policy_id}", json=update_data, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Policy"
    
    def test_delete_policy(self, test_db, auth_headers):
        """Test deleting a policy."""
        # Create policy first
        policy_data = {
            "name": "Policy to Delete",
            "description": "This policy will be deleted"
        }
        response = client.post("/api/policies/", json=policy_data, headers=auth_headers)
        assert response.status_code == 200
        policy_id = response.json()["id"]
        
        # Delete policy
        response = client.delete(f"/api/policies/{policy_id}", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["message"] == "Policy deleted successfully"
        
        # Verify policy is deleted
        response = client.get(f"/api/policies/{policy_id}", headers=auth_headers)
        assert response.status_code == 404

class TestAgentEndpoints:
    """Test agent management endpoints."""
    
    def test_get_agents_unauthorized(self, test_db):
        """Test getting agents without authentication."""
        response = client.get("/api/agents/")
        assert response.status_code == 401
    
    def test_get_agents_authorized(self, test_db, auth_headers):
        """Test getting agents with authentication."""
        response = client.get("/api/agents/", headers=auth_headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)
    
    def test_create_agent(self, test_db, auth_headers):
        """Test creating an agent."""
        agent_data = {
            "agent_id": "test-agent-001",
            "name": "Test Agent",
            "computer_name": "TEST-PC-001",
            "ip_address": "192.168.1.100",
            "os_version": "Windows 10"
        }
        response = client.post("/api/agents/", json=agent_data, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["agent_id"] == "test-agent-001"
        assert data["name"] == "Test Agent"
        assert "id" in data
    
    def test_get_agent_by_id(self, test_db, auth_headers):
        """Test getting a specific agent."""
        # Create agent first
        agent_data = {
            "agent_id": "test-agent-002",
            "name": "Test Agent 2",
            "computer_name": "TEST-PC-002"
        }
        response = client.post("/api/agents/", json=agent_data, headers=auth_headers)
        assert response.status_code == 200
        agent_id = response.json()["id"]
        
        # Get agent by ID
        response = client.get(f"/api/agents/{agent_id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["agent_id"] == "test-agent-002"
    
    def test_update_agent(self, test_db, auth_headers):
        """Test updating an agent."""
        # Create agent first
        agent_data = {
            "agent_id": "test-agent-003",
            "name": "Original Agent",
            "computer_name": "ORIGINAL-PC"
        }
        response = client.post("/api/agents/", json=agent_data, headers=auth_headers)
        assert response.status_code == 200
        agent_id = response.json()["id"]
        
        # Update agent
        update_data = {
            "name": "Updated Agent",
            "computer_name": "UPDATED-PC"
        }
        response = client.put(f"/api/agents/{agent_id}", json=update_data, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Agent"
    
    def test_delete_agent(self, test_db, auth_headers):
        """Test deleting an agent."""
        # Create agent first
        agent_data = {
            "agent_id": "test-agent-004",
            "name": "Agent to Delete",
            "computer_name": "DELETE-PC"
        }
        response = client.post("/api/agents/", json=agent_data, headers=auth_headers)
        assert response.status_code == 200
        agent_id = response.json()["id"]
        
        # Delete agent
        response = client.delete(f"/api/agents/{agent_id}", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["message"] == "Agent deleted successfully"
        
        # Verify agent is deleted
        response = client.get(f"/api/agents/{agent_id}", headers=auth_headers)
        assert response.status_code == 404

class TestMonitoringEndpoints:
    """Test monitoring data endpoints."""
    
    def test_get_monitoring_data_unauthorized(self, test_db):
        """Test getting monitoring data without authentication."""
        response = client.get("/api/monitoring/data/1")
        assert response.status_code == 401
    
    def test_create_monitoring_data_unauthorized(self, test_db):
        """Test creating monitoring data without authentication."""
        data = {
            "agent_id": 1,
            "data_type": "application",
            "data": {"app_name": "chrome.exe"}
        }
        response = client.post("/api/monitoring/data", json=data)
        assert response.status_code == 401
    
    def test_monitoring_data_workflow(self, test_db, auth_headers):
        """Test complete monitoring data workflow."""
        # Create agent first
        agent_data = {
            "agent_id": "monitor-agent-001",
            "name": "Monitor Agent",
            "computer_name": "MONITOR-PC-001"
        }
        response = client.post("/api/agents/", json=agent_data, headers=auth_headers)
        assert response.status_code == 200
        agent_id = response.json()["id"]
        
        # Create monitoring data
        monitoring_data = {
            "agent_id": agent_id,
            "data_type": "application",
            "data": {
                "app_name": "chrome.exe",
                "window_title": "Google Chrome",
                "time_spent": 300.5
            }
        }
        response = client.post("/api/monitoring/data", json=monitoring_data, headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["data_type"] == "application"
        assert data["agent_id"] == agent_id
        
        # Get monitoring data
        response = client.get(f"/api/monitoring/data/{agent_id}", headers=auth_headers)
        assert response.status_code == 200
        data_list = response.json()
        assert len(data_list) > 0
        assert data_list[0]["data_type"] == "application"
        
        # Get agent stats
        response = client.get(f"/api/monitoring/stats/{agent_id}", headers=auth_headers)
        assert response.status_code == 200
        stats = response.json()
        assert "stats" in stats
        assert "agent_id" in stats
        assert stats["agent_id"] == agent_id

class TestErrorHandling:
    """Test error handling and edge cases."""
    
    def test_get_nonexistent_policy(self, test_db, auth_headers):
        """Test getting a nonexistent policy."""
        response = client.get("/api/policies/99999", headers=auth_headers)
        assert response.status_code == 404
    
    def test_get_nonexistent_agent(self, test_db, auth_headers):
        """Test getting a nonexistent agent."""
        response = client.get("/api/agents/99999", headers=auth_headers)
        assert response.status_code == 404
    
    def test_update_nonexistent_policy(self, test_db, auth_headers):
        """Test updating a nonexistent policy."""
        update_data = {"name": "Updated Policy"}
        response = client.put("/api/policies/99999", json=update_data, headers=auth_headers)
        assert response.status_code == 404
    
    def test_delete_nonexistent_agent(self, test_db, auth_headers):
        """Test deleting a nonexistent agent."""
        response = client.delete("/api/agents/99999", headers=auth_headers)
        assert response.status_code == 404
    
    def test_create_monitoring_data_invalid_agent(self, test_db, auth_headers):
        """Test creating monitoring data for nonexistent agent."""
        data = {
            "agent_id": 99999,
            "data_type": "application",
            "data": {"app_name": "chrome.exe"}
        }
        response = client.post("/api/monitoring/data", json=data, headers=auth_headers)
        assert response.status_code == 404

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
