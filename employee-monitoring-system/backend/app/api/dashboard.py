from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime, timedelta, timezone
from app.core.database import get_db
from app.models.agent import Agent
from app.models.policy import Policy
from app.models.monitoring_data import MonitoringData
from app.models.policy_compliance import PolicyCompliance
# Authentication removed for development

router = APIRouter()

@router.get("/overview")
async def get_dashboard_overview(db: Session = Depends(get_db)):
    """Get dashboard overview data"""
    try:
        # Get total agents
        total_agents = db.query(Agent).count()
        active_agents = db.query(Agent).filter(Agent.is_active == True).count()
        
        # Get agents with recent heartbeats (last 5 minutes)
        recent_time = datetime.now(timezone.utc) - timedelta(minutes=5)
        online_agents = db.query(Agent).filter(
            Agent.last_heartbeat >= recent_time
        ).count()
        
        # Get total policies
        total_policies = db.query(Policy).count()
        active_policies = db.query(Policy).filter(Policy.is_active == True).count()
        
        # Get recent monitoring data (last 24 hours)
        monitoring_start = datetime.now(timezone.utc) - timedelta(hours=24)
        recent_data_count = db.query(MonitoringData).filter(
            MonitoringData.timestamp >= monitoring_start
        ).count()
        
        # Get compliance statistics
        compliance_stats = db.query(PolicyCompliance).all()
        compliant_agents = len([c for c in compliance_stats if c.status == 'compliant'])
        non_compliant_agents = len([c for c in compliance_stats if c.status != 'compliant'])
        
        # Get top applications (last 24 hours)
        app_data = db.query(MonitoringData).filter(
            MonitoringData.data_type == 'application',
            MonitoringData.timestamp >= monitoring_start
        ).all()
        
        app_usage = {}
        for item in app_data:
            app_name = item.data.get('name', 'Unknown')
            app_usage[app_name] = app_usage.get(app_name, 0) + 1
        
        top_applications = sorted(app_usage.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Get top websites (last 24 hours)
        website_data = db.query(MonitoringData).filter(
            MonitoringData.data_type == 'website',
            MonitoringData.timestamp >= monitoring_start
        ).all()
        
        website_usage = {}
        for item in website_data:
            domain = item.data.get('domain', 'Unknown')
            website_usage[domain] = website_usage.get(domain, 0) + 1
        
        top_websites = sorted(website_usage.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            "summary": {
                "total_agents": total_agents,
                "active_agents": active_agents,
                "online_agents": online_agents,
                "total_policies": total_policies,
                "active_policies": active_policies,
                "recent_data_count": recent_data_count,
                "compliant_agents": compliant_agents,
                "non_compliant_agents": non_compliant_agents
            },
            "top_applications": [
                {"name": name, "usage_count": count}
                for name, count in top_applications
            ],
            "top_websites": [
                {"domain": domain, "visit_count": count}
                for domain, count in top_websites
            ],
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating dashboard overview: {str(e)}")

@router.get("/agents")
async def get_dashboard_agents(db: Session = Depends(get_db)):
    """Get agent list for dashboard"""
    try:
        agents = db.query(Agent).all()
        
        agent_list = []
        for agent in agents:
            # Calculate online status
            is_online = False
            if agent.last_heartbeat:
                time_diff = datetime.now(timezone.utc) - agent.last_heartbeat
                is_online = time_diff.total_seconds() < 300  # 5 minutes
            
            # Get policy name
            policy_name = None
            if agent.policy_id:
                policy = db.query(Policy).filter(Policy.id == agent.policy_id).first()
                if policy:
                    policy_name = policy.name
            
            # Get recent activity count (last 24 hours)
            recent_time = datetime.now(timezone.utc) - timedelta(hours=24)
            recent_activity = db.query(MonitoringData).filter(
                MonitoringData.agent_id == agent.id,
                MonitoringData.timestamp >= recent_time
            ).count()
            
            agent_list.append({
                "id": agent.id,
                "agent_id": agent.agent_id,
                "name": agent.name,
                "computer_name": agent.computer_name,
                "ip_address": agent.ip_address,
                "os_version": agent.os_version,
                "is_active": agent.is_active,
                "is_online": is_online,
                "status": "online" if is_online else "offline",
                "last_heartbeat": agent.last_heartbeat.isoformat() if agent.last_heartbeat else None,
                "policy_id": agent.policy_id,
                "policy_name": policy_name,
                "recent_activity": recent_activity,
                "created_at": agent.created_at.isoformat() if agent.created_at else None
            })
        
        # Sort by online status and last heartbeat
        agent_list.sort(key=lambda x: (x['is_online'], x['last_heartbeat'] or ''), reverse=True)
        
        return {
            "agents": agent_list,
            "total_count": len(agent_list),
            "online_count": len([a for a in agent_list if a['is_online']]),
            "offline_count": len([a for a in agent_list if not a['is_online']])
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting agent list: {str(e)}")

@router.get("/monitoring")
async def get_dashboard_monitoring(db: Session = Depends(get_db)):
    """Get monitoring summary for dashboard"""
    try:
        # Get monitoring data for last 24 hours
        monitoring_start = datetime.now(timezone.utc) - timedelta(hours=24)
        
        # Count by data type
        data_types = ['application', 'website', 'keystroke', 'screenshot', 'file', 'mouse']
        monitoring_stats = {}
        
        for data_type in data_types:
            count = db.query(MonitoringData).filter(
                MonitoringData.data_type == data_type,
                MonitoringData.timestamp >= monitoring_start
            ).count()
            monitoring_stats[data_type] = count
        
        # Get hourly breakdown for last 24 hours
        hourly_data = []
        for hour in range(24):
            hour_start = datetime.now(timezone.utc) - timedelta(hours=hour+1)
            hour_end = datetime.now(timezone.utc) - timedelta(hours=hour)
            
            hour_count = db.query(MonitoringData).filter(
                MonitoringData.timestamp >= hour_start,
                MonitoringData.timestamp < hour_end
            ).count()
            
            hourly_data.append({
                "hour": hour_start.strftime("%H:00"),
                "count": hour_count
            })
        
        hourly_data.reverse()  # Show oldest to newest
        
        # Get top active agents
        agent_activity = {}
        agents = db.query(Agent).all()
        for agent in agents:
            count = db.query(MonitoringData).filter(
                MonitoringData.agent_id == agent.id,
                MonitoringData.timestamp >= monitoring_start
            ).count()
            agent_activity[agent.name] = count
        
        top_active_agents = sorted(agent_activity.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            "period": "24_hours",
            "monitoring_stats": monitoring_stats,
            "total_events": sum(monitoring_stats.values()),
            "hourly_breakdown": hourly_data,
            "top_active_agents": [
                {"agent_name": name, "event_count": count}
                for name, count in top_active_agents
            ],
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting monitoring summary: {str(e)}")

@router.get("/policies")
async def get_dashboard_policies(db: Session = Depends(get_db)):
    """Get policy summary for dashboard"""
    try:
        policies = db.query(Policy).all()
        
        policy_list = []
        for policy in policies:
            # Count agents assigned to this policy
            assigned_agents = db.query(Agent).filter(Agent.policy_id == policy.id).count()
            
            # Get compliance statistics
            compliance_records = db.query(PolicyCompliance).filter(
                PolicyCompliance.policy_id == policy.id
            ).all()
            
            compliant_count = len([c for c in compliance_records if c.status == 'compliant'])
            violation_count = len([c for c in compliance_records if c.status != 'compliant'])
            
            policy_list.append({
                "id": policy.id,
                "name": policy.name,
                "description": policy.description,
                "monitoring_level": policy.monitoring_level,
                "is_active": policy.is_active,
                "assigned_agents": assigned_agents,
                "compliant_agents": compliant_count,
                "violation_count": violation_count,
                "compliance_rate": (compliant_count / assigned_agents * 100) if assigned_agents > 0 else 0,
                "created_at": policy.created_at.isoformat() if policy.created_at else None
            })
        
        # Sort by compliance rate
        policy_list.sort(key=lambda x: x['compliance_rate'], reverse=True)
        
        return {
            "policies": policy_list,
            "total_policies": len(policy_list),
            "active_policies": len([p for p in policy_list if p['is_active']]),
            "total_assigned_agents": sum(p['assigned_agents'] for p in policy_list),
            "overall_compliance_rate": (
                sum(p['compliant_agents'] for p in policy_list) / 
                sum(p['assigned_agents'] for p in policy_list) * 100
            ) if sum(p['assigned_agents'] for p in policy_list) > 0 else 0
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting policy summary: {str(e)}")

@router.get("/realtime")
async def get_dashboard_realtime(db: Session = Depends(get_db)):
    """Get real-time dashboard updates"""
    try:
        # Get recent activity (last 5 minutes)
        recent_time = datetime.now(timezone.utc) - timedelta(minutes=5)
        recent_data = db.query(MonitoringData).filter(
            MonitoringData.timestamp >= recent_time
        ).order_by(MonitoringData.timestamp.desc()).limit(50).all()
        
        # Process recent activity
        recent_activities = []
        for item in recent_data:
            # Get agent name
            agent = db.query(Agent).filter(Agent.id == item.agent_id).first()
            agent_name = agent.name if agent else f"Agent {item.agent_id}"
            
            # Create activity summary
            activity_summary = f"{item.data_type.title()} activity"
            if item.data_type == 'application' and 'name' in item.data:
                activity_summary = f"Using {item.data['name']}"
            elif item.data_type == 'website' and 'url' in item.data:
                activity_summary = f"Visited {item.data['url']}"
            elif item.data_type == 'file' and 'file_name' in item.data:
                activity_summary = f"Accessed {item.data['file_name']}"
            
            recent_activities.append({
                "id": item.id,
                "agent_id": item.agent_id,
                "agent_name": agent_name,
                "type": item.data_type,
                "summary": activity_summary,
                "timestamp": item.timestamp.isoformat(),
                "data": item.data
            })
        
        # Get online agents
        online_agents = db.query(Agent).filter(
            Agent.last_heartbeat >= recent_time
        ).count()
        
        # Get recent policy violations
        recent_violations = db.query(PolicyCompliance).filter(
            PolicyCompliance.last_violation >= recent_time
        ).count()
        
        return {
            "period": "5_minutes",
            "online_agents": online_agents,
            "recent_activities": recent_activities,
            "recent_violations": recent_violations,
            "activity_count": len(recent_activities),
            "last_updated": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting real-time updates: {str(e)}")

