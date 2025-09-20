#!/usr/bin/env python3
"""
Simple test setup verification script.

This script tests if our database models and test setup work correctly.
"""

import os
import sys
import tempfile
from pathlib import Path

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all imports work correctly."""
    print("Testing imports...")
    
    try:
        from app.core.database import engine, Base, SessionLocal
        print("✅ Database imports successful")
    except Exception as e:
        print(f"❌ Database import failed: {e}")
        return False
    
    try:
        from app.models.user import User
        from app.models.policy import Policy
        from app.models.agent import Agent
        from app.models.agent_group import AgentGroup
        from app.models.monitoring_data import MonitoringData
        print("✅ Model imports successful")
    except Exception as e:
        print(f"❌ Model import failed: {e}")
        return False
    
    try:
        from app.core.config import settings
        print("✅ Config import successful")
    except Exception as e:
        print(f"❌ Config import failed: {e}")
        return False
    
    return True

def test_database_creation():
    """Test database creation."""
    print("\nTesting database creation...")
    
    try:
        from app.core.database import engine, Base
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        
        # Create temporary database
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        temp_file.close()
        
        # Create engine
        test_engine = create_engine(
            f"sqlite:///{temp_file.name}",
            connect_args={"foreign_keys": 1}
        )
        
        # Create tables
        Base.metadata.create_all(bind=test_engine)
        print("✅ Database tables created successfully")
        
        # Test session
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
        session = SessionLocal()
        
        # Test basic query
        from sqlalchemy import text
        result = session.execute(text("SELECT 1 as test")).fetchone()
        assert result[0] == 1
        print("✅ Database connection successful")
        
        session.close()
        
        # Clean up
        os.unlink(temp_file.name)
        
        return True
        
    except Exception as e:
        print(f"❌ Database creation failed: {e}")
        return False

def test_model_creation():
    """Test model creation."""
    print("\nTesting model creation...")
    
    try:
        from app.core.database import Base
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from app.models.user import User
        from app.models.policy import Policy
        from app.models.agent import Agent
        from app.models.agent_group import AgentGroup
        from app.models.monitoring_data import MonitoringData
        
        # Create temporary database
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        temp_file.close()
        
        test_engine = create_engine(
            f"sqlite:///{temp_file.name}",
            connect_args={"foreign_keys": 1}
        )
        Base.metadata.create_all(bind=test_engine)
        
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
        session = SessionLocal()
        
        # Test User creation
        user = User(
            username="test_user",
            email="test@example.com",
            hashed_password="hashed_password"
        )
        session.add(user)
        session.commit()
        print("✅ User model creation successful")
        
        # Test Policy creation
        policy = Policy(
            name="Test Policy",
            description="Test policy"
        )
        session.add(policy)
        session.commit()
        print("✅ Policy model creation successful")
        
        # Test AgentGroup creation
        group = AgentGroup(
            name="Test Group",
            description="Test group",
            policy_id=policy.id
        )
        session.add(group)
        session.commit()
        print("✅ AgentGroup model creation successful")
        
        # Test Agent creation
        agent = Agent(
            agent_id="TEST_AGENT_001",
            name="Test Agent",
            computer_name="TEST-COMPUTER",
            policy_id=policy.id,
            group_id=group.id
        )
        session.add(agent)
        session.commit()
        print("✅ Agent model creation successful")
        
        # Test MonitoringData creation
        data = MonitoringData(
            agent_id=agent.id,
            app_name="chrome",
            data_type="application"
        )
        session.add(data)
        session.commit()
        print("✅ MonitoringData model creation successful")
        
        session.close()
        
        # Clean up
        os.unlink(temp_file.name)
        
        return True
        
    except Exception as e:
        print(f"❌ Model creation failed: {e}")
        return False

def test_pytest_availability():
    """Test if pytest is available."""
    print("\nTesting pytest availability...")
    
    try:
        import pytest
        print(f"✅ Pytest available: version {pytest.__version__}")
        return True
    except ImportError:
        print("❌ Pytest not available")
        return False

def main():
    """Main test function."""
    print("Employee Monitoring System - Setup Verification")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_database_creation,
        test_model_creation,
        test_pytest_availability
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 60)
    print(f"SETUP VERIFICATION: {passed}/{total} tests passed")
    print("=" * 60)
    
    if passed == total:
        print("🎉 All setup tests passed! The database foundation is ready.")
        print("\nYou can now run:")
        print("  - python run_tests.py --unit (unit tests only)")
        print("  - python run_tests.py --integration (integration tests only)")
        print("  - python run_tests.py --coverage (all tests with coverage)")
        print("  - python -m pytest tests/ -v (run all tests)")
    else:
        print("⚠️  Some setup tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
