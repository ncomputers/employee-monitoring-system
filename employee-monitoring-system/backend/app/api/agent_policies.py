from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime, timezone
import json

from app.core.database import get_db
from app.models.agent import Agent
from app.models.policy import Policy
from app.models.policy_compliance import PolicyCompliance
from app.models.policy_history import PolicyHistory
from app.schemas.policy import (
    AgentPolicyAssignment, AgentPolicyResponse,
    PolicyComplianceResponse
)

router = APIRouter()

# Agent Policy Assignment Endpoints
@router.post("/agents/{agent_id}/assign-policy", response_model=AgentPolicyResponse)
async def assign_policy_to_agent(
    agent_id: int, 
    assignment: AgentPolicyAssignment, 
    db: Session = Depends(get_db)
):
    """Assign a policy to an agent"""
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Verify policy exists
    policy = db.query(Policy).filter(Policy.id == assignment.policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    # Check if agent already has a policy assigned
    if agent.policy_id:
        # Log policy unassignment
        await log_policy_assignment(db, agent_id, agent.policy_id, 1, "unassigned")
    
    # Assign new policy
    agent.policy_id = assignment.policy_id
    db.commit()
    
    # Log policy assignment
    await log_policy_assignment(db, agent_id, assignment.policy_id, 1, "assigned")
    
    # Initialize compliance tracking
    await initialize_compliance_tracking(db, agent_id, assignment.policy_id)
    
    # Get compliance status
    compliance = db.query(PolicyCompliance).filter(
        and_(
            PolicyCompliance.agent_id == agent_id,
            PolicyCompliance.policy_id == assignment.policy_id
        )
    ).first()
    
    return AgentPolicyResponse(
        agent_id=agent.id,
        agent_name=agent.name,
        policy_id=policy.id,
        policy_name=policy.name,
        compliance_status=compliance.status if compliance else "compliant",
        compliance_score=compliance.compliance_score if compliance else 100.0,
        last_check=compliance.last_check if compliance else datetime.now(timezone.utc)
    )

@router.get("/agents/{agent_id}/policy", response_model=AgentPolicyResponse)
async def get_agent_policy(agent_id: int, db: Session = Depends(get_db)):
    """Get the current policy assigned to an agent"""
    agent = db.query(Agent).options(joinedload(Agent.policy)).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    if not agent.policy:
        raise HTTPException(status_code=404, detail="No policy assigned to this agent")
    
    # Get compliance status
    compliance = db.query(PolicyCompliance).filter(
        and_(
            PolicyCompliance.agent_id == agent_id,
            PolicyCompliance.policy_id == agent.policy_id
        )
    ).first()
    
    return AgentPolicyResponse(
        agent_id=agent.id,
        agent_name=agent.name,
        policy_id=agent.policy.id,
        policy_name=agent.policy.name,
        compliance_status=compliance.status if compliance else "compliant",
        compliance_score=compliance.compliance_score if compliance else 100.0,
        last_check=compliance.last_check if compliance else datetime.now(timezone.utc)
    )

@router.put("/agents/{agent_id}/policy", response_model=AgentPolicyResponse)
async def update_agent_policy(
    agent_id: int, 
    assignment: AgentPolicyAssignment, 
    db: Session = Depends(get_db)
):
    """Update the policy assigned to an agent"""
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Verify policy exists
    policy = db.query(Policy).filter(Policy.id == assignment.policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    # Log old policy unassignment if exists
    if agent.policy_id:
        await log_policy_assignment(db, agent_id, agent.policy_id, 1, "unassigned")
    
    # Assign new policy
    agent.policy_id = assignment.policy_id
    db.commit()
    
    # Log new policy assignment
    await log_policy_assignment(db, agent_id, assignment.policy_id, 1, "assigned")
    
    # Initialize compliance tracking for new policy
    await initialize_compliance_tracking(db, agent_id, assignment.policy_id)
    
    # Get compliance status
    compliance = db.query(PolicyCompliance).filter(
        and_(
            PolicyCompliance.agent_id == agent_id,
            PolicyCompliance.policy_id == assignment.policy_id
        )
    ).first()
    
    return AgentPolicyResponse(
        agent_id=agent.id,
        agent_name=agent.name,
        policy_id=policy.id,
        policy_name=policy.name,
        compliance_status=compliance.status if compliance else "compliant",
        compliance_score=compliance.compliance_score if compliance else 100.0,
        last_check=compliance.last_check if compliance else datetime.now(timezone.utc)
    )

@router.delete("/agents/{agent_id}/policy")
async def remove_agent_policy(agent_id: int, db: Session = Depends(get_db)):
    """Remove policy assignment from an agent"""
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    if not agent.policy_id:
        raise HTTPException(status_code=400, detail="Agent has no policy assigned")
    
    # Log policy unassignment
    await log_policy_assignment(db, agent_id, agent.policy_id, 1, "unassigned")
    
    # Remove policy assignment
    agent.policy_id = None
    db.commit()
    
    return {"message": "Policy assignment removed successfully"}

@router.get("/agents/{agent_id}/policy-status", response_model=PolicyComplianceResponse)
async def get_agent_policy_status(agent_id: int, db: Session = Depends(get_db)):
    """Get detailed policy compliance status for an agent"""
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    if not agent.policy_id:
        raise HTTPException(status_code=404, detail="No policy assigned to this agent")
    
    compliance = db.query(PolicyCompliance).filter(
        and_(
            PolicyCompliance.agent_id == agent_id,
            PolicyCompliance.policy_id == agent.policy_id
        )
    ).first()
    
    if not compliance:
        # Initialize compliance tracking if not exists
        await initialize_compliance_tracking(db, agent_id, agent.policy_id)
        compliance = db.query(PolicyCompliance).filter(
            and_(
                PolicyCompliance.agent_id == agent_id,
                PolicyCompliance.policy_id == agent.policy_id
            )
        ).first()
    
    return compliance

@router.get("/policies/{policy_id}/agents", response_model=List[AgentPolicyResponse])
async def get_policy_agents(policy_id: int, db: Session = Depends(get_db)):
    """Get all agents assigned to a specific policy"""
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    agents = db.query(Agent).filter(Agent.policy_id == policy_id).all()
    
    result = []
    for agent in agents:
        compliance = db.query(PolicyCompliance).filter(
            and_(
                PolicyCompliance.agent_id == agent.id,
                PolicyCompliance.policy_id == policy_id
            )
        ).first()
        
        result.append(AgentPolicyResponse(
            agent_id=agent.id,
            agent_name=agent.name,
            policy_id=policy.id,
            policy_name=policy.name,
            compliance_status=compliance.status if compliance else "compliant",
            compliance_score=compliance.compliance_score if compliance else 100.0,
            last_check=compliance.last_check if compliance else datetime.now(timezone.utc)
        ))
    
    return result

@router.post("/agents/{agent_id}/check-compliance")
async def check_agent_compliance(agent_id: int, db: Session = Depends(get_db)):
    """Manually trigger compliance check for an agent"""
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    if not agent.policy_id:
        raise HTTPException(status_code=400, detail="Agent has no policy assigned")
    
    # Update compliance status
    from app.api.policies import update_compliance_status
    await update_compliance_status(db, agent_id, agent.policy_id)
    
    # Get updated compliance
    compliance = db.query(PolicyCompliance).filter(
        and_(
            PolicyCompliance.agent_id == agent_id,
            PolicyCompliance.policy_id == agent.policy_id
        )
    ).first()
    
    return {
        "message": "Compliance check completed",
        "compliance_status": compliance.status if compliance else "compliant",
        "compliance_score": compliance.compliance_score if compliance else 100.0,
        "violations_count": compliance.violations_count if compliance else 0,
        "last_check": compliance.last_check if compliance else datetime.now(timezone.utc)
    }

# Helper Functions
async def log_policy_assignment(db: Session, agent_id: int, policy_id: int, changed_by: int, change_type: str):
    """Log policy assignment changes"""
    history = PolicyHistory(
        policy_id=policy_id,
        changed_by=changed_by,
        change_type=change_type,
        change_reason=f"Agent {agent_id} policy {change_type}"
    )
    db.add(history)
    db.commit()

async def initialize_compliance_tracking(db: Session, agent_id: int, policy_id: int):
    """Initialize compliance tracking for an agent-policy combination"""
    existing = db.query(PolicyCompliance).filter(
        and_(
            PolicyCompliance.agent_id == agent_id,
            PolicyCompliance.policy_id == policy_id
        )
    ).first()
    
    if not existing:
        compliance = PolicyCompliance(
            agent_id=agent_id,
            policy_id=policy_id,
            compliance_score=100.0,
            violations_count=0,
            status="compliant",
            last_check=datetime.now(timezone.utc)
        )
        db.add(compliance)
        db.commit()
