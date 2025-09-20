"""
Pytest configuration and fixtures for Employee Monitoring System tests.

This module provides shared fixtures and test configuration for all test modules.
It consolidates all test utilities, database fixtures, and common test data.
"""

import os
import sys
import pytest
import tempfile
import asyncio
from pathlib import Path
from unittest.mock import Mock, patch
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Add the project root and backend directory to Python path
project_root = Path(__file__).parent.parent
backend_path = project_root / "backend"
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(backend_path))

# Import backend modules
try:
    from app.core.database import Base
    from app.models.user import User
    from app.models.policy import Policy
    from app.models.agent import Agent
    from app.models.agent_group import AgentGroup
    from app.models.monitoring_data import MonitoringData
    from app.core.config import settings
except ImportError as e:
    pytest.skip(f"Could not import backend modules: {e}", allow_module_level=True)


# ============================================================================
# DATABASE FIXTURES
# ============================================================================

@pytest.fixture(scope="function")
def test_db():
    """Create a temporary test database for each test function."""
    # Create a temporary SQLite database in memory
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    
    # Enable foreign key constraints
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    
    yield session
    
    # Clean up
    session.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def test_db_file():
    """Create a temporary test database file for each test function."""
    # Create a temporary file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
    temp_file.close()
    
    # Create engine with temporary file
    engine = create_engine(f"sqlite:///{temp_file.name}")
    
    # Enable foreign key constraints
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Create session
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    
    yield session, temp_file.name
    
    # Clean up
    session.close()
    Base.metadata.drop_all(bind=engine)
    try:
        os.unlink(temp_file.name)
    except PermissionError:
        # Windows may have file locking issues, ignore cleanup errors
        pass


# ============================================================================
# TEST DATA FIXTURES
# ============================================================================

@pytest.fixture
def sample_user_data():
    """Sample user data for testing."""
    return {
        "username": "test_user",
        "email": "test@example.com",
        "hashed_password": "hashed_password_123",
        "full_name": "Test User",
        "is_active": True,
        "is_admin": False
    }


@pytest.fixture
def sample_policy_data():
    """Sample policy data for testing."""
    return {
        "name": "Test Policy",
        "description": "Test monitoring policy",
        "monitoring_level": "standard",
        "screenshot_interval": 300,
        "data_retention_days": 30,
        "settings": {"test_setting": "test_value"},
        "track_applications": True,
        "track_websites": True,
        "track_keystrokes": False,
        "track_screenshots": False,
        "track_file_access": False,
        "allowed_applications": ["chrome", "firefox", "edge"],
        "blocked_applications": ["gaming", "entertainment"],
        "allowed_websites": ["*.company.com", "*.google.com"],
        "blocked_websites": ["*.facebook.com", "*.twitter.com"],
        "work_hours_start": "09:00",
        "work_hours_end": "17:00",
        "work_days": [1, 2, 3, 4, 5]
    }


@pytest.fixture
def sample_agent_group_data():
    """Sample agent group data for testing."""
    return {
        "name": "Test Agent Group",
        "description": "Test group for agents"
    }


@pytest.fixture
def sample_agent_data():
    """Sample agent data for testing."""
    return {
        "agent_id": "TEST_AGENT_001",
        "name": "Test Agent",
        "computer_name": "TEST-COMPUTER",
        "ip_address": "192.168.1.100",
        "mac_address": "00:1B:44:11:3A:B7",
        "os_version": "Windows 11 Pro",
        "is_active": True
    }


@pytest.fixture
def sample_monitoring_data():
    """Sample monitoring data for testing."""
    return {
        "app_name": "chrome",
        "window_title": "Test Window",
        "category": "productivity",
        "time_spent": 300.0,
        "keystrokes": 150,
        "mouse_clicks": 25,
        "data_type": "application",
        "data": {"memory_usage": 1048576, "cpu_usage": 2.5}
    }


# ============================================================================
# MODEL FIXTURES
# ============================================================================

@pytest.fixture
def sample_policy(test_db, sample_policy_data):
    """Create a sample policy for testing."""
    policy = Policy(**sample_policy_data)
    test_db.add(policy)
    test_db.commit()
    test_db.refresh(policy)
    return policy


@pytest.fixture
def sample_agent_group(test_db, sample_policy, sample_agent_group_data):
    """Create a sample agent group for testing."""
    group_data = sample_agent_group_data.copy()
    group_data["policy_id"] = sample_policy.id
    group = AgentGroup(**group_data)
    test_db.add(group)
    test_db.commit()
    test_db.refresh(group)
    return group


@pytest.fixture
def sample_agent(test_db, sample_policy, sample_agent_group, sample_agent_data):
    """Create a sample agent for testing."""
    agent_data = sample_agent_data.copy()
    agent_data["policy_id"] = sample_policy.id
    agent_data["group_id"] = sample_agent_group.id
    agent = Agent(**agent_data)
    test_db.add(agent)
    test_db.commit()
    test_db.refresh(agent)
    return agent


@pytest.fixture
def sample_user(test_db, sample_user_data):
    """Create a sample user for testing."""
    user = User(**sample_user_data)
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    return user


@pytest.fixture
def sample_monitoring_data_entry(test_db, sample_agent, sample_monitoring_data):
    """Create a sample monitoring data entry for testing."""
    data = sample_monitoring_data.copy()
    data["agent_id"] = sample_agent.id
    monitoring_data = MonitoringData(**data)
    test_db.add(monitoring_data)
    test_db.commit()
    test_db.refresh(monitoring_data)
    return monitoring_data


# ============================================================================
# API TEST FIXTURES
# ============================================================================

@pytest.fixture
def test_client():
    """Create a test client for API testing."""
    try:
        from fastapi.testclient import TestClient
        from app.main import app
        return TestClient(app)
    except ImportError:
        pytest.skip("FastAPI not available for testing")


@pytest.fixture
def auth_headers():
    """Create authentication headers for API testing."""
    return {
        "Authorization": "Bearer test_token",
        "Content-Type": "application/json"
    }


@pytest.fixture
def mock_auth():
    """Mock authentication for testing."""
    with patch('app.core.auth.verify_token') as mock_verify:
        mock_verify.return_value = {"sub": "test_user", "is_admin": True}
        yield mock_verify


# ============================================================================
# WEBSOCKET TEST FIXTURES
# ============================================================================

@pytest.fixture
def websocket_client():
    """Create a WebSocket test client."""
    try:
        import websockets
        return websockets
    except ImportError:
        pytest.skip("websockets library not available for testing")


@pytest.fixture
def mock_websocket_connection():
    """Mock WebSocket connection for testing."""
    mock_ws = Mock()
    mock_ws.send = Mock()
    mock_ws.recv = Mock()
    mock_ws.close = Mock()
    return mock_ws


# ============================================================================
# AGENT TEST FIXTURES
# ============================================================================

@pytest.fixture
def mock_agent_config():
    """Mock agent configuration for testing."""
    return {
        "agent_id": "TEST_AGENT_001",
        "name": "Test Agent",
        "server_url": "ws://localhost:8001/ws",
        "api_url": "http://localhost:8000/api",
        "application_monitoring": True,
        "website_monitoring": True,
        "keystroke_logging": False,
        "screenshot_capture": False,
        "enabled_features": ["applications", "websites"]
    }


@pytest.fixture
def mock_agent_data():
    """Mock agent data for testing."""
    return {
        "agent_id": "TEST_AGENT_001",
        "name": "Test Agent",
        "computer_name": "TEST-COMPUTER",
        "ip_address": "192.168.1.100",
        "mac_address": "00:1B:44:11:3A:B7",
        "os_version": "Windows 11 Pro",
        "is_active": True,
        "last_heartbeat": "2024-01-01T12:00:00Z"
    }


# ============================================================================
# MONITORING TEST FIXTURES
# ============================================================================

@pytest.fixture
def mock_monitoring_data():
    """Mock monitoring data for testing."""
    return {
        "agent_id": "TEST_AGENT_001",
        "timestamp": "2024-01-01T12:00:00Z",
        "data_type": "application",
        "app_name": "chrome",
        "window_title": "Test Window",
        "category": "productivity",
        "time_spent": 300.0,
        "keystrokes": 150,
        "mouse_clicks": 25,
        "data": {
            "memory_usage": 1048576,
            "cpu_usage": 2.5,
            "window_state": "active"
        }
    }


@pytest.fixture
def mock_system_metrics():
    """Mock system metrics for testing."""
    return {
        "cpu_percent": 25.5,
        "memory_percent": 60.2,
        "disk_percent": 45.8,
        "network_sent": 1024000,
        "network_recv": 2048000,
        "uptime": 3600
    }


# ============================================================================
# UTILITY FIXTURES
# ============================================================================

@pytest.fixture
def temp_directory():
    """Create a temporary directory for testing."""
    temp_dir = tempfile.mkdtemp()
    yield Path(temp_dir)
    # Cleanup is handled by tempfile


@pytest.fixture
def mock_file_system():
    """Mock file system operations for testing."""
    with patch('pathlib.Path.exists') as mock_exists, \
         patch('pathlib.Path.mkdir') as mock_mkdir, \
         patch('builtins.open', mock_open()) as mock_file:
        mock_exists.return_value = True
        yield {
            'exists': mock_exists,
            'mkdir': mock_mkdir,
            'open': mock_file
        }


@pytest.fixture
def mock_requests():
    """Mock requests library for testing."""
    with patch('requests.get') as mock_get, \
         patch('requests.post') as mock_post, \
         patch('requests.put') as mock_put, \
         patch('requests.delete') as mock_delete:
        yield {
            'get': mock_get,
            'post': mock_post,
            'put': mock_put,
            'delete': mock_delete
        }


# ============================================================================
# ASYNC TEST FIXTURES
# ============================================================================

@pytest.fixture
def event_loop():
    """Create an event loop for async testing."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# ============================================================================
# CLEANUP FIXTURES
# ============================================================================

@pytest.fixture(autouse=True)
def clean_database(test_db):
    """Clean the database before each test."""
    # This fixture runs before each test
    # The test_db fixture already provides a clean database
    pass


@pytest.fixture(autouse=True)
def clean_temp_files():
    """Clean up temporary files after each test."""
    yield
    # Cleanup is handled by individual fixtures


# ============================================================================
# PYTEST CONFIGURATION
# ============================================================================

def pytest_configure(config):
    """Configure pytest with custom settings."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )
    config.addinivalue_line(
        "markers", "api: marks tests as API tests"
    )
    config.addinivalue_line(
        "markers", "websocket: marks tests as WebSocket tests"
    )
    config.addinivalue_line(
        "markers", "agent: marks tests as agent tests"
    )
    config.addinivalue_line(
        "markers", "monitoring: marks tests as monitoring tests"
    )
    config.addinivalue_line(
        "markers", "database: marks tests that require database access"
    )
    config.addinivalue_line(
        "markers", "performance: marks tests that check performance"
    )


def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers automatically."""
    for item in items:
        # Add unit marker to model tests
        if "test_models" in item.nodeid:
            item.add_marker(pytest.mark.unit)
        # Add integration marker to database tests
        elif "test_database" in item.nodeid:
            item.add_marker(pytest.mark.integration)
        # Add API marker to API tests
        elif "test_api" in item.nodeid:
            item.add_marker(pytest.mark.api)
        # Add WebSocket marker to WebSocket tests
        elif "test_websocket" in item.nodeid:
            item.add_marker(pytest.mark.websocket)
        # Add agent marker to agent tests
        elif "test_agent" in item.nodeid:
            item.add_marker(pytest.mark.agent)
        # Add monitoring marker to monitoring tests
        elif "test_monitoring" in item.nodeid:
            item.add_marker(pytest.mark.monitoring)


# ============================================================================
# TEST UTILITIES
# ============================================================================

class TestUtils:
    """Utility functions for testing."""
    
    @staticmethod
    def create_test_user(session, **kwargs):
        """Create a test user with default values."""
        default_data = {
            "username": "test_user",
            "email": "test@example.com",
            "hashed_password": "hashed_password",
            "full_name": "Test User",
            "is_active": True,
            "is_admin": False
        }
        default_data.update(kwargs)
        user = User(**default_data)
        session.add(user)
        session.commit()
        session.refresh(user)
        return user
    
    @staticmethod
    def create_test_policy(session, **kwargs):
        """Create a test policy with default values."""
        default_data = {
            "name": "Test Policy",
            "description": "Test monitoring policy",
            "monitoring_level": "standard",
            "settings": {"test": "value"}
        }
        default_data.update(kwargs)
        policy = Policy(**default_data)
        session.add(policy)
        session.commit()
        session.refresh(policy)
        return policy
    
    @staticmethod
    def create_test_agent(session, policy_id, group_id, **kwargs):
        """Create a test agent with default values."""
        default_data = {
            "agent_id": "TEST_AGENT_001",
            "name": "Test Agent",
            "computer_name": "TEST-COMPUTER",
            "policy_id": policy_id,
            "group_id": group_id,
            "is_active": True
        }
        default_data.update(kwargs)
        agent = Agent(**default_data)
        session.add(agent)
        session.commit()
        session.refresh(agent)
        return agent


@pytest.fixture
def test_utils():
    """Provide test utilities."""
    return TestUtils
