"""
Policy Enforcement Service
Handles policy enforcement rules and compliance monitoring
"""

import json
from datetime import datetime, timezone, time
from typing import Dict, List, Optional, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.core.database import SessionLocal
from app.models.agent import Agent
from app.models.policy import Policy
from app.models.policy_violation import PolicyViolation
from app.models.policy_compliance import PolicyCompliance
from app.models.monitoring_data import MonitoringData

class PolicyEnforcementService:
    """Service for enforcing policies and monitoring compliance"""
    
    def __init__(self):
        self.db = SessionLocal()
    
    def __del__(self):
        if hasattr(self, 'db'):
            self.db.close()
    
    def check_application_compliance(self, agent_id: int, app_name: str, timestamp: datetime = None) -> Dict[str, Any]:
        """Check if an application usage complies with the agent's policy"""
        if timestamp is None:
            timestamp = datetime.now(timezone.utc)
        
        agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
        if not agent or not agent.policy:
            return {"compliant": True, "reason": "No policy assigned"}
        
        policy = agent.policy
        
        # Check if application tracking is enabled
        if not policy.track_applications:
            return {"compliant": True, "reason": "Application tracking disabled"}
        
        # Check blocked applications
        if app_name.lower() in [app.lower() for app in policy.blocked_applications]:
            violation_data = {
                "app_name": app_name,
                "timestamp": timestamp.isoformat(),
                "action": "blocked_application_used"
            }
            
            self._create_violation(
                agent_id=agent_id,
                policy_id=policy.id,
                violation_type="application",
                violation_data=violation_data,
                severity="high"
            )
            
            return {
                "compliant": False,
                "reason": f"Application '{app_name}' is blocked by policy",
                "action": "block"
            }
        
        # Check allowed applications (if list is not empty)
        if policy.allowed_applications and app_name.lower() not in [app.lower() for app in policy.allowed_applications]:
            violation_data = {
                "app_name": app_name,
                "timestamp": timestamp.isoformat(),
                "action": "unauthorized_application_used"
            }
            
            self._create_violation(
                agent_id=agent_id,
                policy_id=policy.id,
                violation_type="application",
                violation_data=violation_data,
                severity="medium"
            )
            
            return {
                "compliant": False,
                "reason": f"Application '{app_name}' is not in allowed list",
                "action": "warn"
            }
        
        return {"compliant": True, "reason": "Application usage allowed"}
    
    def check_website_compliance(self, agent_id: int, website: str, timestamp: datetime = None) -> Dict[str, Any]:
        """Check if website access complies with the agent's policy"""
        if timestamp is None:
            timestamp = datetime.now(timezone.utc)
        
        agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
        if not agent or not agent.policy:
            return {"compliant": True, "reason": "No policy assigned"}
        
        policy = agent.policy
        
        # Check if website tracking is enabled
        if not policy.track_websites:
            return {"compliant": True, "reason": "Website tracking disabled"}
        
        # Check blocked websites
        for blocked_site in policy.blocked_websites:
            if blocked_site.lower() in website.lower():
                violation_data = {
                    "website": website,
                    "timestamp": timestamp.isoformat(),
                    "action": "blocked_website_accessed"
                }
                
                self._create_violation(
                    agent_id=agent_id,
                    policy_id=policy.id,
                    violation_type="website",
                    violation_data=violation_data,
                    severity="high"
                )
                
                return {
                    "compliant": False,
                    "reason": f"Website '{website}' is blocked by policy",
                    "action": "block"
                }
        
        # Check allowed websites (if list is not empty)
        if policy.allowed_websites:
            allowed = False
            for allowed_site in policy.allowed_websites:
                if allowed_site.lower() in website.lower():
                    allowed = True
                    break
            
            if not allowed:
                violation_data = {
                    "website": website,
                    "timestamp": timestamp.isoformat(),
                    "action": "unauthorized_website_accessed"
                }
                
                self._create_violation(
                    agent_id=agent_id,
                    policy_id=policy.id,
                    violation_type="website",
                    violation_data=violation_data,
                    severity="medium"
                )
                
                return {
                    "compliant": False,
                    "reason": f"Website '{website}' is not in allowed list",
                    "action": "warn"
                }
        
        return {"compliant": True, "reason": "Website access allowed"}
    
    def check_time_compliance(self, agent_id: int, timestamp: datetime = None) -> Dict[str, Any]:
        """Check if activity is within allowed work hours"""
        if timestamp is None:
            timestamp = datetime.now(timezone.utc)
        
        agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
        if not agent or not agent.policy:
            return {"compliant": True, "reason": "No policy assigned"}
        
        policy = agent.policy
        
        # Check if it's a work day
        current_weekday = timestamp.weekday() + 1  # Monday = 1, Sunday = 7
        if current_weekday not in policy.work_days:
            violation_data = {
                "timestamp": timestamp.isoformat(),
                "day_of_week": current_weekday,
                "action": "activity_outside_work_days"
            }
            
            self._create_violation(
                agent_id=agent_id,
                policy_id=policy.id,
                violation_type="time",
                violation_data=violation_data,
                severity="low"
            )
            
            return {
                "compliant": False,
                "reason": f"Activity on non-work day (day {current_weekday})",
                "action": "log"
            }
        
        # Check work hours
        current_time = timestamp.time()
        work_start = datetime.strptime(policy.work_hours_start, '%H:%M').time()
        work_end = datetime.strptime(policy.work_hours_end, '%H:%M').time()
        
        if not (work_start <= current_time <= work_end):
            violation_data = {
                "timestamp": timestamp.isoformat(),
                "current_time": current_time.isoformat(),
                "work_start": work_start.isoformat(),
                "work_end": work_end.isoformat(),
                "action": "activity_outside_work_hours"
            }
            
            self._create_violation(
                agent_id=agent_id,
                policy_id=policy.id,
                violation_type="time",
                violation_data=violation_data,
                severity="low"
            )
            
            return {
                "compliant": False,
                "reason": f"Activity outside work hours ({policy.work_hours_start}-{policy.work_hours_end})",
                "action": "log"
            }
        
        return {"compliant": True, "reason": "Activity within work hours"}
    
    def check_keystroke_compliance(self, agent_id: int, keystroke_data: Dict[str, Any], timestamp: datetime = None) -> Dict[str, Any]:
        """Check keystroke monitoring compliance"""
        if timestamp is None:
            timestamp = datetime.now(timezone.utc)
        
        agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
        if not agent or not agent.policy:
            return {"compliant": True, "reason": "No policy assigned"}
        
        policy = agent.policy
        
        # Check if keystroke tracking is enabled
        if not policy.track_keystrokes:
            return {"compliant": True, "reason": "Keystroke tracking disabled"}
        
        # Check for sensitive data patterns (basic example)
        sensitive_patterns = [
            "password", "passwd", "secret", "key", "token", "api_key",
            "credit_card", "ssn", "social_security"
        ]
        
        keystroke_text = keystroke_data.get("text", "").lower()
        for pattern in sensitive_patterns:
            if pattern in keystroke_text:
                violation_data = {
                    "timestamp": timestamp.isoformat(),
                    "pattern": pattern,
                    "context": keystroke_data.get("context", ""),
                    "action": "sensitive_data_detected"
                }
                
                self._create_violation(
                    agent_id=agent_id,
                    policy_id=policy.id,
                    violation_type="keystroke",
                    violation_data=violation_data,
                    severity="critical"
                )
                
                return {
                    "compliant": False,
                    "reason": f"Sensitive data pattern '{pattern}' detected",
                    "action": "alert"
                }
        
        return {"compliant": True, "reason": "Keystroke data acceptable"}
    
    def check_screenshot_compliance(self, agent_id: int, screenshot_data: Dict[str, Any], timestamp: datetime = None) -> Dict[str, Any]:
        """Check screenshot monitoring compliance"""
        if timestamp is None:
            timestamp = datetime.now(timezone.utc)
        
        agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
        if not agent or not agent.policy:
            return {"compliant": True, "reason": "No policy assigned"}
        
        policy = agent.policy
        
        # Check if screenshot tracking is enabled
        if not policy.track_screenshots:
            return {"compliant": True, "reason": "Screenshot tracking disabled"}
        
        # Check screenshot frequency compliance
        if policy.screenshot_interval > 0:
            # Get last screenshot time
            last_screenshot = self.db.query(MonitoringData).filter(
                and_(
                    MonitoringData.agent_id == agent_id,
                    MonitoringData.data_type == "screenshot"
                )
            ).order_by(MonitoringData.timestamp.desc()).first()
            
            if last_screenshot:
                time_diff = (timestamp - last_screenshot.timestamp).total_seconds()
                if time_diff < policy.screenshot_interval:
                    violation_data = {
                        "timestamp": timestamp.isoformat(),
                        "interval": policy.screenshot_interval,
                        "actual_interval": time_diff,
                        "action": "screenshot_frequency_violation"
                    }
                    
                    self._create_violation(
                        agent_id=agent_id,
                        policy_id=policy.id,
                        violation_type="screenshot",
                        violation_data=violation_data,
                        severity="low"
                    )
                    
                    return {
                        "compliant": False,
                        "reason": f"Screenshot taken too frequently (interval: {policy.screenshot_interval}s)",
                        "action": "log"
                    }
        
        return {"compliant": True, "reason": "Screenshot compliance OK"}
    
    def check_file_access_compliance(self, agent_id: int, file_path: str, access_type: str, timestamp: datetime = None) -> Dict[str, Any]:
        """Check file access compliance"""
        if timestamp is None:
            timestamp = datetime.now(timezone.utc)
        
        agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
        if not agent or not agent.policy:
            return {"compliant": True, "reason": "No policy assigned"}
        
        policy = agent.policy
        
        # Check if file access tracking is enabled
        if not policy.track_file_access:
            return {"compliant": True, "reason": "File access tracking disabled"}
        
        # Check for sensitive file patterns
        sensitive_patterns = [
            "password", "secret", "key", "config", "database", "backup",
            "personal", "private", "confidential"
        ]
        
        file_path_lower = file_path.lower()
        for pattern in sensitive_patterns:
            if pattern in file_path_lower:
                violation_data = {
                    "file_path": file_path,
                    "access_type": access_type,
                    "timestamp": timestamp.isoformat(),
                    "pattern": pattern,
                    "action": "sensitive_file_accessed"
                }
                
                self._create_violation(
                    agent_id=agent_id,
                    policy_id=policy.id,
                    violation_type="file_access",
                    violation_data=violation_data,
                    severity="high"
                )
                
                return {
                    "compliant": False,
                    "reason": f"Sensitive file pattern '{pattern}' detected in path",
                    "action": "alert"
                }
        
        return {"compliant": True, "reason": "File access allowed"}
    
    def _create_violation(self, agent_id: int, policy_id: int, violation_type: str, violation_data: Dict[str, Any], severity: str = "medium"):
        """Create a policy violation record"""
        violation = PolicyViolation(
            agent_id=agent_id,
            policy_id=policy_id,
            violation_type=violation_type,
            violation_data=json.dumps(violation_data),
            severity=severity
        )
        
        self.db.add(violation)
        self.db.commit()
        
        # Update compliance status
        self._update_compliance_status(agent_id, policy_id)
    
    def _update_compliance_status(self, agent_id: int, policy_id: int):
        """Update compliance status for an agent-policy combination"""
        # Count unresolved violations
        violations_count = self.db.query(PolicyViolation).filter(
            and_(
                PolicyViolation.agent_id == agent_id,
                PolicyViolation.policy_id == policy_id,
                PolicyViolation.is_resolved == False
            )
        ).count()
        
        # Calculate compliance score
        compliance_score = max(0, 100 - (violations_count * 10))
        
        # Determine status
        if violations_count == 0:
            status = "compliant"
        elif violations_count <= 2:
            status = "warning"
        elif violations_count <= 5:
            status = "violation"
        else:
            status = "critical"
        
        # Update or create compliance record
        compliance = self.db.query(PolicyCompliance).filter(
            and_(
                PolicyCompliance.agent_id == agent_id,
                PolicyCompliance.policy_id == policy_id
            )
        ).first()
        
        if compliance:
            compliance.compliance_score = compliance_score
            compliance.violations_count = violations_count
            compliance.status = status
            compliance.last_check = datetime.now(timezone.utc)
        else:
            compliance = PolicyCompliance(
                agent_id=agent_id,
                policy_id=policy_id,
                compliance_score=compliance_score,
                violations_count=violations_count,
                status=status,
                last_check=datetime.now(timezone.utc)
            )
            self.db.add(compliance)
        
        self.db.commit()
    
    def get_agent_compliance_summary(self, agent_id: int) -> Dict[str, Any]:
        """Get comprehensive compliance summary for an agent"""
        agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
        if not agent or not agent.policy:
            return {"error": "Agent not found or no policy assigned"}
        
        policy = agent.policy
        
        # Get compliance record
        compliance = self.db.query(PolicyCompliance).filter(
            and_(
                PolicyCompliance.agent_id == agent_id,
                PolicyCompliance.policy_id == policy.id
            )
        ).first()
        
        # Get recent violations
        recent_violations = self.db.query(PolicyViolation).filter(
            PolicyViolation.agent_id == agent_id
        ).order_by(PolicyViolation.created_at.desc()).limit(10).all()
        
        return {
            "agent_id": agent_id,
            "agent_name": agent.name,
            "policy_id": policy.id,
            "policy_name": policy.name,
            "compliance_score": compliance.compliance_score if compliance else 100.0,
            "compliance_status": compliance.status if compliance else "compliant",
            "violations_count": compliance.violations_count if compliance else 0,
            "last_check": compliance.last_check if compliance else None,
            "recent_violations": [
                {
                    "id": v.id,
                    "type": v.violation_type,
                    "severity": v.severity,
                    "created_at": v.created_at,
                    "is_resolved": v.is_resolved
                }
                for v in recent_violations
            ],
            "policy_settings": {
                "monitoring_level": policy.monitoring_level,
                "track_applications": policy.track_applications,
                "track_websites": policy.track_websites,
                "track_keystrokes": policy.track_keystrokes,
                "track_screenshots": policy.track_screenshots,
                "track_file_access": policy.track_file_access,
                "work_hours": f"{policy.work_hours_start}-{policy.work_hours_end}",
                "work_days": policy.work_days
            }
        }
