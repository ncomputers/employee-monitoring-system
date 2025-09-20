from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime

class AgentCapabilities(BaseModel):
    track_applications: bool = True
    track_websites: bool = True
    track_keystrokes: bool = False
    track_screenshots: bool = False
    track_file_access: bool = False

class AgentBase(BaseModel):
    agent_id: str
    name: str
    computer_name: str
    ip_address: Optional[str] = None
    mac_address: Optional[str] = None
    os_version: Optional[str] = None
    version: Optional[str] = "1.0.0"
    capabilities: Optional[AgentCapabilities] = None

class AgentCreate(AgentBase):
    policy_id: Optional[int] = None
    group_id: Optional[int] = None

class AgentUpdate(BaseModel):
    name: Optional[str] = None
    policy_id: Optional[int] = None
    group_id: Optional[int] = None
    is_active: Optional[bool] = None
    capabilities: Optional[AgentCapabilities] = None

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

class AgentGenerationRequest(BaseModel):
    server_url: str
    agent_name: Optional[str] = None
    computer_name: Optional[str] = None
    capabilities: Optional[AgentCapabilities] = None
    policy_id: Optional[int] = None
    group_id: Optional[int] = None
    version: str = "1.0.0"
    include_installer: bool = True
    include_config: bool = True

class AgentGenerationResponse(BaseModel):
    success: bool
    message: str
    agent_id: Optional[str] = None
    download_urls: Optional[Dict[str, str]] = None
    generated_files: Optional[List[str]] = None
    error: Optional[str] = None

class AgentTemplate(BaseModel):
    name: str
    description: str
    version: str
    template_type: str  # "source", "config", "installer"
    content: str
    placeholders: List[str]
