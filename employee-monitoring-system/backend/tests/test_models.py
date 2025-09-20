"""
Unit tests for Employee Monitoring System models.

This module tests the SQLAlchemy models for proper creation, validation, and relationships.
"""

import pytest
from datetime import datetime
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.policy import Policy
from app.models.agent import Agent
from app.models.agent_group import AgentGroup
from app.models.monitoring_data import MonitoringData


class TestUserModel:
    """Test cases for User model."""
    
    def test_user_creation(self, test_db: Session, sample_user_data):
        """Test basic user creation."""
        user = User(**sample_user_data)
        test_db.add(user)
        test_db.commit()
        test_db.refresh(user)
        
        assert user.id is not None
        assert user.username == sample_user_data["username"]
        assert user.email == sample_user_data["email"]
        assert user.full_name == sample_user_data["full_name"]
        assert user.is_active == sample_user_data["is_active"]
        assert user.is_admin == sample_user_data["is_admin"]
        assert user.created_at is not None
        assert user.updated_at is None  # Should be None on creation
    
    def test_user_required_fields(self, test_db: Session):
        """Test that required fields are enforced."""
        # Test missing username
        with pytest.raises(IntegrityError):
            user = User(
                email="test@example.com",
                hashed_password="password"
            )
            test_db.add(user)
            test_db.commit()
    
    def test_user_unique_constraints(self, test_db: Session, sample_user_data):
        """Test unique constraints on username and email."""
        # Create first user
        user1 = User(**sample_user_data)
        test_db.add(user1)
        test_db.commit()
        
        # Try to create user with same username
        user2_data = sample_user_data.copy()
        user2_data["email"] = "different@example.com"
        user2 = User(**user2_data)
        test_db.add(user2)
        
        with pytest.raises(IntegrityError):
            test_db.commit()
        
        test_db.rollback()
        
        # Try to create user with same email
        user3_data = sample_user_data.copy()
        user3_data["username"] = "different_user"
        user3 = User(**user3_data)
        test_db.add(user3)
        
        with pytest.raises(IntegrityError):
            test_db.commit()
    
    def test_user_default_values(self, test_db: Session):
        """Test default values for user fields."""
        user = User(
            username="test_user",
            email="test@example.com",
            hashed_password="password"
        )
        test_db.add(user)
        test_db.commit()
        test_db.refresh(user)
        
        assert user.is_active is True
        assert user.is_admin is False
        assert user.login_attempts == 0
        assert user.last_login is None
        assert user.locked_until is None
    
    def test_user_update_timestamp(self, test_db: Session, sample_user):
        """Test that updated_at is set on update."""
        original_updated_at = sample_user.updated_at
        
        # Update user
        sample_user.full_name = "Updated Name"
        test_db.commit()
        test_db.refresh(sample_user)
        
        assert sample_user.updated_at is not None
        assert sample_user.updated_at != original_updated_at


class TestPolicyModel:
    """Test cases for Policy model."""
    
    def test_policy_creation(self, test_db: Session, sample_policy_data):
        """Test basic policy creation."""
        policy = Policy(**sample_policy_data)
        test_db.add(policy)
        test_db.commit()
        test_db.refresh(policy)
        
        assert policy.id is not None
        assert policy.name == sample_policy_data["name"]
        assert policy.description == sample_policy_data["description"]
        assert policy.monitoring_level == sample_policy_data["monitoring_level"]
        assert policy.screenshot_interval == sample_policy_data["screenshot_interval"]
        assert policy.data_retention_days == sample_policy_data["data_retention_days"]
        assert policy.settings == sample_policy_data["settings"]
        assert policy.track_applications == sample_policy_data["track_applications"]
        assert policy.track_websites == sample_policy_data["track_websites"]
        assert policy.allowed_applications == sample_policy_data["allowed_applications"]
        assert policy.blocked_applications == sample_policy_data["blocked_applications"]
        assert policy.work_hours_start == sample_policy_data["work_hours_start"]
        assert policy.work_hours_end == sample_policy_data["work_hours_end"]
        assert policy.work_days == sample_policy_data["work_days"]
    
    def test_policy_required_fields(self, test_db: Session):
        """Test that required fields are enforced."""
        with pytest.raises(IntegrityError):
            policy = Policy(description="Test policy")
            test_db.add(policy)
            test_db.commit()
    
    def test_policy_default_values(self, test_db: Session):
        """Test default values for policy fields."""
        policy = Policy(name="Test Policy")
        test_db.add(policy)
        test_db.commit()
        test_db.refresh(policy)
        
        assert policy.monitoring_level == "standard"
        assert policy.screenshot_interval == 300
        assert policy.data_retention_days == 30
        assert policy.settings == {}
        assert policy.is_active is True
        assert policy.track_applications is True
        assert policy.track_websites is True
        assert policy.track_keystrokes is False
        assert policy.track_screenshots is False
        assert policy.track_file_access is False
        assert policy.allowed_applications == []
        assert policy.blocked_applications == []
        assert policy.allowed_websites == []
        assert policy.blocked_websites == []
        assert policy.work_hours_start == "09:00"
        assert policy.work_hours_end == "17:00"
        assert policy.work_days == [1, 2, 3, 4, 5]
    
    def test_policy_json_fields(self, test_db: Session):
        """Test JSON field handling."""
        policy = Policy(
            name="Test Policy",
            settings={"key1": "value1", "key2": 123},
            allowed_applications=["app1", "app2"],
            work_days=[1, 2, 3]
        )
        test_db.add(policy)
        test_db.commit()
        test_db.refresh(policy)
        
        assert isinstance(policy.settings, dict)
        assert policy.settings["key1"] == "value1"
        assert policy.settings["key2"] == 123
        assert isinstance(policy.allowed_applications, list)
        assert policy.allowed_applications == ["app1", "app2"]
        assert isinstance(policy.work_days, list)
        assert policy.work_days == [1, 2, 3]


class TestAgentGroupModel:
    """Test cases for AgentGroup model."""
    
    def test_agent_group_creation(self, test_db: Session, sample_policy, sample_agent_group_data):
        """Test basic agent group creation."""
        group_data = sample_agent_group_data.copy()
        group_data["policy_id"] = sample_policy.id
        group = AgentGroup(**group_data)
        test_db.add(group)
        test_db.commit()
        test_db.refresh(group)
        
        assert group.id is not None
        assert group.name == sample_agent_group_data["name"]
        assert group.description == sample_agent_group_data["description"]
        assert group.policy_id == sample_policy.id
    
    def test_agent_group_required_fields(self, test_db: Session):
        """Test that required fields are enforced."""
        with pytest.raises(IntegrityError):
            group = AgentGroup(description="Test group")
            test_db.add(group)
            test_db.commit()
    
    def test_agent_group_foreign_key(self, test_db: Session, sample_agent_group_data):
        """Test foreign key constraint for policy_id."""
        group_data = sample_agent_group_data.copy()
        group_data["policy_id"] = 99999  # Non-existent policy
        group = AgentGroup(**group_data)
        test_db.add(group)
        
        with pytest.raises(IntegrityError):
            test_db.commit()
    
    def test_agent_group_relationships(self, test_db: Session, sample_agent_group):
        """Test agent group relationships."""
        # Test policy relationship
        assert sample_agent_group.policy is not None
        assert sample_agent_group.policy.id == sample_agent_group.policy_id
        
        # Test agents relationship (should be empty initially)
        assert sample_agent_group.agents == []


class TestAgentModel:
    """Test cases for Agent model."""
    
    def test_agent_creation(self, test_db: Session, sample_policy, sample_agent_group, sample_agent_data):
        """Test basic agent creation."""
        agent_data = sample_agent_data.copy()
        agent_data["policy_id"] = sample_policy.id
        agent_data["group_id"] = sample_agent_group.id
        agent = Agent(**agent_data)
        test_db.add(agent)
        test_db.commit()
        test_db.refresh(agent)
        
        assert agent.id is not None
        assert agent.agent_id == sample_agent_data["agent_id"]
        assert agent.name == sample_agent_data["name"]
        assert agent.computer_name == sample_agent_data["computer_name"]
        assert agent.ip_address == sample_agent_data["ip_address"]
        assert agent.mac_address == sample_agent_data["mac_address"]
        assert agent.os_version == sample_agent_data["os_version"]
        assert agent.is_active == sample_agent_data["is_active"]
        assert agent.policy_id == sample_policy.id
        assert agent.group_id == sample_agent_group.id
    
    def test_agent_required_fields(self, test_db: Session):
        """Test that required fields are enforced."""
        with pytest.raises(IntegrityError):
            agent = Agent(
                name="Test Agent",
                computer_name="TEST-COMPUTER"
            )
            test_db.add(agent)
            test_db.commit()
    
    def test_agent_unique_constraints(self, test_db: Session, sample_policy, sample_agent_group):
        """Test unique constraint on agent_id."""
        # Create first agent
        agent1 = Agent(
            agent_id="TEST_AGENT_001",
            name="Test Agent 1",
            computer_name="TEST-1",
            policy_id=sample_policy.id,
            group_id=sample_agent_group.id
        )
        test_db.add(agent1)
        test_db.commit()
        
        # Try to create agent with same agent_id
        agent2 = Agent(
            agent_id="TEST_AGENT_001",  # Same agent_id
            name="Test Agent 2",
            computer_name="TEST-2",
            policy_id=sample_policy.id,
            group_id=sample_agent_group.id
        )
        test_db.add(agent2)
        
        with pytest.raises(IntegrityError):
            test_db.commit()
    
    def test_agent_foreign_keys(self, test_db: Session, sample_agent_data):
        """Test foreign key constraints."""
        agent_data = sample_agent_data.copy()
        agent_data["policy_id"] = 99999  # Non-existent policy
        agent = Agent(**agent_data)
        test_db.add(agent)
        
        with pytest.raises(IntegrityError):
            test_db.commit()
    
    def test_agent_default_values(self, test_db: Session, sample_policy, sample_agent_group):
        """Test default values for agent fields."""
        agent = Agent(
            agent_id="TEST_AGENT_DEFAULT",
            name="Test Agent",
            computer_name="TEST-COMPUTER",
            policy_id=sample_policy.id,
            group_id=sample_agent_group.id
        )
        test_db.add(agent)
        test_db.commit()
        test_db.refresh(agent)
        
        assert agent.is_active is True
        assert agent.last_heartbeat is None
    
    def test_agent_relationships(self, test_db: Session, sample_agent):
        """Test agent relationships."""
        # Test policy relationship
        assert sample_agent.policy is not None
        assert sample_agent.policy.id == sample_agent.policy_id
        
        # Test group relationship
        assert sample_agent.group is not None
        assert sample_agent.group.id == sample_agent.group_id
        
        # Test monitoring data relationship (should be empty initially)
        assert sample_agent.monitoring_data == []


class TestMonitoringDataModel:
    """Test cases for MonitoringData model."""
    
    def test_monitoring_data_creation(self, test_db: Session, sample_agent, sample_monitoring_data):
        """Test basic monitoring data creation."""
        data = sample_monitoring_data.copy()
        data["agent_id"] = sample_agent.id
        monitoring_data = MonitoringData(**data)
        test_db.add(monitoring_data)
        test_db.commit()
        test_db.refresh(monitoring_data)
        
        assert monitoring_data.id is not None
        assert monitoring_data.agent_id == sample_agent.id
        assert monitoring_data.app_name == sample_monitoring_data["app_name"]
        assert monitoring_data.window_title == sample_monitoring_data["window_title"]
        assert monitoring_data.category == sample_monitoring_data["category"]
        assert monitoring_data.time_spent == sample_monitoring_data["time_spent"]
        assert monitoring_data.keystrokes == sample_monitoring_data["keystrokes"]
        assert monitoring_data.mouse_clicks == sample_monitoring_data["mouse_clicks"]
        assert monitoring_data.data_type == sample_monitoring_data["data_type"]
        assert monitoring_data.data == sample_monitoring_data["data"]
        assert monitoring_data.timestamp is not None
    
    def test_monitoring_data_required_fields(self, test_db: Session):
        """Test that required fields are enforced."""
        with pytest.raises(IntegrityError):
            data = MonitoringData(
                app_name="chrome",
                window_title="Test Window"
            )
            test_db.add(data)
            test_db.commit()
    
    def test_monitoring_data_foreign_key(self, test_db: Session, sample_monitoring_data):
        """Test foreign key constraint for agent_id."""
        data = sample_monitoring_data.copy()
        data["agent_id"] = 99999  # Non-existent agent
        monitoring_data = MonitoringData(**data)
        test_db.add(monitoring_data)
        
        with pytest.raises(IntegrityError):
            test_db.commit()
    
    def test_monitoring_data_default_values(self, test_db: Session, sample_agent):
        """Test default values for monitoring data fields."""
        data = MonitoringData(
            agent_id=sample_agent.id,
            data_type="application"
        )
        test_db.add(data)
        test_db.commit()
        test_db.refresh(data)
        
        assert data.time_spent == 0.0
        assert data.keystrokes == 0
        assert data.mouse_clicks == 0
        assert data.timestamp is not None
    
    def test_monitoring_data_json_field(self, test_db: Session, sample_agent):
        """Test JSON field handling."""
        data = MonitoringData(
            agent_id=sample_agent.id,
            data_type="application",
            data={"key1": "value1", "key2": 123, "key3": [1, 2, 3]}
        )
        test_db.add(data)
        test_db.commit()
        test_db.refresh(data)
        
        assert isinstance(data.data, dict)
        assert data.data["key1"] == "value1"
        assert data.data["key2"] == 123
        assert data.data["key3"] == [1, 2, 3]
    
    def test_monitoring_data_relationships(self, test_db: Session, sample_monitoring_data_entry):
        """Test monitoring data relationships."""
        # Test agent relationship
        assert sample_monitoring_data_entry.agent is not None
        assert sample_monitoring_data_entry.agent.id == sample_monitoring_data_entry.agent_id


class TestModelRelationships:
    """Test cases for model relationships."""
    
    def test_policy_agent_relationship(self, test_db: Session, sample_policy, sample_agent):
        """Test policy-agent relationship."""
        # Test forward relationship
        assert sample_agent.policy is not None
        assert sample_agent.policy.id == sample_policy.id
        
        # Test reverse relationship
        assert sample_agent in sample_policy.agents
    
    def test_policy_agent_group_relationship(self, test_db: Session, sample_policy, sample_agent_group):
        """Test policy-agent group relationship."""
        # Test forward relationship
        assert sample_agent_group.policy is not None
        assert sample_agent_group.policy.id == sample_policy.id
        
        # Test reverse relationship
        assert sample_agent_group in sample_policy.agent_groups
    
    def test_agent_group_agent_relationship(self, test_db: Session, sample_agent_group, sample_agent):
        """Test agent group-agent relationship."""
        # Test forward relationship
        assert sample_agent.group is not None
        assert sample_agent.group.id == sample_agent_group.id
        
        # Test reverse relationship
        assert sample_agent in sample_agent_group.agents
    
    def test_agent_monitoring_data_relationship(self, test_db: Session, sample_agent, sample_monitoring_data_entry):
        """Test agent-monitoring data relationship."""
        # Test forward relationship
        assert sample_monitoring_data_entry.agent is not None
        assert sample_monitoring_data_entry.agent.id == sample_agent.id
        
        # Test reverse relationship
        assert sample_monitoring_data_entry in sample_agent.monitoring_data
    
    def test_cascade_relationships(self, test_db: Session, sample_policy, sample_agent_group, sample_agent, sample_monitoring_data_entry):
        """Test cascade relationships and data integrity."""
        # Create additional monitoring data
        data2 = MonitoringData(
            agent_id=sample_agent.id,
            app_name="firefox",
            window_title="Firefox Window",
            category="productivity",
            data_type="application"
        )
        test_db.add(data2)
        test_db.commit()
        
        # Verify all relationships are working
        assert len(sample_policy.agents) == 1
        assert len(sample_policy.agent_groups) == 1
        assert len(sample_agent_group.agents) == 1
        assert len(sample_agent.monitoring_data) == 2
        
        # Test that we can query through relationships
        policy_agents = test_db.query(Agent).filter(Agent.policy_id == sample_policy.id).all()
        assert len(policy_agents) == 1
        assert policy_agents[0].id == sample_agent.id
        
        agent_data = test_db.query(MonitoringData).filter(MonitoringData.agent_id == sample_agent.id).all()
        assert len(agent_data) == 2
