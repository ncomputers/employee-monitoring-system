from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta, timezone
from app.core.database import get_db
from app.models.monitoring_data import MonitoringData
from app.models.agent import Agent
from app.schemas.monitoring import MonitoringDataResponse, MonitoringDataCreate
# Authentication removed for development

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
    start_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    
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
    
    db_data = MonitoringData(**data.model_dump())
    db.add(db_data)
    db.commit()
    db.refresh(db_data)
    return db_data

@router.post("/data/bulk")
async def create_bulk_monitoring_data(
    agent_id: str,
    timestamp: datetime,
    data: List[dict],
    db: Session = Depends(get_db)
):
    """Bulk endpoint for agent data submission (no authentication required)"""
    # Find agent by agent_id string
    agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Create monitoring data entries
    created_count = 0
    for item in data:
        try:
            db_data = MonitoringData(
                agent_id=agent.id,
                data_type=item.get('data_type', 'unknown'),
                data=item.get('data', {}),
                timestamp=item.get('timestamp', timestamp)
            )
            db.add(db_data)
            created_count += 1
        except Exception as e:
            # Log error but continue processing
            print(f"Error creating monitoring data entry: {e}")
            continue
    
    db.commit()
    
    return {
        "message": f"Successfully created {created_count} monitoring data entries",
        "agent_id": agent_id,
        "created_count": created_count
    }

@router.get("/stats/{agent_id}")
async def get_agent_stats(agent_id: int, db: Session = Depends(get_db)):
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get stats for last 24 hours
    start_time = datetime.now(timezone.utc) - timedelta(hours=24)
    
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

# New monitoring endpoints for specific data types
@router.get("/data")
async def get_monitoring_data_by_query(
    agent_id: int,
    hours: int = 24,
    data_type: str = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get monitoring data with query parameters"""
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Calculate time range
    start_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    
    query = db.query(MonitoringData).filter(
        MonitoringData.agent_id == agent_id,
        MonitoringData.timestamp >= start_time
    )
    
    if data_type:
        query = query.filter(MonitoringData.data_type == data_type)
    
    data = query.order_by(MonitoringData.timestamp.desc()).limit(limit).all()
    
    return {
        "agent_id": agent_id,
        "data_type": data_type,
        "period_hours": hours,
        "count": len(data),
        "data": [
            {
                "id": item.id,
                "data_type": item.data_type,
                "data": item.data,
                "timestamp": item.timestamp.isoformat()
            }
            for item in data
        ]
    }

@router.get("/applications")
async def get_application_monitoring(
    agent_id: int,
    hours: int = 24,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get application monitoring data"""
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get application data
    start_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    data = db.query(MonitoringData).filter(
        MonitoringData.agent_id == agent_id,
        MonitoringData.data_type == 'application',
        MonitoringData.timestamp >= start_time
    ).order_by(MonitoringData.timestamp.desc()).limit(limit).all()
    
    # Process application data
    applications = []
    for item in data:
        app_data = item.data
        applications.append({
            "id": item.id,
            "application_name": app_data.get('name', 'Unknown'),
            "window_title": app_data.get('window_title', ''),
            "process_id": app_data.get('process_id'),
            "start_time": app_data.get('start_time'),
            "end_time": app_data.get('end_time'),
            "duration": app_data.get('duration'),
            "timestamp": item.timestamp.isoformat()
        })
    
    return {
        "agent_id": agent_id,
        "period_hours": hours,
        "count": len(applications),
        "applications": applications
    }

@router.get("/websites")
async def get_website_monitoring(
    agent_id: int,
    hours: int = 24,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get website monitoring data"""
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get website data
    start_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    data = db.query(MonitoringData).filter(
        MonitoringData.agent_id == agent_id,
        MonitoringData.data_type == 'website',
        MonitoringData.timestamp >= start_time
    ).order_by(MonitoringData.timestamp.desc()).limit(limit).all()
    
    # Process website data
    websites = []
    for item in data:
        website_data = item.data
        websites.append({
            "id": item.id,
            "url": website_data.get('url', ''),
            "domain": website_data.get('domain', ''),
            "title": website_data.get('title', ''),
            "visit_duration": website_data.get('duration'),
            "timestamp": item.timestamp.isoformat()
        })
    
    return {
        "agent_id": agent_id,
        "period_hours": hours,
        "count": len(websites),
        "websites": websites
    }

@router.get("/screenshots")
async def get_screenshot_monitoring(
    agent_id: int,
    hours: int = 24,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get screenshot monitoring data"""
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get screenshot data
    start_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    data = db.query(MonitoringData).filter(
        MonitoringData.agent_id == agent_id,
        MonitoringData.data_type == 'screenshot',
        MonitoringData.timestamp >= start_time
    ).order_by(MonitoringData.timestamp.desc()).limit(limit).all()
    
    # Process screenshot data
    screenshots = []
    for item in data:
        screenshot_data = item.data
        screenshots.append({
            "id": item.id,
            "file_path": screenshot_data.get('file_path', ''),
            "file_size": screenshot_data.get('file_size'),
            "resolution": screenshot_data.get('resolution', ''),
            "window_title": screenshot_data.get('window_title', ''),
            "timestamp": item.timestamp.isoformat()
        })
    
    return {
        "agent_id": agent_id,
        "period_hours": hours,
        "count": len(screenshots),
        "screenshots": screenshots
    }

@router.get("/files")
async def get_file_monitoring(
    agent_id: int,
    hours: int = 24,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get file activity monitoring data"""
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get file data
    start_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    data = db.query(MonitoringData).filter(
        MonitoringData.agent_id == agent_id,
        MonitoringData.data_type == 'file',
        MonitoringData.timestamp >= start_time
    ).order_by(MonitoringData.timestamp.desc()).limit(limit).all()
    
    # Process file data
    files = []
    for item in data:
        file_data = item.data
        files.append({
            "id": item.id,
            "file_path": file_data.get('file_path', ''),
            "file_name": file_data.get('file_name', ''),
            "action": file_data.get('action', ''),  # created, modified, deleted, accessed
            "file_size": file_data.get('file_size'),
            "file_type": file_data.get('file_type', ''),
            "timestamp": item.timestamp.isoformat()
        })
    
    return {
        "agent_id": agent_id,
        "period_hours": hours,
        "count": len(files),
        "files": files
    }

@router.get("/keystrokes")
async def get_keystroke_monitoring(
    agent_id: int,
    hours: int = 24,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get keystroke monitoring data"""
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get keystroke data
    start_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    data = db.query(MonitoringData).filter(
        MonitoringData.agent_id == agent_id,
        MonitoringData.data_type == 'keystroke',
        MonitoringData.timestamp >= start_time
    ).order_by(MonitoringData.timestamp.desc()).limit(limit).all()
    
    # Process keystroke data
    keystrokes = []
    for item in data:
        keystroke_data = item.data
        keystrokes.append({
            "id": item.id,
            "key": keystroke_data.get('key', ''),
            "window_title": keystroke_data.get('window_title', ''),
            "application": keystroke_data.get('application', ''),
            "timestamp": item.timestamp.isoformat()
        })
    
    return {
        "agent_id": agent_id,
        "period_hours": hours,
        "count": len(keystrokes),
        "keystrokes": keystrokes
    }

@router.get("/mouse")
async def get_mouse_monitoring(
    agent_id: int,
    hours: int = 24,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get mouse activity monitoring data"""
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get mouse data
    start_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    data = db.query(MonitoringData).filter(
        MonitoringData.agent_id == agent_id,
        MonitoringData.data_type == 'mouse',
        MonitoringData.timestamp >= start_time
    ).order_by(MonitoringData.timestamp.desc()).limit(limit).all()
    
    # Process mouse data
    mouse_activities = []
    for item in data:
        mouse_data = item.data
        mouse_activities.append({
            "id": item.id,
            "action": mouse_data.get('action', ''),  # click, move, scroll
            "position": mouse_data.get('position', {}),
            "button": mouse_data.get('button', ''),
            "window_title": mouse_data.get('window_title', ''),
            "timestamp": item.timestamp.isoformat()
        })
    
    return {
        "agent_id": agent_id,
        "period_hours": hours,
        "count": len(mouse_activities),
        "mouse_activities": mouse_activities
    }

@router.get("/realtime")
async def get_realtime_data(
    agent_id: int,
    db: Session = Depends(get_db)
):
    """Get real-time monitoring data"""
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get recent data (last 5 minutes)
    start_time = datetime.now(timezone.utc) - timedelta(minutes=5)
    data = db.query(MonitoringData).filter(
        MonitoringData.agent_id == agent_id,
        MonitoringData.timestamp >= start_time
    ).order_by(MonitoringData.timestamp.desc()).limit(50).all()
    
    # Group by data type
    realtime_data = {
        "applications": [],
        "websites": [],
        "keystrokes": [],
        "files": [],
        "screenshots": [],
        "mouse": []
    }
    
    for item in data:
        if item.data_type in realtime_data:
            realtime_data[item.data_type].append({
                "id": item.id,
                "data": item.data,
                "timestamp": item.timestamp.isoformat()
            })
    
    return {
        "agent_id": agent_id,
        "period": "5_minutes",
        "last_heartbeat": agent.last_heartbeat.isoformat() if agent.last_heartbeat else None,
        "data": realtime_data
    }

@router.get("/stream")
async def get_data_stream(
    agent_id: int,
    db: Session = Depends(get_db)
):
    """Get data stream for real-time updates"""
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get streaming data (last 1 minute)
    start_time = datetime.now(timezone.utc) - timedelta(minutes=1)
    data = db.query(MonitoringData).filter(
        MonitoringData.agent_id == agent_id,
        MonitoringData.timestamp >= start_time
    ).order_by(MonitoringData.timestamp.desc()).all()
    
    return {
        "agent_id": agent_id,
        "stream_period": "1_minute",
        "count": len(data),
        "stream_data": [
            {
                "id": item.id,
                "data_type": item.data_type,
                "data": item.data,
                "timestamp": item.timestamp.isoformat()
            }
            for item in data
        ]
    }

@router.get("/activity")
async def get_activity_feed(
    agent_id: int,
    hours: int = 24,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get live activity feed"""
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get activity data
    start_time = datetime.now(timezone.utc) - timedelta(hours=hours)
    data = db.query(MonitoringData).filter(
        MonitoringData.agent_id == agent_id,
        MonitoringData.timestamp >= start_time
    ).order_by(MonitoringData.timestamp.desc()).limit(limit).all()
    
    # Create activity feed
    activities = []
    for item in data:
        activity_summary = f"{item.data_type.title()} activity"
        if item.data_type == 'application' and 'name' in item.data:
            activity_summary = f"Using {item.data['name']}"
        elif item.data_type == 'website' and 'url' in item.data:
            activity_summary = f"Visited {item.data['url']}"
        elif item.data_type == 'file' and 'file_name' in item.data:
            activity_summary = f"Accessed {item.data['file_name']}"
        
        activities.append({
            "id": item.id,
            "type": item.data_type,
            "summary": activity_summary,
            "timestamp": item.timestamp.isoformat(),
            "data": item.data
        })
    
    return {
        "agent_id": agent_id,
        "period_hours": hours,
        "count": len(activities),
        "activities": activities
    }

@router.get("/compliance")
async def get_compliance_data(
    agent_id: int,
    db: Session = Depends(get_db)
):
    """Get policy compliance data"""
    # Verify agent exists
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get compliance data from policy compliance table
    from app.models.policy_compliance import PolicyCompliance
    compliance = db.query(PolicyCompliance).filter(
        PolicyCompliance.agent_id == agent_id
    ).order_by(PolicyCompliance.last_check.desc()).first()
    
    if not compliance:
        return {
            "agent_id": agent_id,
            "compliance_status": "no_policy",
            "message": "No compliance data available"
        }
    
    return {
        "agent_id": agent_id,
        "policy_id": compliance.policy_id,
        "compliance_score": compliance.compliance_score,
        "violations_count": compliance.violations_count,
        "status": compliance.status,
        "last_check": compliance.last_check.isoformat(),
        "last_violation": compliance.last_violation.isoformat() if compliance.last_violation else None,
        "notes": compliance.notes
    }