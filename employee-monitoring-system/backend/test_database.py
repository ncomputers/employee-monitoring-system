#!/usr/bin/env python3
"""
Comprehensive Database Testing Suite for Employee Monitoring System

This script tests:
1. Database connection
2. Table creation
3. Data insertion and retrieval
4. Relationships between tables
5. Complex queries
6. Data integrity constraints

Run with: python test_database.py
"""

import os
import sys
import sqlite3
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.database import engine, SessionLocal, Base
from app.models.user import User
from app.models.policy import Policy
from app.models.agent import Agent
from app.models.agent_group import AgentGroup
from app.models.monitoring_data import MonitoringData
from app.core.config import settings

class DatabaseTester:
    def __init__(self):
        self.db_path = settings.database_url.replace("sqlite:///", "")
        self.session = None
        self.test_results = []
        
    def log_test(self, test_name: str, success: bool, message: str = ""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = f"{status} {test_name}"
        if message:
            result += f" - {message}"
        print(result)
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message
        })
        
    def test_database_connection(self):
        """Test 1: Database connection"""
        try:
            # Test SQLite connection
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            conn.close()
            
            if result[0] == 1:
                self.log_test("Database Connection", True, "SQLite connection successful")
                return True
            else:
                self.log_test("Database Connection", False, "Unexpected query result")
                return False
        except Exception as e:
            self.log_test("Database Connection", False, f"Connection failed: {str(e)}")
            return False
    
    def test_table_creation(self):
        """Test 2: Table creation"""
        try:
            # Create all tables
            Base.metadata.create_all(bind=engine)
            
            # Verify tables exist
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            conn.close()
            
            expected_tables = ['users', 'policies', 'agent_groups', 'agents', 'monitoring_data']
            missing_tables = [table for table in expected_tables if table not in tables]
            
            if not missing_tables:
                self.log_test("Table Creation", True, f"All tables created: {tables}")
                return True
            else:
                self.log_test("Table Creation", False, f"Missing tables: {missing_tables}")
                return False
        except Exception as e:
            self.log_test("Table Creation", False, f"Table creation failed: {str(e)}")
            return False
    
    def test_user_operations(self):
        """Test 3: User record operations"""
        try:
            self.session = SessionLocal()
            
            # Test user creation
            test_user = User(
                username="test_user",
                email="test@example.com",
                hashed_password="hashed_password_123",
                full_name="Test User",
                is_active=True,
                is_admin=False
            )
            self.session.add(test_user)
            self.session.commit()
            
            # Test user retrieval
            retrieved_user = self.session.query(User).filter(User.username == "test_user").first()
            
            if retrieved_user and retrieved_user.email == "test@example.com":
                self.log_test("User Operations", True, f"User created and retrieved: {retrieved_user.username}")
                
                # Test user update
                retrieved_user.full_name = "Updated Test User"
                self.session.commit()
                
                # Test user deletion
                self.session.delete(retrieved_user)
                self.session.commit()
                
                self.log_test("User CRUD", True, "User create, read, update, delete successful")
                return True
            else:
                self.log_test("User Operations", False, "User retrieval failed")
                return False
        except Exception as e:
            self.log_test("User Operations", False, f"User operations failed: {str(e)}")
            return False
        finally:
            if self.session:
                self.session.close()
    
    def test_policy_operations(self):
        """Test 4: Policy record operations"""
        try:
            self.session = SessionLocal()
            
            # Test policy creation
            test_policy = Policy(
                name="Test Policy",
                description="Test monitoring policy",
                monitoring_level="standard",
                screenshot_interval=300,
                data_retention_days=30,
                settings={"test_setting": "test_value"},
                track_applications=True,
                track_websites=True,
                allowed_applications=["chrome", "firefox"],
                blocked_applications=["gaming"],
                work_hours_start="09:00",
                work_hours_end="17:00",
                work_days=[1, 2, 3, 4, 5]
            )
            self.session.add(test_policy)
            self.session.commit()
            
            # Test policy retrieval
            retrieved_policy = self.session.query(Policy).filter(Policy.name == "Test Policy").first()
            
            if retrieved_policy and retrieved_policy.monitoring_level == "standard":
                self.log_test("Policy Operations", True, f"Policy created and retrieved: {retrieved_policy.name}")
                
                # Test policy update
                retrieved_policy.monitoring_level = "strict"
                self.session.commit()
                
                # Test policy deletion
                self.session.delete(retrieved_policy)
                self.session.commit()
                
                self.log_test("Policy CRUD", True, "Policy create, read, update, delete successful")
                return True
            else:
                self.log_test("Policy Operations", False, "Policy retrieval failed")
                return False
        except Exception as e:
            self.log_test("Policy Operations", False, f"Policy operations failed: {str(e)}")
            return False
        finally:
            if self.session:
                self.session.close()
    
    def test_agent_group_operations(self):
        """Test 5: AgentGroup record operations"""
        try:
            self.session = SessionLocal()
            
            # First create a policy for the agent group
            policy = Policy(
                name="Test Policy for Group",
                description="Test policy for agent group",
                monitoring_level="standard"
            )
            self.session.add(policy)
            self.session.commit()
            
            # Test agent group creation
            test_group = AgentGroup(
                name="Test Agent Group",
                description="Test group for agents",
                policy_id=policy.id
            )
            self.session.add(test_group)
            self.session.commit()
            
            # Test agent group retrieval
            retrieved_group = self.session.query(AgentGroup).filter(AgentGroup.name == "Test Agent Group").first()
            
            if retrieved_group and retrieved_group.policy_id == policy.id:
                self.log_test("AgentGroup Operations", True, f"AgentGroup created and retrieved: {retrieved_group.name}")
                
                # Test agent group update
                retrieved_group.description = "Updated Test Group"
                self.session.commit()
                
                # Test agent group deletion
                self.session.delete(retrieved_group)
                self.session.delete(policy)  # Clean up policy too
                self.session.commit()
                
                self.log_test("AgentGroup CRUD", True, "AgentGroup create, read, update, delete successful")
                return True
            else:
                self.log_test("AgentGroup Operations", False, "AgentGroup retrieval failed")
                return False
        except Exception as e:
            self.log_test("AgentGroup Operations", False, f"AgentGroup operations failed: {str(e)}")
            return False
        finally:
            if self.session:
                self.session.close()
    
    def test_agent_operations(self):
        """Test 6: Agent record operations"""
        try:
            self.session = SessionLocal()
            
            # Create policy and group for agent
            policy = Policy(
                name="Test Policy for Agent",
                description="Test policy for agent",
                monitoring_level="standard"
            )
            self.session.add(policy)
            self.session.commit()
            
            group = AgentGroup(
                name="Test Group for Agent",
                description="Test group for agent",
                policy_id=policy.id
            )
            self.session.add(group)
            self.session.commit()
            
            # Test agent creation
            test_agent = Agent(
                agent_id="TEST_AGENT_001",
                name="Test Agent",
                computer_name="TEST-COMPUTER",
                ip_address="192.168.1.100",
                mac_address="00:1B:44:11:3A:B7",
                os_version="Windows 11 Pro",
                is_active=True,
                policy_id=policy.id,
                group_id=group.id
            )
            self.session.add(test_agent)
            self.session.commit()
            
            # Test agent retrieval
            retrieved_agent = self.session.query(Agent).filter(Agent.agent_id == "TEST_AGENT_001").first()
            
            if retrieved_agent and retrieved_agent.computer_name == "TEST-COMPUTER":
                self.log_test("Agent Operations", True, f"Agent created and retrieved: {retrieved_agent.name}")
                
                # Test agent update
                retrieved_agent.is_active = False
                self.session.commit()
                
                # Test agent deletion
                self.session.delete(retrieved_agent)
                self.session.delete(group)
                self.session.delete(policy)
                self.session.commit()
                
                self.log_test("Agent CRUD", True, "Agent create, read, update, delete successful")
                return True
            else:
                self.log_test("Agent Operations", False, "Agent retrieval failed")
                return False
        except Exception as e:
            self.log_test("Agent Operations", False, f"Agent operations failed: {str(e)}")
            return False
        finally:
            if self.session:
                self.session.close()
    
    def test_monitoring_data_operations(self):
        """Test 7: MonitoringData record operations"""
        try:
            self.session = SessionLocal()
            
            # Create policy, group, and agent for monitoring data
            policy = Policy(
                name="Test Policy for Monitoring",
                description="Test policy for monitoring data",
                monitoring_level="standard"
            )
            self.session.add(policy)
            self.session.commit()
            
            group = AgentGroup(
                name="Test Group for Monitoring",
                description="Test group for monitoring data",
                policy_id=policy.id
            )
            self.session.add(group)
            self.session.commit()
            
            agent = Agent(
                agent_id="TEST_MONITORING_001",
                name="Test Monitoring Agent",
                computer_name="TEST-MONITORING",
                policy_id=policy.id,
                group_id=group.id
            )
            self.session.add(agent)
            self.session.commit()
            
            # Test monitoring data creation
            test_data = MonitoringData(
                agent_id=agent.id,
                app_name="chrome",
                window_title="Test Window",
                category="productivity",
                time_spent=300.0,
                keystrokes=150,
                mouse_clicks=25,
                data_type="application",
                data={"memory_usage": 1048576, "cpu_usage": 2.5}
            )
            self.session.add(test_data)
            self.session.commit()
            
            # Test monitoring data retrieval
            retrieved_data = self.session.query(MonitoringData).filter(MonitoringData.agent_id == agent.id).first()
            
            if retrieved_data and retrieved_data.app_name == "chrome":
                self.log_test("MonitoringData Operations", True, f"MonitoringData created and retrieved: {retrieved_data.app_name}")
                
                # Test monitoring data update
                retrieved_data.time_spent = 600.0
                self.session.commit()
                
                # Test monitoring data deletion
                self.session.delete(retrieved_data)
                self.session.delete(agent)
                self.session.delete(group)
                self.session.delete(policy)
                self.session.commit()
                
                self.log_test("MonitoringData CRUD", True, "MonitoringData create, read, update, delete successful")
                return True
            else:
                self.log_test("MonitoringData Operations", False, "MonitoringData retrieval failed")
                return False
        except Exception as e:
            self.log_test("MonitoringData Operations", False, f"MonitoringData operations failed: {str(e)}")
            return False
        finally:
            if self.session:
                self.session.close()
    
    def test_relationships(self):
        """Test 8: Table relationships and complex queries"""
        try:
            self.session = SessionLocal()
            
            # Create test data with relationships
            policy = Policy(
                name="Test Relationship Policy",
                description="Test policy for relationships",
                monitoring_level="standard"
            )
            self.session.add(policy)
            self.session.commit()
            
            group = AgentGroup(
                name="Test Relationship Group",
                description="Test group for relationships",
                policy_id=policy.id
            )
            self.session.add(group)
            self.session.commit()
            
            agent = Agent(
                agent_id="TEST_REL_001",
                name="Test Relationship Agent",
                computer_name="TEST-REL",
                policy_id=policy.id,
                group_id=group.id
            )
            self.session.add(agent)
            self.session.commit()
            
            # Create multiple monitoring data entries
            for i in range(3):
                data = MonitoringData(
                    agent_id=agent.id,
                    app_name=f"app_{i}",
                    window_title=f"Window {i}",
                    category="productivity",
                    time_spent=100.0 * (i + 1),
                    data_type="application"
                )
                self.session.add(data)
            self.session.commit()
            
            # Test relationship queries
            # 1. Get agents by policy
            agents_by_policy = self.session.query(Agent).filter(Agent.policy_id == policy.id).all()
            
            # 2. Get monitoring data by agent
            data_by_agent = self.session.query(MonitoringData).filter(MonitoringData.agent_id == agent.id).all()
            
            # 3. Get policy with all related agents
            policy_with_agents = self.session.query(Policy).filter(Policy.id == policy.id).first()
            related_agents = policy_with_agents.agents if policy_with_agents else []
            
            # 4. Get agent with all monitoring data
            agent_with_data = self.session.query(Agent).filter(Agent.id == agent.id).first()
            related_data = agent_with_data.monitoring_data if agent_with_data else []
            
            if (len(agents_by_policy) == 1 and 
                len(data_by_agent) == 3 and 
                len(related_agents) == 1 and 
                len(related_data) == 3):
                self.log_test("Relationships", True, f"All relationship queries successful - Agents: {len(agents_by_policy)}, Data: {len(data_by_agent)}")
                
                # Test complex query: Get agents with their monitoring data count
                complex_query = self.session.query(
                    Agent.name,
                    Agent.computer_name,
                    func.count(MonitoringData.id).label('data_count')
                ).outerjoin(MonitoringData).group_by(Agent.id).all()
                
                if complex_query and complex_query[0].data_count == 3:
                    self.log_test("Complex Queries", True, f"Complex query successful: {complex_query[0].name} has {complex_query[0].data_count} data entries")
                else:
                    self.log_test("Complex Queries", False, "Complex query failed")
                
                # Clean up
                self.session.query(MonitoringData).filter(MonitoringData.agent_id == agent.id).delete()
                self.session.delete(agent)
                self.session.delete(group)
                self.session.delete(policy)
                self.session.commit()
                
                return True
            else:
                self.log_test("Relationships", False, f"Relationship queries failed - Agents: {len(agents_by_policy)}, Data: {len(data_by_agent)}")
                return False
        except Exception as e:
            self.log_test("Relationships", False, f"Relationship testing failed: {str(e)}")
            return False
        finally:
            if self.session:
                self.session.close()
    
    def test_data_integrity(self):
        """Test 9: Data integrity constraints"""
        try:
            self.session = SessionLocal()
            
            # Test unique constraints
            # Try to create duplicate username
            user1 = User(
                username="duplicate_user",
                email="user1@example.com",
                hashed_password="password1"
            )
            user2 = User(
                username="duplicate_user",  # Same username
                email="user2@example.com",
                hashed_password="password2"
            )
            
            self.session.add(user1)
            self.session.commit()
            
            try:
                self.session.add(user2)
                self.session.commit()
                self.log_test("Data Integrity", False, "Duplicate username constraint failed")
                return False
            except Exception:
                self.session.rollback()
                self.log_test("Unique Constraints", True, "Username uniqueness constraint working")
            
            # Test foreign key constraints
            try:
                # Try to create agent with non-existent policy_id
                invalid_agent = Agent(
                    agent_id="INVALID_AGENT",
                    name="Invalid Agent",
                    computer_name="INVALID",
                    policy_id=99999  # Non-existent policy
                )
                self.session.add(invalid_agent)
                self.session.commit()
                self.log_test("Data Integrity", False, "Foreign key constraint failed")
                return False
            except Exception:
                self.session.rollback()
                self.log_test("Foreign Key Constraints", True, "Foreign key constraints working")
            
            # Clean up
            self.session.query(User).filter(User.username == "duplicate_user").delete()
            self.session.commit()
            
            self.log_test("Data Integrity", True, "All data integrity constraints working")
            return True
        except Exception as e:
            self.log_test("Data Integrity", False, f"Data integrity testing failed: {str(e)}")
            return False
        finally:
            if self.session:
                self.session.close()
    
    def test_performance(self):
        """Test 10: Basic performance testing"""
        try:
            self.session = SessionLocal()
            
            # Create test data for performance testing
            policy = Policy(
                name="Performance Test Policy",
                description="Policy for performance testing",
                monitoring_level="standard"
            )
            self.session.add(policy)
            self.session.commit()
            
            group = AgentGroup(
                name="Performance Test Group",
                description="Group for performance testing",
                policy_id=policy.id
            )
            self.session.add(group)
            self.session.commit()
            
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
                self.session.add(agent)
            self.session.commit()
            
            # Create monitoring data for each agent
            start_time = datetime.now()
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
                    self.session.add(data)
            self.session.commit()
            
            # Test query performance
            query_start = datetime.now()
            
            # Complex query: Get all agents with their data count and total time
            result = self.session.query(
                Agent.name,
                Agent.computer_name,
                func.count(MonitoringData.id).label('data_count'),
                func.sum(MonitoringData.time_spent).label('total_time')
            ).outerjoin(MonitoringData).group_by(Agent.id).all()
            
            query_end = datetime.now()
            query_time = (query_end - query_start).total_seconds()
            
            # Clean up
            self.session.query(MonitoringData).filter(MonitoringData.agent_id.in_([a.id for a in agents])).delete()
            self.session.query(Agent).filter(Agent.id.in_([a.id for a in agents])).delete()
            self.session.delete(group)
            self.session.delete(policy)
            self.session.commit()
            
            if query_time < 1.0:  # Should complete in less than 1 second
                self.log_test("Performance", True, f"Query completed in {query_time:.3f}s with {len(result)} results")
                return True
            else:
                self.log_test("Performance", False, f"Query too slow: {query_time:.3f}s")
                return False
        except Exception as e:
            self.log_test("Performance", False, f"Performance testing failed: {str(e)}")
            return False
        finally:
            if self.session:
                self.session.close()
    
    def run_all_tests(self):
        """Run all database tests"""
        print("=" * 60)
        print("EMPLOYEE MONITORING SYSTEM - DATABASE TESTING SUITE")
        print("=" * 60)
        print()
        
        tests = [
            self.test_database_connection,
            self.test_table_creation,
            self.test_user_operations,
            self.test_policy_operations,
            self.test_agent_group_operations,
            self.test_agent_operations,
            self.test_monitoring_data_operations,
            self.test_relationships,
            self.test_data_integrity,
            self.test_performance
        ]
        
        passed = 0
        total = len(tests)
        
        for test in tests:
            try:
                if test():
                    passed += 1
            except Exception as e:
                print(f"❌ ERROR in {test.__name__}: {str(e)}")
            print()
        
        print("=" * 60)
        print(f"TEST SUMMARY: {passed}/{total} tests passed")
        print("=" * 60)
        
        if passed == total:
            print("🎉 ALL TESTS PASSED! Database foundation is solid.")
        else:
            print("⚠️  Some tests failed. Check the issues above.")
        
        return passed == total

def main():
    """Main function to run database tests"""
    tester = DatabaseTester()
    success = tester.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
