from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime, timezone
import json

from app.core.database import get_db
from app.models.policy import Policy
from app.models.policy_template import PolicyTemplate
from app.models.policy_violation import PolicyViolation
from app.models.policy_compliance import PolicyCompliance
from app.models.policy_history import PolicyHistory
from app.models.agent import Agent
from app.schemas.policy import (
    PolicyCreate, PolicyResponse, PolicyUpdate,
    PolicyTemplateCreate, PolicyTemplateResponse,
    PolicyViolationCreate, PolicyViolationUpdate, PolicyViolationResponse,
    PolicyComplianceUpdate, PolicyComplianceResponse,
    PolicyHistoryResponse, AgentPolicyAssignment, AgentPolicyResponse
)

router = APIRouter()

# Policy CRUD Operations
@router.get("/", response_model=List[PolicyResponse])
async def get_policies(
    skip: int = 0, 
    limit: int = 100, 
    monitoring_level: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Policy)
    
    if monitoring_level:
        query = query.filter(Policy.monitoring_level == monitoring_level)
    if is_active is not None:
        query = query.filter(Policy.is_active == is_active)
    
    policies = query.offset(skip).limit(limit).all()
    return policies

@router.get("/{policy_id}", response_model=PolicyResponse)
async def get_policy(policy_id: int, db: Session = Depends(get_db)):
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy

@router.post("/", response_model=PolicyResponse)
async def create_policy(policy: PolicyCreate, db: Session = Depends(get_db)):
    # Validate policy settings
    await validate_policy_settings(policy.model_dump())
    
    db_policy = Policy(**policy.model_dump())
    db.add(db_policy)
    db.commit()
    db.refresh(db_policy)
    
    # Log policy creation
    await log_policy_change(db, db_policy.id, 1, "created", None, policy.model_dump())
    
    return db_policy

@router.put("/{policy_id}", response_model=PolicyResponse)
async def update_policy(policy_id: int, policy: PolicyUpdate, db: Session = Depends(get_db)):
    db_policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not db_policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    # Store old values for history
    old_values = {key: getattr(db_policy, key) for key in policy.model_dump(exclude_unset=True).keys()}
    
    # Validate updated settings
    updated_data = policy.model_dump(exclude_unset=True)
    await validate_policy_settings(updated_data)
    
    for key, value in updated_data.items():
        setattr(db_policy, key, value)
    
    db.commit()
    db.refresh(db_policy)
    
    # Log policy update
    await log_policy_change(db, policy_id, 1, "updated", old_values, updated_data)
    
    return db_policy

@router.delete("/{policy_id}")
async def delete_policy(policy_id: int, db: Session = Depends(get_db)):
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    # Check if policy is assigned to any agents
    assigned_agents = db.query(Agent).filter(Agent.policy_id == policy_id).count()
    if assigned_agents > 0:
        raise HTTPException(
            status_code=400, 
            detail=f"Cannot delete policy. It is assigned to {assigned_agents} agent(s). Please reassign agents first."
        )
    
    # Log policy deletion
    await log_policy_change(db, policy_id, 1, "deleted", policy.__dict__, None)
    
    db.delete(policy)
    db.commit()
    return {"message": "Policy deleted successfully"}

# Policy Templates
@router.get("/templates/", response_model=List[PolicyTemplateResponse])
async def get_policy_templates(db: Session = Depends(get_db)):
    templates = db.query(PolicyTemplate).all()
    return templates

@router.post("/templates/", response_model=PolicyTemplateResponse)
async def create_policy_template(template: PolicyTemplateCreate, db: Session = Depends(get_db)):
    db_template = PolicyTemplate(**template.model_dump())
    db.add(db_template)
    db.commit()
    db.refresh(db_template)
    return db_template

@router.post("/from-template/{template_id}", response_model=PolicyResponse)
async def create_policy_from_template(template_id: int, policy_name: str, db: Session = Depends(get_db)):
    template = db.query(PolicyTemplate).filter(PolicyTemplate.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    # Parse template settings
    template_settings = json.loads(template.settings) if isinstance(template.settings, str) else template.settings
    
    # Create policy from template
    policy_data = {
        "name": policy_name,
        "description": f"Policy created from template: {template.name}",
        **template_settings
    }
    
    db_policy = Policy(**policy_data)
    db.add(db_policy)
    db.commit()
    db.refresh(db_policy)
    
    # Log policy creation
    await log_policy_change(db, db_policy.id, 1, "created", None, policy_data)
    
    return db_policy

# Policy Violations
@router.get("/{policy_id}/violations/", response_model=List[PolicyViolationResponse])
async def get_policy_violations(
    policy_id: int,
    skip: int = 0,
    limit: int = 100,
    severity: Optional[str] = None,
    is_resolved: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    query = db.query(PolicyViolation).filter(PolicyViolation.policy_id == policy_id)
    
    if severity:
        query = query.filter(PolicyViolation.severity == severity)
    if is_resolved is not None:
        query = query.filter(PolicyViolation.is_resolved == is_resolved)
    
    violations = query.offset(skip).limit(limit).all()
    return violations

@router.post("/violations/", response_model=PolicyViolationResponse)
async def create_policy_violation(violation: PolicyViolationCreate, db: Session = Depends(get_db)):
    db_violation = PolicyViolation(**violation.model_dump())
    db.add(db_violation)
    db.commit()
    db.refresh(db_violation)
    
    # Update compliance status
    await update_compliance_status(db, violation.agent_id, violation.policy_id)
    
    return db_violation

@router.put("/violations/{violation_id}", response_model=PolicyViolationResponse)
async def update_policy_violation(
    violation_id: int, 
    violation: PolicyViolationUpdate, 
    db: Session = Depends(get_db)
):
    db_violation = db.query(PolicyViolation).filter(PolicyViolation.id == violation_id).first()
    if not db_violation:
        raise HTTPException(status_code=404, detail="Violation not found")
    
    for key, value in violation.model_dump(exclude_unset=True).items():
        setattr(db_violation, key, value)
    
    if violation.is_resolved and not db_violation.resolved_at:
        db_violation.resolved_at = datetime.now(timezone.utc)
    
    db.commit()
    db.refresh(db_violation)
    
    # Update compliance status
    await update_compliance_status(db, db_violation.agent_id, db_violation.policy_id)
    
    return db_violation

# Policy Compliance
@router.get("/{policy_id}/compliance/", response_model=List[PolicyComplianceResponse])
async def get_policy_compliance(policy_id: int, db: Session = Depends(get_db)):
    compliance = db.query(PolicyCompliance).filter(PolicyCompliance.policy_id == policy_id).all()
    return compliance

@router.put("/compliance/{compliance_id}", response_model=PolicyComplianceResponse)
async def update_policy_compliance(
    compliance_id: int,
    compliance: PolicyComplianceUpdate,
    db: Session = Depends(get_db)
):
    db_compliance = db.query(PolicyCompliance).filter(PolicyCompliance.id == compliance_id).first()
    if not db_compliance:
        raise HTTPException(status_code=404, detail="Compliance record not found")
    
    for key, value in compliance.model_dump(exclude_unset=True).items():
        setattr(db_compliance, key, value)
    
    db_compliance.last_check = datetime.now(timezone.utc)
    db.commit()
    db.refresh(db_compliance)
    
    return db_compliance

# Policy History
@router.get("/{policy_id}/history/", response_model=List[PolicyHistoryResponse])
async def get_policy_history(policy_id: int, db: Session = Depends(get_db)):
    history = db.query(PolicyHistory).filter(PolicyHistory.policy_id == policy_id).order_by(PolicyHistory.created_at.desc()).all()
    return history

# Helper Functions
async def validate_policy_settings(settings: dict):
    """Validate policy settings for conflicts and consistency"""
    # Validate work hours
    if 'work_hours_start' in settings and 'work_hours_end' in settings:
        start_time = datetime.strptime(settings['work_hours_start'], '%H:%M').time()
        end_time = datetime.strptime(settings['work_hours_end'], '%H:%M').time()
        if start_time >= end_time:
            raise HTTPException(status_code=400, detail="Work hours start must be before work hours end")
    
    # Validate monitoring level consistency
    if 'monitoring_level' in settings:
        level = settings['monitoring_level']
        if level == 'strict':
            # Strict policies should have most monitoring enabled
            if not settings.get('track_keystrokes', False):
                raise HTTPException(status_code=400, detail="Strict policies should enable keystroke tracking")
            if not settings.get('track_screenshots', False):
                raise HTTPException(status_code=400, detail="Strict policies should enable screenshot tracking")
        elif level == 'basic':
            # Basic policies should have minimal monitoring
            if settings.get('track_keystrokes', False):
                raise HTTPException(status_code=400, detail="Basic policies should not enable keystroke tracking")
            if settings.get('track_screenshots', False):
                raise HTTPException(status_code=400, detail="Basic policies should not enable screenshot tracking")

async def log_policy_change(db: Session, policy_id: int, changed_by: int, change_type: str, old_values: dict, new_values: dict):
    """Log policy changes to history"""
    history = PolicyHistory(
        policy_id=policy_id,
        changed_by=changed_by,
        change_type=change_type,
        old_values=json.dumps(old_values) if old_values else None,
        new_values=json.dumps(new_values) if new_values else None
    )
    db.add(history)
    db.commit()

async def update_compliance_status(db: Session, agent_id: int, policy_id: int):
    """Update compliance status for an agent-policy combination"""
    # Count violations
    violations_count = db.query(PolicyViolation).filter(
        and_(
            PolicyViolation.agent_id == agent_id,
            PolicyViolation.policy_id == policy_id,
            PolicyViolation.is_resolved == False
        )
    ).count()
    
    # Calculate compliance score
    compliance_score = max(0, 100 - (violations_count * 10))  # -10 points per violation
    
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
    compliance = db.query(PolicyCompliance).filter(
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
        db.add(compliance)
    
    db.commit()
