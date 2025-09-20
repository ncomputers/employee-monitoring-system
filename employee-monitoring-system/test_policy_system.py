#!/usr/bin/env python3
"""
Comprehensive Policy Management System Test
Tests all components of the policy management system
"""

import asyncio
import json
import sys
import os
from datetime import datetime, timezone
from typing import Dict, Any

# Add the backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend'))

from app.core.database import SessionLocal, engine, Base
from app.models.policy import Policy
from app.models.policy_template import PolicyTemplate
from app.models.policy_violation import PolicyViolation
from app.models.policy_compliance import PolicyCompliance
from app.models.policy_history import PolicyHistory
from app.models.agent import Agent
from app.services.policy_enforcement import PolicyEnforcementService
from backend.policy_enforcement_integration import PolicyEnforcementIntegration

class PolicySystemTester:
    """Comprehensive tester for the policy management system"""
    
    def __init__(self):
        self.db = SessionLocal()
        self.test_results = []
    
    def __del__(self):
        if hasattr(self, 'db'):
            self.db.close()
    
    def log_test(self, test_name: str, success: bool, message: str = ""):
        """Log test result"""
        status = "PASS" if success else "FAIL"
        self.test_results.append({
            "test": test_name,
            "status": status,
            "message": message,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        print(f"[{status}] {test_name}: {message}")
    
    def test_database_schema(self):
        """Test database schema creation"""
        try:
            # Create all tables
            Base.metadata.create_all(bind=engine)
            
            # Test if tables exist
            inspector = engine.inspect()
            tables = inspector.get_table_names()
            
            required_tables = [
                'policies', 'policy_templates', 'policy_violations',
                'policy_compliance', 'policy_history', 'agents'
            ]
            
            for table in required_tables:
                if table in tables:
                    self.log_test(f"Database Schema - {table}", True, "Table exists")
                else:
                    self.log_test(f"Database Schema - {table}", False, "Table missing")
            
        except Exception as e:
            self.log_test("Database Schema", False, str(e))
    
    def test_policy_crud(self):
        """Test policy CRUD operations"""
        try:
            # Create policy
            policy_data = {
                "name": "Test Policy",
                "description": "Test policy for testing",
                "monitoring_level": "standard",
                "screenshot_interval": 300,
                "data_retention_days": 30,
                "track_applications": True,
                "track_websites": True,
                "track_keystrokes": False,
                "track_screenshots": False,
                "track_file_access": False,
                "allowed_applications": [],
                "blocked_applications": ["games", "social media"],
                "allowed_websites": [],
                "blocked_websites": ["facebook.com", "twitter.com"],
                "work_hours_start": "09:00",
                "work_hours_end": "17:00",
                "work_days": [1, 2, 3, 4, 5]
            }
            
            policy = Policy(**policy_data)
            self.db.add(policy)
            self.db.commit()
            self.db.refresh(policy)
            
            self.log_test("Policy CRUD - Create", True, f"Policy created with ID {policy.id}")
            
            # Read policy
            retrieved_policy = self.db.query(Policy).filter(Policy.id == policy.id).first()
            if retrieved_policy and retrieved_policy.name == "Test Policy":
                self.log_test("Policy CRUD - Read", True, "Policy retrieved successfully")
            else:
                self.log_test("Policy CRUD - Read", False, "Policy not found or incorrect")
            
            # Update policy
            retrieved_policy.description = "Updated test policy"
            self.db.commit()
            
            updated_policy = self.db.query(Policy).filter(Policy.id == policy.id).first()
            if updated_policy.description == "Updated test policy":
                self.log_test("Policy CRUD - Update", True, "Policy updated successfully")
            else:
                self.log_test("Policy CRUD - Update", False, "Policy update failed")
            
            # Delete policy
            self.db.delete(retrieved_policy)
            self.db.commit()
            
            deleted_policy = self.db.query(Policy).filter(Policy.id == policy.id).first()
            if not deleted_policy:
                self.log_test("Policy CRUD - Delete", True, "Policy deleted successfully")
            else:
                self.log_test("Policy CRUD - Delete", False, "Policy still exists")
            
        except Exception as e:
            self.log_test("Policy CRUD", False, str(e))
    
    def test_policy_templates(self):
        """Test policy template functionality"""
        try:
            # Create template
            template_data = {
                "name": "Test Template",
                "description": "Test template for testing",
                "template_type": "custom",
                "settings": json.dumps({
                    "monitoring_level": "standard",
                    "track_applications": True,
                    "track_websites": True
                }),
                "is_system_template": False
            }
            
            template = PolicyTemplate(**template_data)
            self.db.add(template)
            self.db.commit()
            self.db.refresh(template)
            
            self.log_test("Policy Templates - Create", True, f"Template created with ID {template.id}")
            
            # Test template settings parsing
            settings = json.loads(template.settings)
            if settings.get("monitoring_level") == "standard":
                self.log_test("Policy Templates - Settings", True, "Template settings parsed correctly")
            else:
                self.log_test("Policy Templates - Settings", False, "Template settings parsing failed")
            
            # Clean up
            self.db.delete(template)
            self.db.commit()
            
        except Exception as e:
            self.log_test("Policy Templates", False, str(e))
    
    def test_policy_violations(self):
        """Test policy violation tracking"""
        try:
            # Create test policy and agent
            policy = Policy(
                name="Test Policy for Violations",
                monitoring_level="standard",
                track_applications=True,
                blocked_applications=["games"]
            )
            self.db.add(policy)
            self.db.commit()
            self.db.refresh(policy)
            
            agent = Agent(
                agent_id="test-agent-001",
                name="Test Agent",
                computer_name="TEST-PC",
                policy_id=policy.id
            )
            self.db.add(agent)
            self.db.commit()
            self.db.refresh(agent)
            
            # Create violation
            violation = PolicyViolation(
                agent_id=agent.id,
                policy_id=policy.id,
                violation_type="application",
                violation_data=json.dumps({"app_name": "games", "action": "blocked_application_used"}),
                severity="high"
            )
            self.db.add(violation)
            self.db.commit()
            self.db.refresh(violation)
            
            self.log_test("Policy Violations - Create", True, f"Violation created with ID {violation.id}")
            
            # Test violation retrieval
            retrieved_violation = self.db.query(PolicyViolation).filter(
                PolicyViolation.id == violation.id
            ).first()
            
            if retrieved_violation and retrieved_violation.violation_type == "application":
                self.log_test("Policy Violations - Read", True, "Violation retrieved successfully")
            else:
                self.log_test("Policy Violations - Read", False, "Violation not found or incorrect")
            
            # Clean up
            self.db.delete(violation)
            self.db.delete(agent)
            self.db.delete(policy)
            self.db.commit()
            
        except Exception as e:
            self.log_test("Policy Violations", False, str(e))
    
    def test_policy_compliance(self):
        """Test policy compliance tracking"""
        try:
            # Create test policy and agent
            policy = Policy(
                name="Test Policy for Compliance",
                monitoring_level="standard"
            )
            self.db.add(policy)
            self.db.commit()
            self.db.refresh(policy)
            
            agent = Agent(
                agent_id="test-agent-compliance",
                name="Test Agent Compliance",
                computer_name="TEST-PC-COMPLIANCE",
                policy_id=policy.id
            )
            self.db.add(agent)
            self.db.commit()
            self.db.refresh(agent)
            
            # Create compliance record
            compliance = PolicyCompliance(
                agent_id=agent.id,
                policy_id=policy.id,
                compliance_score=85.0,
                violations_count=2,
                status="warning"
            )
            self.db.add(compliance)
            self.db.commit()
            self.db.refresh(compliance)
            
            self.log_test("Policy Compliance - Create", True, f"Compliance record created with ID {compliance.id}")
            
            # Test compliance retrieval
            retrieved_compliance = self.db.query(PolicyCompliance).filter(
                PolicyCompliance.agent_id == agent.id,
                PolicyCompliance.policy_id == policy.id
            ).first()
            
            if retrieved_compliance and retrieved_compliance.compliance_score == 85.0:
                self.log_test("Policy Compliance - Read", True, "Compliance record retrieved successfully")
            else:
                self.log_test("Policy Compliance - Read", False, "Compliance record not found or incorrect")
            
            # Clean up
            self.db.delete(compliance)
            self.db.delete(agent)
            self.db.delete(policy)
            self.db.commit()
            
        except Exception as e:
            self.log_test("Policy Compliance", False, str(e))
    
    async def test_policy_enforcement(self):
        """Test policy enforcement service"""
        try:
            # Create test policy and agent
            policy = Policy(
                name="Test Policy for Enforcement",
                monitoring_level="strict",
                track_applications=True,
                track_websites=True,
                track_keystrokes=True,
                blocked_applications=["games"],
                blocked_websites=["facebook.com"],
                work_hours_start="09:00",
                work_hours_end="17:00",
                work_days=[1, 2, 3, 4, 5]
            )
            self.db.add(policy)
            self.db.commit()
            self.db.refresh(policy)
            
            agent = Agent(
                agent_id="test-agent-enforcement",
                name="Test Agent Enforcement",
                computer_name="TEST-PC-ENFORCEMENT",
                policy_id=policy.id
            )
            self.db.add(agent)
            self.db.commit()
            self.db.refresh(agent)
            
            # Test enforcement service
            enforcement_service = PolicyEnforcementService()
            
            # Test application compliance
            result = enforcement_service.check_application_compliance(agent.id, "games")
            if not result["compliant"]:
                self.log_test("Policy Enforcement - Application", True, "Application violation detected correctly")
            else:
                self.log_test("Policy Enforcement - Application", False, "Application violation not detected")
            
            # Test website compliance
            result = enforcement_service.check_website_compliance(agent.id, "facebook.com")
            if not result["compliant"]:
                self.log_test("Policy Enforcement - Website", True, "Website violation detected correctly")
            else:
                self.log_test("Policy Enforcement - Website", False, "Website violation not detected")
            
            # Test time compliance
            result = enforcement_service.check_time_compliance(agent.id)
            if result["compliant"]:
                self.log_test("Policy Enforcement - Time", True, "Time compliance checked correctly")
            else:
                self.log_test("Policy Enforcement - Time", False, "Time compliance check failed")
            
            # Clean up
            self.db.delete(agent)
            self.db.delete(policy)
            self.db.commit()
            
        except Exception as e:
            self.log_test("Policy Enforcement", False, str(e))
    
    async def test_policy_integration(self):
        """Test policy enforcement integration"""
        try:
            # Create test policy and agent
            policy = Policy(
                name="Test Policy for Integration",
                monitoring_level="standard",
                track_applications=True,
                blocked_applications=["games"]
            )
            self.db.add(policy)
            self.db.commit()
            self.db.refresh(policy)
            
            agent = Agent(
                agent_id="test-agent-integration",
                name="Test Agent Integration",
                computer_name="TEST-PC-INTEGRATION",
                policy_id=policy.id
            )
            self.db.add(agent)
            self.db.commit()
            self.db.refresh(agent)
            
            # Test integration service
            integration = PolicyEnforcementIntegration()
            
            # Test monitoring data processing
            monitoring_data = {
                "data_type": "application",
                "data": {"app_name": "games"},
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            result = await integration.process_monitoring_data(agent.id, monitoring_data)
            if result["status"] == "processed":
                self.log_test("Policy Integration - Processing", True, "Monitoring data processed successfully")
            else:
                self.log_test("Policy Integration - Processing", False, f"Processing failed: {result.get('message', 'Unknown error')}")
            
            # Test compliance report generation
            report = await integration.generate_compliance_report(agent.id)
            if "compliance_summary" in report:
                self.log_test("Policy Integration - Report", True, "Compliance report generated successfully")
            else:
                self.log_test("Policy Integration - Report", False, "Report generation failed")
            
            # Clean up
            self.db.delete(agent)
            self.db.delete(policy)
            self.db.commit()
            
        except Exception as e:
            self.log_test("Policy Integration", False, str(e))
    
    def test_policy_validation(self):
        """Test policy validation"""
        try:
            # Test valid policy
            valid_policy = Policy(
                name="Valid Policy",
                monitoring_level="standard",
                work_hours_start="09:00",
                work_hours_end="17:00",
                work_days=[1, 2, 3, 4, 5]
            )
            
            # Test invalid work hours
            try:
                invalid_policy = Policy(
                    name="Invalid Policy",
                    monitoring_level="standard",
                    work_hours_start="17:00",
                    work_hours_end="09:00",  # End before start
                    work_days=[1, 2, 3, 4, 5]
                )
                self.log_test("Policy Validation - Work Hours", False, "Invalid work hours not caught")
            except Exception:
                self.log_test("Policy Validation - Work Hours", True, "Invalid work hours caught correctly")
            
            # Test invalid work days
            try:
                invalid_policy = Policy(
                    name="Invalid Policy",
                    monitoring_level="standard",
                    work_hours_start="09:00",
                    work_hours_end="17:00",
                    work_days=[8, 9, 10]  # Invalid day numbers
                )
                self.log_test("Policy Validation - Work Days", False, "Invalid work days not caught")
            except Exception:
                self.log_test("Policy Validation - Work Days", True, "Invalid work days caught correctly")
            
        except Exception as e:
            self.log_test("Policy Validation", False, str(e))
    
    def generate_test_report(self):
        """Generate comprehensive test report"""
        total_tests = len(self.test_results)
        passed_tests = len([r for r in self.test_results if r["status"] == "PASS"])
        failed_tests = total_tests - passed_tests
        
        report = {
            "summary": {
                "total_tests": total_tests,
                "passed": passed_tests,
                "failed": failed_tests,
                "success_rate": f"{(passed_tests / total_tests * 100):.1f}%" if total_tests > 0 else "0%"
            },
            "test_results": self.test_results,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        return report
    
    async def run_all_tests(self):
        """Run all policy system tests"""
        print("=" * 60)
        print("POLICY MANAGEMENT SYSTEM - COMPREHENSIVE TEST")
        print("=" * 60)
        
        # Database tests
        print("\n1. Testing Database Schema...")
        self.test_database_schema()
        
        # CRUD tests
        print("\n2. Testing Policy CRUD Operations...")
        self.test_policy_crud()
        
        # Template tests
        print("\n3. Testing Policy Templates...")
        self.test_policy_templates()
        
        # Violation tests
        print("\n4. Testing Policy Violations...")
        self.test_policy_violations()
        
        # Compliance tests
        print("\n5. Testing Policy Compliance...")
        self.test_policy_compliance()
        
        # Enforcement tests
        print("\n6. Testing Policy Enforcement...")
        await self.test_policy_enforcement()
        
        # Integration tests
        print("\n7. Testing Policy Integration...")
        await self.test_policy_integration()
        
        # Validation tests
        print("\n8. Testing Policy Validation...")
        self.test_policy_validation()
        
        # Generate report
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        report = self.generate_test_report()
        
        print(f"Total Tests: {report['summary']['total_tests']}")
        print(f"Passed: {report['summary']['passed']}")
        print(f"Failed: {report['summary']['failed']}")
        print(f"Success Rate: {report['summary']['success_rate']}")
        
        # Save report
        with open("policy_test_report.json", "w") as f:
            json.dump(report, f, indent=2)
        
        print(f"\nDetailed report saved to: policy_test_report.json")
        
        return report

async def main():
    """Main test function"""
    tester = PolicySystemTester()
    report = await tester.run_all_tests()
    
    # Return exit code based on test results
    if report["summary"]["failed"] == 0:
        print("\n🎉 All tests passed! Policy management system is working correctly.")
        return 0
    else:
        print(f"\n❌ {report['summary']['failed']} tests failed. Please check the report for details.")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
