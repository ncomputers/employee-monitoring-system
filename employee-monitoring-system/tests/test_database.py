"""
Integration tests for Employee Monitoring System database operations.

This module tests database connection, table creation, data operations, and integrity.
"""

import pytest
import sqlite3
from datetime import datetime, timedelta
from sqlalchemy import text, func
from sqlalchemy.exc import IntegrityError, OperationalError

from app.core.database import engine, Base
from app.models.user import User
from app.models.policy import Policy
from app.models.agent import Agent
from app.models.agent_group import AgentGroup
from app.models.monitoring_data import MonitoringData


@pytest.mark.database
class TestDatabaseConnection:
    """Test database connection and basic operations."""
    
    def test_database_connection(self, test_db_file):
        """Test that database connection works."""
        session, db_path = test_db_file
        
        # Test basic query
        result = session.execute(text("SELECT 1 as test")).fetchone()
        assert result[0] == 1
        
        # Test database file exists
        import os
        assert os.path.exists(db_path)
    
    def test_database_foreign_keys_enabled(self, test_db_file):
        """Test that foreign key constraints are enabled."""
        session, _ = test_db_file
        
        # SQLite foreign key constraints should be enabled
        result = session.execute(text("PRAGMA foreign_keys")).fetchone()
        assert result[0] == 1  # Foreign keys should be enabled


@pytest.mark.database
class TestTableCreation:
    """Test table creation and schema."""
    
    def test_all_tables_created(self, test_db_file):
        """Test that all required tables are created."""
        session, _ = test_db_file
        
        # Get all table names
        result = session.execute(text("SELECT name FROM sqlite_master WHERE type='table'")).fetchall()
        table_names = [row[0] for row in result]
        
        expected_tables = ['users', 'policies', 'agent_groups', 'agents', 'monitoring_data']
        for table in expected_tables:
            assert table in table_names, f"Table {table} not found in database"
    
    def test_table_schemas(self, test_db_file):
        """Test that table schemas are correct."""
        session, _ = test_db_file
        
        # Test users table schema
        result = session.execute(text("PRAGMA table_info(users)")).fetchall()
        user_columns = [row[1] for row in result]
        expected_user_columns = ['id', 'username', 'email', 'hashed_password', 'full_name', 
                               'is_active', 'is_admin', 'last_login', 'login_attempts', 
                               'locked_until', 'created_at', 'updated_at']
        for col in expected_user_columns:
            assert col in user_columns, f"Column {col} not found in users table"
        
        # Test policies table schema
        result = session.execute(text("PRAGMA table_info(policies)")).fetchall()
        policy_columns = [row[1] for row in result]
        expected_policy_columns = ['id', 'name', 'description', 'monitoring_level', 
                                 'screenshot_interval', 'data_retention_days', 'settings',
                                 'is_active', 'track_applications', 'track_websites',
                                 'track_keystrokes', 'track_screenshots', 'track_file_access',
                                 'allowed_applications', 'blocked_applications',
                                 'allowed_websites', 'blocked_websites', 'work_hours_start',
                                 'work_hours_end', 'work_days', 'created_at', 'updated_at']
        for col in expected_policy_columns:
            assert col in policy_columns, f"Column {col} not found in policies table"
    
    def test_indexes_created(self, test_db_file):
        """Test that indexes are created."""
        session, _ = test_db_file
        
        # Get all indexes
        result = session.execute(text("SELECT name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%'")).fetchall()
        index_names = [row[0] for row in result]
        
        expected_indexes = [
            'ix_users_id', 'ix_users_username', 'ix_users_email',
            'ix_policies_id',
            'ix_agent_groups_id',
            'ix_agents_id', 'ix_agents_agent_id',
            'ix_monitoring_data_id'
        ]
        
        for index in expected_indexes:
            assert index in index_names, f"Index {index} not found in database"


@pytest.mark.database
class TestDataOperations:
    """Test data insertion, retrieval, and modification operations."""
    
    def test_user_crud_operations(self, test_db_file):
        """Test complete CRUD operations for users."""
        session, _ = test_db_file
        
        # Create
        user = User(
            username="test_user",
            email="test@example.com",
            hashed_password="hashed_password",
            full_name="Test User"
        )
        session.add(user)
        session.commit()
        user_id = user.id
        assert user_id is not None
        
        # Read
        retrieved_user = session.query(User).filter(User.id == user_id).first()
        assert retrieved_user is not None
        assert retrieved_user.username == "test_user"
        assert retrieved_user.email == "test@example.com"
        
        # Update
        retrieved_user.full_name = "Updated Test User"
        session.commit()
        session.refresh(retrieved_user)
        assert retrieved_user.full_name == "Updated Test User"
        
        # Delete
        session.delete(retrieved_user)
        session.commit()
        deleted_user = session.query(User).filter(User.id == user_id).first()
        assert deleted_user is None
    
    def test_policy_crud_operations(self, test_db_file):
        """Test complete CRUD operations for policies."""
        session, _ = test_db_file
        
        # Create
        policy = Policy(
            name="Test Policy",
            description="Test monitoring policy",
            monitoring_level="standard",
            settings={"test": "value"},
            allowed_applications=["chrome", "firefox"]
        )
        session.add(policy)
        session.commit()
        policy_id = policy.id
        assert policy_id is not None
        
        # Read
        retrieved_policy = session.query(Policy).filter(Policy.id == policy_id).first()
        assert retrieved_policy is not None
        assert retrieved_policy.name == "Test Policy"
        assert retrieved_policy.settings == {"test": "value"}
        assert retrieved_policy.allowed_applications == ["chrome", "firefox"]
        
        # Update
        retrieved_policy.monitoring_level = "strict"
        retrieved_policy.settings = {"updated": "value"}
        session.commit()
        session.refresh(retrieved_policy)
        assert retrieved_policy.monitoring_level == "strict"
        assert retrieved_policy.settings == {"updated": "value"}
        
        # Delete
        session.delete(retrieved_policy)
        session.commit()
        deleted_policy = session.query(Policy).filter(Policy.id == policy_id).first()
        assert deleted_policy is None
    
    def test_agent_crud_operations(self, test_db_file):
        """Test complete CRUD operations for agents."""
        session, _ = test_db_file
        
        # Create policy and group first
        policy = Policy(name="Test Policy", description="Test policy")
        session.add(policy)
        session.commit()
        
        group = AgentGroup(name="Test Group", description="Test group", policy_id=policy.id)
        session.add(group)
        session.commit()
        
        # Create agent
        agent = Agent(
            agent_id="TEST_AGENT_001",
            name="Test Agent",
            computer_name="TEST-COMPUTER",
            policy_id=policy.id,
            group_id=group.id
        )
        session.add(agent)
        session.commit()
        agent_id = agent.id
        assert agent_id is not None
        
        # Read
        retrieved_agent = session.query(Agent).filter(Agent.id == agent_id).first()
        assert retrieved_agent is not None
        assert retrieved_agent.agent_id == "TEST_AGENT_001"
        assert retrieved_agent.policy_id == policy.id
        assert retrieved_agent.group_id == group.id
        
        # Update
        retrieved_agent.is_active = False
        session.commit()
        session.refresh(retrieved_agent)
        assert retrieved_agent.is_active is False
        
        # Delete
        session.delete(retrieved_agent)
        session.delete(group)
        session.delete(policy)
        session.commit()
        deleted_agent = session.query(Agent).filter(Agent.id == agent_id).first()
        assert deleted_agent is None
    
    def test_monitoring_data_crud_operations(self, test_db_file):
        """Test complete CRUD operations for monitoring data."""
        session, _ = test_db_file
        
        # Create policy, group, and agent first
        policy = Policy(name="Test Policy", description="Test policy")
        session.add(policy)
        session.commit()
        
        group = AgentGroup(name="Test Group", description="Test group", policy_id=policy.id)
        session.add(group)
        session.commit()
        
        agent = Agent(
            agent_id="TEST_AGENT_001",
            name="Test Agent",
            computer_name="TEST-COMPUTER",
            policy_id=policy.id,
            group_id=group.id
        )
        session.add(agent)
        session.commit()
        
        # Create monitoring data
        data = MonitoringData(
            agent_id=agent.id,
            app_name="chrome",
            window_title="Test Window",
            category="productivity",
            time_spent=300.0,
            data_type="application",
            data={"memory": 1024}
        )
        session.add(data)
        session.commit()
        data_id = data.id
        assert data_id is not None
        
        # Read
        retrieved_data = session.query(MonitoringData).filter(MonitoringData.id == data_id).first()
        assert retrieved_data is not None
        assert retrieved_data.app_name == "chrome"
        assert retrieved_data.time_spent == 300.0
        assert retrieved_data.data == {"memory": 1024}
        
        # Update
        retrieved_data.time_spent = 600.0
        retrieved_data.data = {"memory": 2048}
        session.commit()
        session.refresh(retrieved_data)
        assert retrieved_data.time_spent == 600.0
        assert retrieved_data.data == {"memory": 2048}
        
        # Delete
        session.delete(retrieved_data)
        session.delete(agent)
        session.delete(group)
        session.delete(policy)
        session.commit()
        deleted_data = session.query(MonitoringData).filter(MonitoringData.id == data_id).first()
        assert deleted_data is None


@pytest.mark.database
class TestDataIntegrity:
    """Test data integrity constraints and foreign key relationships."""
    
    def test_foreign_key_constraints(self, test_db_file):
        """Test foreign key constraint enforcement."""
        session, _ = test_db_file
        
        # Test agent with invalid policy_id
        with pytest.raises(IntegrityError):
            agent = Agent(
                agent_id="TEST_AGENT_001",
                name="Test Agent",
                computer_name="TEST-COMPUTER",
                policy_id=99999  # Non-existent policy
            )
            session.add(agent)
            session.commit()
    
    def test_unique_constraints(self, test_db_file):
        """Test unique constraint enforcement."""
        session, _ = test_db_file
        
        # Create first user
        user1 = User(
            username="test_user",
            email="test1@example.com",
            hashed_password="password1"
        )
        session.add(user1)
        session.commit()
        
        # Try to create user with same username
        with pytest.raises(IntegrityError):
            user2 = User(
                username="test_user",  # Same username
                email="test2@example.com",
                hashed_password="password2"
            )
            session.add(user2)
            session.commit()
    
    def test_not_null_constraints(self, test_db_file):
        """Test NOT NULL constraint enforcement."""
        session, _ = test_db_file
        
        # Try to create user without required fields
        with pytest.raises(IntegrityError):
            user = User(
                email="test@example.com",
                hashed_password="password"
                # Missing username
            )
            session.add(user)
            session.commit()
    
    def test_cascade_operations(self, test_db_file):
        """Test cascade operations and data consistency."""
        session, _ = test_db_file
        
        # Create policy with agents and monitoring data
        policy = Policy(name="Test Policy", description="Test policy")
        session.add(policy)
        session.commit()
        
        group = AgentGroup(name="Test Group", description="Test group", policy_id=policy.id)
        session.add(group)
        session.commit()
        
        agent = Agent(
            agent_id="TEST_AGENT_001",
            name="Test Agent",
            computer_name="TEST-COMPUTER",
            policy_id=policy.id,
            group_id=group.id
        )
        session.add(agent)
        session.commit()
        
        # Create monitoring data
        data1 = MonitoringData(
            agent_id=agent.id,
            app_name="chrome",
            data_type="application"
        )
        data2 = MonitoringData(
            agent_id=agent.id,
            app_name="firefox",
            data_type="application"
        )
        session.add_all([data1, data2])
        session.commit()
        
        # Verify relationships
        assert len(policy.agents) == 1
        assert len(policy.agent_groups) == 1
        assert len(group.agents) == 1
        assert len(agent.monitoring_data) == 2
        
        # Test that we can query through relationships
        policy_agents = session.query(Agent).filter(Agent.policy_id == policy.id).all()
        assert len(policy_agents) == 1
        
        agent_data = session.query(MonitoringData).filter(MonitoringData.agent_id == agent.id).all()
        assert len(agent_data) == 2


@pytest.mark.database
class TestComplexQueries:
    """Test complex queries and data relationships."""
    
    def test_join_queries(self, test_db_file):
        """Test JOIN queries across related tables."""
        session, _ = test_db_file
        
        # Create test data
        policy = Policy(name="Test Policy", description="Test policy")
        session.add(policy)
        session.commit()
        
        group = AgentGroup(name="Test Group", description="Test group", policy_id=policy.id)
        session.add(group)
        session.commit()
        
        agent1 = Agent(
            agent_id="AGENT_001",
            name="Agent 1",
            computer_name="COMPUTER-1",
            policy_id=policy.id,
            group_id=group.id
        )
        agent2 = Agent(
            agent_id="AGENT_002",
            name="Agent 2",
            computer_name="COMPUTER-2",
            policy_id=policy.id,
            group_id=group.id
        )
        session.add_all([agent1, agent2])
        session.commit()
        
        # Create monitoring data
        data1 = MonitoringData(
            agent_id=agent1.id,
            app_name="chrome",
            time_spent=300.0,
            data_type="application"
        )
        data2 = MonitoringData(
            agent_id=agent1.id,
            app_name="firefox",
            time_spent=200.0,
            data_type="application"
        )
        data3 = MonitoringData(
            agent_id=agent2.id,
            app_name="chrome",
            time_spent=400.0,
            data_type="application"
        )
        session.add_all([data1, data2, data3])
        session.commit()
        
        # Test JOIN query: Get agents with their monitoring data count
        result = session.query(
            Agent.name,
            Agent.computer_name,
            func.count(MonitoringData.id).label('data_count'),
            func.sum(MonitoringData.time_spent).label('total_time')
        ).outerjoin(MonitoringData).group_by(Agent.id).all()
        
        assert len(result) == 2
        
        # Find agent with most monitoring data
        agent_with_most_data = max(result, key=lambda x: x.data_count)
        assert agent_with_most_data.data_count == 2  # Agent 1 has 2 data entries
        assert agent_with_most_data.total_time == 500.0  # 300 + 200
    
    def test_filtering_queries(self, test_db_file):
        """Test filtering and conditional queries."""
        session, _ = test_db_file
        
        # Create test data
        policy1 = Policy(name="Policy 1", monitoring_level="standard")
        policy2 = Policy(name="Policy 2", monitoring_level="strict")
        session.add_all([policy1, policy2])
        session.commit()
        
        group1 = AgentGroup(name="Group 1", policy_id=policy1.id)
        group2 = AgentGroup(name="Group 2", policy_id=policy2.id)
        session.add_all([group1, group2])
        session.commit()
        
        agent1 = Agent(
            agent_id="AGENT_001",
            name="Agent 1",
            computer_name="COMPUTER-1",
            policy_id=policy1.id,
            group_id=group1.id,
            is_active=True
        )
        agent2 = Agent(
            agent_id="AGENT_002",
            name="Agent 2",
            computer_name="COMPUTER-2",
            policy_id=policy2.id,
            group_id=group2.id,
            is_active=False
        )
        session.add_all([agent1, agent2])
        session.commit()
        
        # Test filtering by policy
        agents_by_policy1 = session.query(Agent).filter(Agent.policy_id == policy1.id).all()
        assert len(agents_by_policy1) == 1
        assert agents_by_policy1[0].name == "Agent 1"
        
        # Test filtering by active status
        active_agents = session.query(Agent).filter(Agent.is_active == True).all()
        assert len(active_agents) == 1
        assert active_agents[0].name == "Agent 1"
        
        # Test filtering by monitoring level through policy
        strict_agents = session.query(Agent).join(Policy).filter(Policy.monitoring_level == "strict").all()
        assert len(strict_agents) == 1
        assert strict_agents[0].name == "Agent 2"
    
    def test_aggregation_queries(self, test_db_file):
        """Test aggregation and statistical queries."""
        session, _ = test_db_file
        
        # Create test data
        policy = Policy(name="Test Policy", description="Test policy")
        session.add(policy)
        session.commit()
        
        group = AgentGroup(name="Test Group", description="Test group", policy_id=policy.id)
        session.add(group)
        session.commit()
        
        agent = Agent(
            agent_id="TEST_AGENT_001",
            name="Test Agent",
            computer_name="TEST-COMPUTER",
            policy_id=policy.id,
            group_id=group.id
        )
        session.add(agent)
        session.commit()
        
        # Create monitoring data with different timestamps
        now = datetime.now()
        data_entries = []
        for i in range(5):
            data = MonitoringData(
                agent_id=agent.id,
                app_name=f"app_{i}",
                time_spent=100.0 * (i + 1),
                keystrokes=50 * (i + 1),
                data_type="application",
                timestamp=now - timedelta(hours=i)
            )
            data_entries.append(data)
        
        session.add_all(data_entries)
        session.commit()
        
        # Test aggregation queries
        total_time = session.query(func.sum(MonitoringData.time_spent)).filter(
            MonitoringData.agent_id == agent.id
        ).scalar()
        assert total_time == 1500.0  # 100 + 200 + 300 + 400 + 500
        
        avg_time = session.query(func.avg(MonitoringData.time_spent)).filter(
            MonitoringData.agent_id == agent.id
        ).scalar()
        assert avg_time == 300.0  # 1500 / 5
        
        max_time = session.query(func.max(MonitoringData.time_spent)).filter(
            MonitoringData.agent_id == agent.id
        ).scalar()
        assert max_time == 500.0
        
        data_count = session.query(func.count(MonitoringData.id)).filter(
            MonitoringData.agent_id == agent.id
        ).scalar()
        assert data_count == 5


@pytest.mark.database
@pytest.mark.performance
class TestPerformance:
    """Test database performance with larger datasets."""
    
    @pytest.mark.slow
    def test_large_dataset_performance(self, test_db_file):
        """Test performance with larger datasets."""
        session, _ = test_db_file
        
        # Create policy and group
        policy = Policy(name="Performance Test Policy", description="Test policy")
        session.add(policy)
        session.commit()
        
        group = AgentGroup(name="Performance Test Group", description="Test group", policy_id=policy.id)
        session.add(group)
        session.commit()
        
        # Create multiple agents
        agents = []
        for i in range(10):
            agent = Agent(
                agent_id=f"PERF_AGENT_{i:03d}",
                name=f"Performance Agent {i}",
                computer_name=f"PERF-{i:03d}",
                policy_id=policy.id,
                group_id=group.id
            )
            agents.append(agent)
            session.add(agent)
        session.commit()
        
        # Create monitoring data for each agent
        monitoring_data = []
        for agent in agents:
            for j in range(5):  # 5 data entries per agent
                data = MonitoringData(
                    agent_id=agent.id,
                    app_name=f"app_{j}",
                    window_title=f"Window {j}",
                    category="productivity",
                    time_spent=100.0,
                    data_type="application"
                )
                monitoring_data.append(data)
        
        session.add_all(monitoring_data)
        session.commit()
        
        # Test query performance
        import time
        start_time = time.time()
        
        # Complex query: Get all agents with their data count and total time
        result = session.query(
            Agent.name,
            Agent.computer_name,
            func.count(MonitoringData.id).label('data_count'),
            func.sum(MonitoringData.time_spent).label('total_time')
        ).outerjoin(MonitoringData).group_by(Agent.id).all()
        
        end_time = time.time()
        query_time = end_time - start_time
        
        # Verify results
        assert len(result) == 10
        for row in result:
            assert row.data_count == 5
            assert row.total_time == 500.0  # 5 * 100.0
        
        # Query should complete in reasonable time (less than 1 second)
        assert query_time < 1.0, f"Query took too long: {query_time:.3f}s"
