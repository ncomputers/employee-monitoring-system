"""
Pytest configuration and fixtures for Employee Monitoring System tests.

This module provides shared fixtures and test configuration for all test modules.
"""

import os
import sys
import pytest
import tempfile
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import Base
from app.models.user import User
from app.models.policy import Policy
from app.models.agent import Agent
from app.models.agent_group import AgentGroup
from app.models.monitoring_data import MonitoringData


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


@pytest.fixture(autouse=True)
def clean_database(test_db):
    """Clean the database before each test."""
    # This fixture runs before each test
    # The test_db fixture already provides a clean database
    pass


# Pytest configuration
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


def pytest_collection_modifyitems(config, items):
    """Modify test collection to add markers automatically."""
    for item in items:
        # Add unit marker to model tests
        if "test_models" in item.nodeid:
            item.add_marker(pytest.mark.unit)
        # Add integration marker to database tests
        elif "test_database" in item.nodeid:
            item.add_marker(pytest.mark.integration)
