from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class PolicyBase(BaseModel):
    name: str
    description: Optional[str] = None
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
    work_days: List[int] = [1, 2, 3, 4, 5]

class PolicyCreate(PolicyBase):
    pass

class PolicyUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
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
