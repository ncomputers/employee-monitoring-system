from pydantic import BaseModel, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
import json

class PolicyBase(BaseModel):
    name: str
    description: Optional[str] = None
    monitoring_level: str = "standard"  # basic, standard, strict, custom
    screenshot_interval: int = 300  # seconds between screenshots
    data_retention_days: int = 30  # days to keep data
    track_applications: bool = True
    track_websites: bool = True
    track_keystrokes: bool = False
    track_screenshots: bool = False
    track_file_access: bool = False
    allowed_applications: List[str] = []
    blocked_applications: List[str] = []
    allowed_websites: List[str] = []
    blocked_websites: List[str] = []
    work_hours_start: str = "09:00"
    work_hours_end: str = "17:00"
    work_days: List[int] = [1, 2, 3, 4, 5]  # Monday to Friday

    @validator('work_hours_start', 'work_hours_end')
    def validate_time_format(cls, v):
        try:
            datetime.strptime(v, '%H:%M')
            return v
        except ValueError:
            raise ValueError('Time must be in HH:MM format')

    @validator('work_days')
    def validate_work_days(cls, v):
        if not all(1 <= day <= 7 for day in v):
            raise ValueError('Work days must be between 1 (Monday) and 7 (Sunday)')
        return v

    @validator('monitoring_level')
    def validate_monitoring_level(cls, v):
        allowed_levels = ['basic', 'standard', 'strict', 'custom']
        if v not in allowed_levels:
            raise ValueError(f'Monitoring level must be one of: {allowed_levels}')
        return v

class PolicyCreate(PolicyBase):
    pass

class PolicyUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    monitoring_level: Optional[str] = None
    screenshot_interval: Optional[int] = None
    data_retention_days: Optional[int] = None
    track_applications: Optional[bool] = None
    track_websites: Optional[bool] = None
    track_keystrokes: Optional[bool] = None
    track_screenshots: Optional[bool] = None
    track_file_access: Optional[bool] = None
    allowed_applications: Optional[List[str]] = None
    blocked_applications: Optional[List[str]] = None
    allowed_websites: Optional[List[str]] = None
    blocked_websites: Optional[List[str]] = None
    work_hours_start: Optional[str] = None
    work_hours_end: Optional[str] = None
    work_days: Optional[List[int]] = None

class PolicyResponse(PolicyBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Policy Template Schemas
class PolicyTemplateBase(BaseModel):
    name: str
    description: Optional[str] = None
    template_type: str  # 'default', 'strict', 'relaxed', 'custom'
    settings: Dict[str, Any]

class PolicyTemplateCreate(PolicyTemplateBase):
    pass

class PolicyTemplateResponse(PolicyTemplateBase):
    id: int
    is_system_template: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Policy Violation Schemas
class PolicyViolationBase(BaseModel):
    violation_type: str  # 'application', 'website', 'time', 'keystroke', 'screenshot'
    violation_data: Optional[Dict[str, Any]] = None
    severity: str = "medium"  # 'low', 'medium', 'high', 'critical'
    notes: Optional[str] = None

class PolicyViolationCreate(PolicyViolationBase):
    agent_id: int
    policy_id: int

class PolicyViolationUpdate(BaseModel):
    is_resolved: Optional[bool] = None
    resolved_by: Optional[int] = None
    notes: Optional[str] = None

class PolicyViolationResponse(PolicyViolationBase):
    id: int
    agent_id: int
    policy_id: int
    is_resolved: bool
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Policy Compliance Schemas
class PolicyComplianceBase(BaseModel):
    compliance_score: float = 100.0
    violations_count: int = 0
    status: str = "compliant"  # 'compliant', 'warning', 'violation', 'critical'
    notes: Optional[str] = None

class PolicyComplianceUpdate(BaseModel):
    compliance_score: Optional[float] = None
    violations_count: Optional[int] = None
    status: Optional[str] = None
    notes: Optional[str] = None

class PolicyComplianceResponse(PolicyComplianceBase):
    id: int
    agent_id: int
    policy_id: int
    last_check: datetime
    last_violation: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Policy History Schemas
class PolicyHistoryBase(BaseModel):
    change_type: str  # 'created', 'updated', 'deleted', 'assigned', 'unassigned'
    old_values: Optional[Dict[str, Any]] = None
    new_values: Optional[Dict[str, Any]] = None
    change_reason: Optional[str] = None

class PolicyHistoryCreate(PolicyHistoryBase):
    policy_id: int
    changed_by: int

class PolicyHistoryResponse(PolicyHistoryBase):
    id: int
    policy_id: int
    changed_by: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Agent Policy Assignment Schemas
class AgentPolicyAssignment(BaseModel):
    agent_id: int
    policy_id: int

class AgentPolicyResponse(BaseModel):
    agent_id: int
    agent_name: str
    policy_id: int
    policy_name: str
    compliance_status: Optional[str] = None
    compliance_score: Optional[float] = None
    last_check: Optional[datetime] = None
    
    class Config:
        from_attributes = True
