from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timezone
from pathlib import Path
from app.core.database import get_db
from app.models.agent import Agent
from app.models.policy import Policy
from app.schemas.agent import AgentCreate, AgentResponse, AgentUpdate, AgentCapabilities, AgentGenerationRequest, AgentGenerationResponse
from app.schemas.policy import PolicyResponse
# Authentication removed for development
from app.services.agent_generation_service import AgentGenerationService
from app.services.agent_management_service import AgentManagementService

router = APIRouter()

# Initialize services
agent_generation_service = AgentGenerationService()
agent_management_service = AgentManagementService()

@router.get("/", response_model=List[AgentResponse])
async def get_agents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    agents = db.query(Agent).offset(skip).limit(limit).all()
    return agents

@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(agent_id: int, db: Session = Depends(get_db)):
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent

@router.post("/", response_model=AgentResponse)
async def create_agent(agent: AgentCreate, db: Session = Depends(get_db)):
    # Check if agent already exists
    existing_agent = db.query(Agent).filter(Agent.agent_id == agent.agent_id).first()
    if existing_agent:
        # Update existing agent
        existing_agent.name = agent.name
        existing_agent.computer_name = agent.computer_name
        existing_agent.ip_address = agent.ip_address
        existing_agent.os_version = agent.os_version
        existing_agent.version = agent.version
        existing_agent.capabilities = agent.capabilities.model_dump() if agent.capabilities else None
        existing_agent.last_heartbeat = datetime.now(timezone.utc)
        existing_agent.is_active = True
        
        db.commit()
        db.refresh(existing_agent)
        return existing_agent
    
    # Create new agent
    agent_data = agent.model_dump()
    if agent_data.get('capabilities'):
        agent_data['capabilities'] = agent_data['capabilities'].model_dump()
    
    db_agent = Agent(**agent_data)
    db_agent.last_heartbeat = datetime.now(timezone.utc)
    db.add(db_agent)
    db.commit()
    db.refresh(db_agent)
    return db_agent

@router.post("/register", response_model=AgentResponse)
async def register_agent(agent: AgentCreate, db: Session = Depends(get_db)):
    """Public endpoint for agent registration (no authentication required)"""
    # Check if agent already exists
    existing_agent = db.query(Agent).filter(Agent.agent_id == agent.agent_id).first()
    if existing_agent:
        # Update existing agent
        existing_agent.name = agent.name
        existing_agent.computer_name = agent.computer_name
        existing_agent.ip_address = agent.ip_address
        existing_agent.os_version = agent.os_version
        existing_agent.version = agent.version
        existing_agent.capabilities = agent.capabilities.model_dump() if agent.capabilities else None
        existing_agent.last_heartbeat = datetime.now(timezone.utc)
        existing_agent.is_active = True
        
        db.commit()
        db.refresh(existing_agent)
        return existing_agent
    
    # Create new agent
    agent_data = agent.model_dump()
    if agent_data.get('capabilities'):
        agent_data['capabilities'] = agent_data['capabilities'].model_dump()
    
    db_agent = Agent(**agent_data)
    db_agent.last_heartbeat = datetime.now(timezone.utc)
    db.add(db_agent)
    db.commit()
    db.refresh(db_agent)
    return db_agent

@router.post("/{agent_id}/heartbeat")
async def update_heartbeat(agent_id: int, heartbeat_data: dict = None, db: Session = Depends(get_db)):
    """Update agent heartbeat with system information"""
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    agent.last_heartbeat = datetime.now(timezone.utc)
    agent.is_active = True
    
    # Update system information if provided
    if heartbeat_data:
        if 'system_info' in heartbeat_data:
            # Store system info in capabilities or create a separate field
            if not agent.capabilities:
                agent.capabilities = {}
            agent.capabilities['last_system_info'] = heartbeat_data['system_info']
            agent.capabilities['last_heartbeat_data'] = heartbeat_data
    
    db.commit()
    
    return {
        "message": "Heartbeat updated successfully",
        "agent_id": agent_id,
        "timestamp": agent.last_heartbeat.isoformat(),
        "status": "active"
    }

@router.get("/{agent_id}/status")
async def get_agent_status(agent_id: int, db: Session = Depends(get_db)):
    """Get agent status and health information"""
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Calculate if agent is online (heartbeat within last 5 minutes)
    now = datetime.now(timezone.utc)
    is_online = False
    if agent.last_heartbeat:
        time_diff = now - agent.last_heartbeat
        is_online = time_diff.total_seconds() < 300  # 5 minutes
    
    return {
        "agent_id": agent_id,
        "agent_name": agent.name,
        "is_active": agent.is_active,
        "is_online": is_online,
        "last_heartbeat": agent.last_heartbeat.isoformat() if agent.last_heartbeat else None,
        "status": "online" if is_online else "offline",
        "system_info": agent.capabilities.get('last_system_info', {}) if agent.capabilities else {},
        "created_at": agent.created_at.isoformat() if agent.created_at else None,
        "updated_at": agent.updated_at.isoformat() if agent.updated_at else None
    }

@router.get("/{agent_id}/config")
async def get_agent_config(agent_id: int, db: Session = Depends(get_db)):
    """Get agent configuration"""
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    # Get assigned policy
    policy_config = {}
    if agent.policy_id:
        policy = db.query(Policy).filter(Policy.id == agent.policy_id).first()
        if policy:
            policy_config = {
                "policy_id": policy.id,
                "policy_name": policy.name,
                "monitoring_level": policy.monitoring_level,
                "screenshot_interval": policy.screenshot_interval,
                "data_retention_days": policy.data_retention_days,
                "track_applications": policy.track_applications,
                "track_websites": policy.track_websites,
                "track_keystrokes": policy.track_keystrokes,
                "track_screenshots": policy.track_screenshots,
                "track_file_access": policy.track_file_access,
                "work_hours_start": policy.work_hours_start,
                "work_hours_end": policy.work_hours_end,
                "work_days": policy.work_days
            }
    
    return {
        "agent_id": agent_id,
        "agent_name": agent.name,
        "computer_name": agent.computer_name,
        "ip_address": agent.ip_address,
        "os_version": agent.os_version,
        "version": agent.version,
        "capabilities": agent.capabilities,
        "policy_config": policy_config,
        "server_url": "http://localhost:8000",
        "heartbeat_interval": 30,
        "data_sync_interval": 60
    }

@router.post("/{agent_id}/assign-policy")
async def assign_policy_to_agent(agent_id: int, policy_data: dict, db: Session = Depends(get_db)):
    """Assign a policy to an agent"""
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    policy_id = policy_data.get('policy_id')
    if not policy_id:
        raise HTTPException(status_code=400, detail="policy_id is required")
    
    policy = db.query(Policy).filter(Policy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    # Assign policy to agent
    agent.policy_id = policy_id
    agent.updated_at = datetime.now(timezone.utc)
    db.commit()
    
    return {
        "message": "Policy assigned successfully",
        "agent_id": agent_id,
        "agent_name": agent.name,
        "policy_id": policy_id,
        "policy_name": policy.name,
        "assigned_at": agent.updated_at.isoformat()
    }

@router.get("/{agent_id}/policy-by-string", response_model=PolicyResponse)
async def get_agent_policy_by_string(agent_id: str, db: Session = Depends(get_db)):
    """Get policy assigned to an agent by agent_id string (no authentication required)"""
    agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    if not agent.policy_id:
        raise HTTPException(status_code=404, detail="No policy assigned to this agent")
    
    policy = db.query(Policy).filter(Policy.id == agent.policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    
    return policy

@router.put("/{agent_id}", response_model=AgentResponse)
async def update_agent(agent_id: int, agent: AgentUpdate, db: Session = Depends(get_db)):
    db_agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not db_agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    for key, value in agent.model_dump(exclude_unset=True).items():
        if key == 'capabilities' and value:
            setattr(db_agent, key, value.model_dump())
        else:
            setattr(db_agent, key, value)
    
    db.commit()
    db.refresh(db_agent)
    return db_agent

@router.delete("/{agent_id}")
async def delete_agent(agent_id: int, db: Session = Depends(get_db)):
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    db.delete(agent)
    db.commit()
    return {"message": "Agent deleted successfully"}

@router.get("/download/config")
async def download_agent_config(
    server_url: str = "http://localhost:8000",
    agent_name: str = "",
    track_applications: bool = True,
    track_websites: bool = True,
    track_keystrokes: bool = False,
    track_screenshots: bool = False,
    track_file_access: bool = False,
    db: Session = Depends(get_db)
):
    """Generate and download agent configuration file"""
    import json
    from fastapi.responses import Response
    
    config = {
        "AgentConfiguration": {
            "ServerUrl": server_url,
            "AgentName": agent_name or "Agent",
            "HeartbeatInterval": 30,
            "DataSyncInterval": 60,
            "TrackApplications": track_applications,
            "TrackWebsites": track_websites,
            "TrackKeystrokes": track_keystrokes,
            "TrackScreenshots": track_screenshots,
            "TrackFileAccess": track_file_access,
            "AllowedApplications": [],
            "BlockedApplications": [],
            "AllowedWebsites": [],
            "BlockedWebsites": [],
            "WorkHoursStart": "09:00",
            "WorkHoursEnd": "17:00",
            "WorkDays": [1, 2, 3, 4, 5]
        }
    }
    
    config_json = json.dumps(config, indent=2)
    
    return Response(
        content=config_json,
        media_type="application/json",
        headers={
            "Content-Disposition": "attachment; filename=agent-config.json"
        }
    )

@router.get("/download/installer")
async def download_agent_installer(
    server_url: str = "http://localhost:8000",
    db: Session = Depends(get_db)
):
    """Generate and download agent installer script"""
    from fastapi.responses import Response
    
    installer_script = f'''@echo off
echo Installing Employee Monitoring Agent...

REM Set server URL
set SERVER_URL={server_url}

REM Create service directory
set SERVICE_DIR=C:\\Program Files\\EmployeeMonitoringAgent
if not exist "%SERVICE_DIR%" mkdir "%SERVICE_DIR%"

REM Download agent files (placeholder - in production, host the actual agent files)
echo Downloading agent files...
REM curl -o "%SERVICE_DIR%\\EmployeeMonitoringAgent.exe" "%SERVER_URL%/api/agents/download/binary"
REM curl -o "%SERVICE_DIR%\\appsettings.json" "%SERVER_URL%/api/agents/download/config?server_url=%SERVER_URL%"

REM Create configuration
echo Creating configuration...
echo {{
echo   "AgentConfiguration": {{
echo     "ServerUrl": "%SERVER_URL%",
echo     "AgentName": "%COMPUTERNAME%",
echo     "HeartbeatInterval": 30,
echo     "DataSyncInterval": 60,
echo     "TrackApplications": true,
echo     "TrackWebsites": true,
echo     "TrackKeystrokes": false,
echo     "TrackScreenshots": false,
echo     "TrackFileAccess": false,
echo     "AllowedApplications": [],
echo     "BlockedApplications": [],
echo     "AllowedWebsites": [],
echo     "BlockedWebsites": [],
echo     "WorkHoursStart": "09:00",
echo     "WorkHoursEnd": "17:00",
echo     "WorkDays": [1, 2, 3, 4, 5]
echo   }}
echo }} > "%SERVICE_DIR%\\appsettings.json"

REM Install Windows Service
echo Installing Windows Service...
sc create "EmployeeMonitoringAgent" binPath= "%SERVICE_DIR%\\EmployeeMonitoringAgent.exe" start= auto DisplayName= "Employee Monitoring Agent"

REM Start service
echo Starting service...
sc start "EmployeeMonitoringAgent"

echo Installation completed!
echo Service Name: EmployeeMonitoringAgent
echo Service Directory: %SERVICE_DIR%
echo Server URL: %SERVER_URL%
pause
'''
    
    return Response(
        content=installer_script,
        media_type="text/plain",
        headers={
            "Content-Disposition": "attachment; filename=install-agent.bat"
        }
    )

@router.get("/download/powershell-installer")
async def download_powershell_installer(
    server_url: str = "http://localhost:8000",
    db: Session = Depends(get_db)
):
    """Generate and download PowerShell installer script"""
    from fastapi.responses import Response
    
    installer_script = f'''# Employee Monitoring Agent PowerShell Installer
param(
    [string]$ServerUrl = "{server_url}",
    [string]$AgentName = $env:COMPUTERNAME
)

Write-Host "Installing Employee Monitoring Agent..." -ForegroundColor Green

# Create service directory
$serviceDir = "C:\\Program Files\\EmployeeMonitoringAgent"
if (!(Test-Path $serviceDir)) {{
    New-Item -ItemType Directory -Path $serviceDir -Force | Out-Null
}}

# Download agent files (placeholder - in production, host the actual agent files)
Write-Host "Downloading agent files..." -ForegroundColor Yellow
# Invoke-WebRequest -Uri "$ServerUrl/api/agents/download/binary" -OutFile "$serviceDir\\EmployeeMonitoringAgent.exe"
# Invoke-WebRequest -Uri "$ServerUrl/api/agents/download/config?server_url=$ServerUrl" -OutFile "$serviceDir\\appsettings.json"

# Create configuration
Write-Host "Creating configuration..." -ForegroundColor Yellow
$config = @{{
    AgentConfiguration = @{{
        ServerUrl = $ServerUrl
        AgentName = $AgentName
        HeartbeatInterval = 30
        DataSyncInterval = 60
        TrackApplications = $true
        TrackWebsites = $true
        TrackKeystrokes = $false
        TrackScreenshots = $false
        TrackFileAccess = $false
        AllowedApplications = @()
        BlockedApplications = @()
        AllowedWebsites = @()
        BlockedWebsites = @()
        WorkHoursStart = "09:00"
        WorkHoursEnd = "17:00"
        WorkDays = @(1, 2, 3, 4, 5)
    }}
}} | ConvertTo-Json -Depth 10

$config | Out-File -FilePath "$serviceDir\\appsettings.json" -Encoding UTF8

# Install Windows Service
$serviceName = "EmployeeMonitoringAgent"
$serviceDisplayName = "Employee Monitoring Agent"
$serviceDescription = "Monitors employee computer activity"

# Check if service already exists
if (Get-Service -Name $serviceName -ErrorAction SilentlyContinue) {{
    Write-Host "Stopping existing service..." -ForegroundColor Yellow
    Stop-Service -Name $serviceName -Force -ErrorAction SilentlyContinue
    sc.exe delete $serviceName
}}

# Create service
Write-Host "Creating Windows Service..." -ForegroundColor Yellow
New-Service -Name $serviceName -BinaryPathName "$serviceDir\\EmployeeMonitoringAgent.exe" -DisplayName $serviceDisplayName -Description $serviceDescription -StartupType Automatic

# Start service
Write-Host "Starting service..." -ForegroundColor Yellow
Start-Service -Name $serviceName

Write-Host "Employee Monitoring Agent installed successfully!" -ForegroundColor Green
Write-Host "Service Name: $serviceName" -ForegroundColor Cyan
Write-Host "Service Directory: $serviceDir" -ForegroundColor Cyan
Write-Host "Server URL: $ServerUrl" -ForegroundColor Cyan
'''
    
    return Response(
        content=installer_script,
        media_type="text/plain",
        headers={
            "Content-Disposition": "attachment; filename=install-agent.ps1"
        }
    )

@router.post("/generate", response_model=AgentGenerationResponse)
async def generate_agent(
    request: AgentGenerationRequest,
    db: Session = Depends(get_db)
):
    """Generate a new agent executable with configuration"""
    try:
        # Generate the agent
        result = agent_generation_service.generate_agent(request)
        
        if result.success and result.agent_id:
            # Register agent generation in management service
            agent_management_service.register_agent_generation(
                result.agent_id, 
                request.model_dump()
            )
            
            # Optionally save agent info to database
            agent_data = AgentCreate(
                agent_id=result.agent_id,
                name=request.agent_name or "GeneratedAgent",
                computer_name=request.computer_name or "Unknown",
                version=request.version,
                capabilities=request.capabilities,
                policy_id=request.policy_id,
                group_id=request.group_id
            )
            
            # Create agent record in database
            db_agent = Agent(**agent_data.model_dump())
            db_agent.last_heartbeat = datetime.now(timezone.utc)
            db.add(db_agent)
            db.commit()
            db.refresh(db_agent)
        
        return result
        
    except Exception as e:
        return AgentGenerationResponse(
            success=False,
            message="Failed to generate agent",
            error=str(e)
        )

@router.get("/download/{agent_id}/{file_type}")
async def download_agent_file(
    agent_id: str,
    file_type: str,
    db: Session = Depends(get_db),
):
    """Download a specific agent file"""
    try:
        file_path = agent_generation_service.get_agent_file(agent_id, file_type)
        
        if not file_path or not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        # Record the download
        agent_management_service.record_download(agent_id, file_type)
        
        # Determine media type based on file extension
        media_type_map = {
            ".exe": "application/octet-stream",
            ".json": "application/json",
            ".bat": "text/plain",
            ".ps1": "text/plain"
        }
        
        media_type = media_type_map.get(file_path.suffix, "application/octet-stream")
        
        return FileResponse(
            path=file_path,
            media_type=media_type,
            filename=file_path.name,
            headers={
                "Content-Disposition": f"attachment; filename={file_path.name}"
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/templates")
async def get_agent_templates(
):
    """Get available agent templates"""
    try:
        templates = []
        templates_dir = Path("templates/agents")
        
        if templates_dir.exists():
            for template_file in templates_dir.glob("*"):
                if template_file.is_file():
                    templates.append({
                        "name": template_file.stem,
                        "type": template_file.suffix[1:],
                        "size": template_file.stat().st_size,
                        "modified": template_file.stat().st_mtime
                    })
        
        return {"templates": templates}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/management/statistics")
async def get_agent_statistics(
):
    """Get agent generation and management statistics"""
    try:
        stats = agent_management_service.get_agent_statistics()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/management/metadata")
async def get_all_agent_metadata(
):
    """Get metadata for all generated agents"""
    try:
        metadata = agent_management_service.get_all_agent_metadata()
        return {"agents": metadata}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/management/{agent_id}/metadata")
async def get_agent_metadata(
    agent_id: str,
):
    """Get metadata for a specific agent"""
    try:
        metadata = agent_management_service.get_agent_metadata(agent_id)
        if not metadata:
            raise HTTPException(status_code=404, detail="Agent not found")
        return metadata
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/management/{agent_id}/health")
async def get_agent_health(
    agent_id: str,
):
    """Get health status of an agent"""
    try:
        health = agent_management_service.get_agent_health_status(agent_id)
        return health
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/management/{agent_id}/versions")
async def get_agent_versions(
    agent_id: str,
):
    """Get version history for an agent"""
    try:
        versions = agent_management_service.get_agent_versions(agent_id)
        return {"versions": versions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/management/{agent_id}/record-download")
async def record_agent_download(
    agent_id: str,
    file_type: str,
):
    """Record a file download for an agent"""
    try:
        success = agent_management_service.record_download(agent_id, file_type)
        if success:
            return {"message": "Download recorded successfully"}
        else:
            raise HTTPException(status_code=404, detail="Agent not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/management/{agent_id}")
async def delete_agent_files(
    agent_id: str,
):
    """Delete all files for an agent"""
    try:
        success = agent_management_service.delete_agent_files(agent_id)
        if success:
            return {"message": "Agent files deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Agent not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/management/cleanup")
async def cleanup_old_agents(
    days_old: int = 30,
):
    """Clean up agents older than specified days"""
    try:
        cleaned_count = agent_management_service.cleanup_old_agents(days_old)
        return {"message": f"Cleaned up {cleaned_count} old agents"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/management/{agent_id}/capabilities")
async def update_agent_capabilities(
    agent_id: str,
    capabilities: AgentCapabilities,
):
    """Update agent capabilities in metadata"""
    try:
        success = agent_management_service.update_agent_capabilities(agent_id, capabilities)
        if success:
            return {"message": "Agent capabilities updated successfully"}
        else:
            raise HTTPException(status_code=404, detail="Agent not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
