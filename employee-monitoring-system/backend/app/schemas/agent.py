from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class AgentBase(BaseModel):
    agent_id: str
    name: str
    computer_name: str
    ip_address: Optional[str] = None
    mac_address: Optional[str] = None
    os_version: Optional[str] = None

class AgentCreate(AgentBase):
    policy_id: Optional[int] = None
    group_id: Optional[int] = None

class AgentUpdate(BaseModel):
    name: Optional[str] = None
    policy_id: Optional[int] = None
    group_id: Optional[int] = None
    is_active: Optional[bool] = None

class AgentResponse(AgentBase):
    id: int
    is_active: bool
    last_heartbeat: Optional[datetime] = None
    policy_id: Optional[int] = None
    group_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
