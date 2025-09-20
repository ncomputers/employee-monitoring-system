#!/usr/bin/env python3
"""
Policy Enforcement Integration
Integrates policy enforcement with the monitoring system
"""

import asyncio
import json
import sys
import os
from datetime import datetime, timezone
from typing import Dict, Any

# Add the backend directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.services.policy_enforcement import PolicyEnforcementService
from app.models.agent import Agent
from app.models.policy import Policy
from app.models.monitoring_data import MonitoringData

class PolicyEnforcementIntegration:
    """Integration service for policy enforcement with monitoring data"""
    
    def __init__(self):
        self.enforcement_service = PolicyEnforcementService()
        self.db = SessionLocal()
    
    def __del__(self):
        if hasattr(self, 'db'):
            self.db.close()
    
    async def process_monitoring_data(self, agent_id: int, monitoring_data: Dict[str, Any]):
        """Process incoming monitoring data and enforce policies"""
        try:
            agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
            if not agent or not agent.policy:
                return {"status": "no_policy", "message": "No policy assigned to agent"}
            
            policy = agent.policy
            timestamp = datetime.now(timezone.utc)
            violations = []
            
            # Check application compliance
            if monitoring_data.get("data_type") == "application" and policy.track_applications:
                app_name = monitoring_data.get("data", {}).get("app_name", "")
                if app_name:
                    result = self.enforcement_service.check_application_compliance(
                        agent_id, app_name, timestamp
                    )
                    if not result["compliant"]:
                        violations.append({
                            "type": "application",
                            "severity": "high" if result["action"] == "block" else "medium",
                            "message": result["reason"],
                            "data": {"app_name": app_name}
                        })
            
            # Check website compliance
            elif monitoring_data.get("data_type") == "website" and policy.track_websites:
                website = monitoring_data.get("data", {}).get("website", "")
                if website:
                    result = self.enforcement_service.check_website_compliance(
                        agent_id, website, timestamp
                    )
                    if not result["compliant"]:
                        violations.append({
                            "type": "website",
                            "severity": "high" if result["action"] == "block" else "medium",
                            "message": result["reason"],
                            "data": {"website": website}
                        })
            
            # Check keystroke compliance
            elif monitoring_data.get("data_type") == "keystroke" and policy.track_keystrokes:
                keystroke_data = monitoring_data.get("data", {})
                result = self.enforcement_service.check_keystroke_compliance(
                    agent_id, keystroke_data, timestamp
                )
                if not result["compliant"]:
                    violations.append({
                        "type": "keystroke",
                        "severity": "critical",
                        "message": result["reason"],
                        "data": keystroke_data
                    })
            
            # Check screenshot compliance
            elif monitoring_data.get("data_type") == "screenshot" and policy.track_screenshots:
                screenshot_data = monitoring_data.get("data", {})
                result = self.enforcement_service.check_screenshot_compliance(
                    agent_id, screenshot_data, timestamp
                )
                if not result["compliant"]:
                    violations.append({
                        "type": "screenshot",
                        "severity": "low",
                        "message": result["reason"],
                        "data": screenshot_data
                    })
            
            # Check file access compliance
            elif monitoring_data.get("data_type") == "file_access" and policy.track_file_access:
                file_data = monitoring_data.get("data", {})
                file_path = file_data.get("file_path", "")
                access_type = file_data.get("access_type", "read")
                if file_path:
                    result = self.enforcement_service.check_file_access_compliance(
                        agent_id, file_path, access_type, timestamp
                    )
                    if not result["compliant"]:
                        violations.append({
                            "type": "file_access",
                            "severity": "high",
                            "message": result["reason"],
                            "data": file_data
                        })
            
            # Check time compliance for all activities
            result = self.enforcement_service.check_time_compliance(agent_id, timestamp)
            if not result["compliant"]:
                violations.append({
                    "type": "time",
                    "severity": "low",
                    "message": result["reason"],
                    "data": {"timestamp": timestamp.isoformat()}
                })
            
            return {
                "status": "processed",
                "violations": violations,
                "policy_id": policy.id,
                "policy_name": policy.name
            }
            
        except Exception as e:
            print(f"Error processing monitoring data: {e}")
            return {"status": "error", "message": str(e)}
    
    async def enforce_policy_rules(self, agent_id: int) -> Dict[str, Any]:
        """Enforce all policy rules for an agent"""
        try:
            agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
            if not agent or not agent.policy:
                return {"status": "no_policy", "message": "No policy assigned to agent"}
            
            policy = agent.policy
            timestamp = datetime.now(timezone.utc)
            
            # Get recent monitoring data
            recent_data = self.db.query(MonitoringData).filter(
                MonitoringData.agent_id == agent_id
            ).order_by(MonitoringData.timestamp.desc()).limit(100).all()
            
            violations = []
            
            for data in recent_data:
                # Check each piece of monitoring data against policy
                if data.data_type == "application" and policy.track_applications:
                    app_name = json.loads(data.data).get("app_name", "") if isinstance(data.data, str) else data.data.get("app_name", "")
                    if app_name:
                        result = self.enforcement_service.check_application_compliance(
                            agent_id, app_name, data.timestamp
                        )
                        if not result["compliant"]:
                            violations.append({
                                "type": "application",
                                "severity": "high" if result["action"] == "block" else "medium",
                                "message": result["reason"],
                                "timestamp": data.timestamp.isoformat(),
                                "data": {"app_name": app_name}
                            })
                
                elif data.data_type == "website" and policy.track_websites:
                    website = json.loads(data.data).get("website", "") if isinstance(data.data, str) else data.data.get("website", "")
                    if website:
                        result = self.enforcement_service.check_website_compliance(
                            agent_id, website, data.timestamp
                        )
                        if not result["compliant"]:
                            violations.append({
                                "type": "website",
                                "severity": "high" if result["action"] == "block" else "medium",
                                "message": result["reason"],
                                "timestamp": data.timestamp.isoformat(),
                                "data": {"website": website}
                            })
            
            return {
                "status": "enforced",
                "violations": violations,
                "policy_id": policy.id,
                "policy_name": policy.name,
                "total_checked": len(recent_data)
            }
            
        except Exception as e:
            print(f"Error enforcing policy rules: {e}")
            return {"status": "error", "message": str(e)}
    
    async def generate_compliance_report(self, agent_id: int) -> Dict[str, Any]:
        """Generate a comprehensive compliance report for an agent"""
        try:
            compliance_summary = self.enforcement_service.get_agent_compliance_summary(agent_id)
            
            # Get policy violations
            violations = self.db.query(PolicyViolation).filter(
                PolicyViolation.agent_id == agent_id
            ).order_by(PolicyViolation.created_at.desc()).limit(50).all()
            
            # Get recent monitoring data
            recent_data = self.db.query(MonitoringData).filter(
                MonitoringData.agent_id == agent_id
            ).order_by(MonitoringData.timestamp.desc()).limit(100).all()
            
            # Calculate statistics
            total_activities = len(recent_data)
            violation_count = len(violations)
            compliance_score = compliance_summary.get("compliance_score", 100.0)
            
            # Group violations by type
            violations_by_type = {}
            for violation in violations:
                vtype = violation.violation_type
                if vtype not in violations_by_type:
                    violations_by_type[vtype] = 0
                violations_by_type[vtype] += 1
            
            return {
                "agent_id": agent_id,
                "compliance_summary": compliance_summary,
                "statistics": {
                    "total_activities": total_activities,
                    "violation_count": violation_count,
                    "compliance_score": compliance_score,
                    "violations_by_type": violations_by_type
                },
                "recent_violations": [
                    {
                        "id": v.id,
                        "type": v.violation_type,
                        "severity": v.severity,
                        "created_at": v.created_at.isoformat(),
                        "is_resolved": v.is_resolved,
                        "notes": v.notes
                    }
                    for v in violations[:10]
                ],
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            print(f"Error generating compliance report: {e}")
            return {"status": "error", "message": str(e)}
    
    async def run_compliance_check_all_agents(self):
        """Run compliance check for all active agents"""
        try:
            agents = self.db.query(Agent).filter(Agent.is_active == True).all()
            results = []
            
            for agent in agents:
                if agent.policy:
                    result = await self.enforce_policy_rules(agent.id)
                    results.append({
                        "agent_id": agent.id,
                        "agent_name": agent.name,
                        "result": result
                    })
            
            return {
                "status": "completed",
                "agents_checked": len(agents),
                "results": results,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            print(f"Error running compliance check: {e}")
            return {"status": "error", "message": str(e)}

# WebSocket message handler integration
async def handle_policy_enforcement_websocket(message: dict, websocket):
    """Handle policy enforcement via WebSocket"""
    try:
        message_type = message.get("type")
        
        if message_type == "monitoring_data":
            # Process monitoring data for policy enforcement
            agent_id = message.get("agent_id")
            data = message.get("data", [])
            
            if agent_id and data:
                integration = PolicyEnforcementIntegration()
                
                for item in data:
                    result = await integration.process_monitoring_data(agent_id, item)
                    
                    # Send policy enforcement result back to agent
                    response = {
                        "type": "policy_enforcement_result",
                        "agent_id": agent_id,
                        "result": result,
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    }
                    
                    await websocket.send_text(json.dumps(response))
        
        elif message_type == "compliance_check":
            # Manual compliance check request
            agent_id = message.get("agent_id")
            
            if agent_id:
                integration = PolicyEnforcementIntegration()
                result = await integration.enforce_policy_rules(agent_id)
                
                response = {
                    "type": "compliance_check_result",
                    "agent_id": agent_id,
                    "result": result,
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
                
                await websocket.send_text(json.dumps(response))
        
    except Exception as e:
        print(f"Error handling policy enforcement WebSocket message: {e}")
        error_response = {
            "type": "error",
            "message": str(e),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        await websocket.send_text(json.dumps(error_response))

# CLI interface for testing
async def main():
    """Main function for CLI testing"""
    if len(sys.argv) < 2:
        print("Usage: python policy_enforcement_integration.py <command> [args]")
        print("Commands:")
        print("  check-agent <agent_id> - Check compliance for specific agent")
        print("  check-all - Check compliance for all agents")
        print("  report <agent_id> - Generate compliance report for agent")
        return
    
    command = sys.argv[1]
    integration = PolicyEnforcementIntegration()
    
    if command == "check-agent" and len(sys.argv) > 2:
        agent_id = int(sys.argv[2])
        result = await integration.enforce_policy_rules(agent_id)
        print(json.dumps(result, indent=2))
    
    elif command == "check-all":
        result = await integration.run_compliance_check_all_agents()
        print(json.dumps(result, indent=2))
    
    elif command == "report" and len(sys.argv) > 2:
        agent_id = int(sys.argv[2])
        result = await integration.generate_compliance_report(agent_id)
        print(json.dumps(result, indent=2))
    
    else:
        print("Invalid command or missing arguments")

if __name__ == "__main__":
    asyncio.run(main())
