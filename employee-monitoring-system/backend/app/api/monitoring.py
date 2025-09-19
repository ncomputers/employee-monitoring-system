from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from app.core.database import get_db
from app.models.monitoring_data import MonitoringData
from app.models.agent import Agent
from app.schemas.monitoring import MonitoringDataResponse, MonitoringDataCreate

router = APIRouter()

@router.get("/data/{agent_id}", response_model=List[MonitoringDataResponse])
async def get_monitoring_data(
    agent_id: int, 
    hours: int = 24,
    data_type: str = None,
    db: Session = Depends(get_db)
):
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Calculate time range
    start_time = datetime.utcnow() - timedelta(hours=hours)
    
    query = db.query(MonitoringData).filter(
        MonitoringData.agent_id == agent_id,
        MonitoringData.timestamp >= start_time
    )
    
    if data_type:
        query = query.filter(MonitoringData.data_type == data_type)
    
    data = query.order_by(MonitoringData.timestamp.desc()).all()
    return data

@router.post("/data", response_model=MonitoringDataResponse)
async def create_monitoring_data(data: MonitoringDataCreate, db: Session = Depends(get_db)):
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == data.agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    db_data = MonitoringData(**data.dict())
    db.add(db_data)
    db.commit()
    db.refresh(db_data)
    return db_data

@router.get("/stats/{agent_id}")
async def get_agent_stats(agent_id: int, db: Session = Depends(get_db)):
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get stats for last 24 hours
    start_time = datetime.utcnow() - timedelta(hours=24)
    
    # Count by data type
    stats = {}
    data_types = ['application', 'website', 'keystroke', 'screenshot']
    
    for data_type in data_types:
        count = db.query(MonitoringData).filter(
            MonitoringData.agent_id == agent_id,
            MonitoringData.data_type == data_type,
            MonitoringData.timestamp >= start_time
        ).count()
        stats[data_type] = count
    
    return {
        "agent_id": agent_id,
        "period": "24_hours",
        "stats": stats,
        "last_heartbeat": agent.last_heartbeat
    }
