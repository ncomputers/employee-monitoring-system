from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
import sys
from app.api import auth, agents, policies, monitoring, agent_policies, dashboard
from app.core.database import engine, Base
from app.core.config import settings

# Import models to ensure they are registered with SQLAlchemy
from app.models.agent import Agent
from app.models.policy import Policy
from app.models.monitoring_data import MonitoringData
from app.models.agent_group import AgentGroup
from app.models.policy_violation import PolicyViolation
from app.models.policy_history import PolicyHistory
from app.models.policy_template import PolicyTemplate
from app.models.policy_compliance import PolicyCompliance
from app.models.user import User

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Employee Monitoring System",
    description="A comprehensive employee monitoring solution",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(agents.router, prefix="/api/agents", tags=["agents"])
app.include_router(policies.router, prefix="/api/policies", tags=["policies"])
app.include_router(agent_policies.router, prefix="/api", tags=["agent-policies"])
app.include_router(monitoring.router, prefix="/api/monitoring", tags=["monitoring"])
app.include_router(dashboard.router, prefix="/api/dashboard", tags=["dashboard"])

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove disconnected clients
                self.active_connections.remove(connection)

manager = ConnectionManager()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await handle_websocket_message(websocket, data)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

async def handle_websocket_message(websocket: WebSocket, data: str):
    """Handle incoming WebSocket messages from agents"""
    try:
        import json
        message = json.loads(data)
        message_type = message.get("type")
        
        if message_type == "agent_heartbeat":
            await handle_agent_heartbeat(websocket, message)
        elif message_type == "monitoring_data":
            await handle_monitoring_data(websocket, message)
        else:
            # Echo back unknown messages
            await manager.send_personal_message(f"Echo: {data}", websocket)
    except json.JSONDecodeError:
        await manager.send_personal_message(f"Echo: {data}", websocket)
    except Exception as e:
        print(f"Error handling WebSocket message: {e}")

async def handle_agent_heartbeat(websocket: WebSocket, message: dict):
    """Handle agent heartbeat messages"""
    try:
        agent_id = message.get("agent_id")
        if agent_id:
            # Update agent heartbeat in database
            from app.core.database import SessionLocal
            from app.models.agent import Agent
            from datetime import datetime, timezone
            
            db = SessionLocal()
            try:
                agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()
                if agent:
                    agent.last_heartbeat = datetime.now(timezone.utc)
                    agent.is_active = True
                    db.commit()
            finally:
                db.close()
        
        # Send acknowledgment
        response = {
            "type": "heartbeat_ack",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "received"
        }
        await manager.send_personal_message(json.dumps(response), websocket)
    except Exception as e:
        print(f"Error handling agent heartbeat: {e}")

async def handle_monitoring_data(websocket: WebSocket, message: dict):
    """Handle monitoring data from agents"""
    try:
        agent_id = message.get("agent_id")
        data = message.get("data", [])
        
        if agent_id and data:
            # Store monitoring data in database
            from app.core.database import SessionLocal
            from app.models.agent import Agent
            from app.models.monitoring_data import MonitoringData
            from datetime import datetime, timezone
            
            db = SessionLocal()
            try:
                agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()
                if agent:
                    for item in data:
                        monitoring_data = MonitoringData(
                            agent_id=agent.id,
                            data_type=item.get("data_type", "unknown"),
                            data=item.get("data", {}),
                            timestamp=datetime.fromisoformat(item.get("timestamp", datetime.now(timezone.utc).isoformat()))
                        )
                        db.add(monitoring_data)
                    db.commit()
            finally:
                db.close()
        
        # Send acknowledgment
        response = {
            "type": "data_ack",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "received",
            "count": len(data)
        }
        await manager.send_personal_message(json.dumps(response), websocket)
    except Exception as e:
        print(f"Error handling monitoring data: {e}")

@app.get("/")
async def root():
    return {"message": "Employee Monitoring System API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Authentication removed for development

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
