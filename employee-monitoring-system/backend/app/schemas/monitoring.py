from pydantic import BaseModel
from typing import Any, Optional
from datetime import datetime

class MonitoringDataBase(BaseModel):
    data_type: str
    data: dict

class MonitoringDataCreate(MonitoringDataBase):
    agent_id: int

class MonitoringDataResponse(MonitoringDataBase):
    id: int
    agent_id: int
    timestamp: datetime
    
    class Config:
        from_attributes = True
