#!/usr/bin/env python3
"""
WebSocket Server for Employee Monitoring System

This server handles real-time communication with monitoring agents,
including heartbeat messages, monitoring data, and command distribution.
"""

import asyncio
import json
import logging
import signal
import sys
from datetime import datetime, timezone
from typing import Dict, List, Set
import websockets
from websockets.server import WebSocketServerProtocol

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class WebSocketManager:
    """Manages WebSocket connections and message handling"""
    
    def __init__(self):
        self.connections: Dict[str, WebSocketServerProtocol] = {}
        self.agent_connections: Dict[str, str] = {}  # agent_id -> connection_id
        self.running = True
    
    async def register_connection(self, websocket: WebSocketServerProtocol, path: str):
        """Register a new WebSocket connection"""
        connection_id = f"{websocket.remote_address[0]}:{websocket.remote_address[1]}"
        self.connections[connection_id] = websocket
        
        logger.info(f"New connection registered: {connection_id}")
        
        try:
            async for message in websocket:
                await self.handle_message(websocket, message, connection_id)
        except websockets.exceptions.ConnectionClosed:
            logger.info(f"Connection closed: {connection_id}")
        except Exception as e:
            logger.error(f"Error handling connection {connection_id}: {e}")
        finally:
            await self.unregister_connection(connection_id)
    
    async def unregister_connection(self, connection_id: str):
        """Unregister a WebSocket connection"""
        if connection_id in self.connections:
            del self.connections[connection_id]
            
            # Remove from agent connections if present
            agent_id = None
            for aid, cid in self.agent_connections.items():
                if cid == connection_id:
                    agent_id = aid
                    break
            
            if agent_id:
                del self.agent_connections[agent_id]
                logger.info(f"Agent {agent_id} disconnected")
    
    async def handle_message(self, websocket: WebSocketServerProtocol, message: str, connection_id: str):
        """Handle incoming WebSocket message"""
        try:
            data = json.loads(message)
            message_type = data.get("type")
            
            if message_type == "agent_heartbeat":
                await self.handle_agent_heartbeat(websocket, data, connection_id)
            elif message_type == "monitoring_data":
                await self.handle_monitoring_data(websocket, data, connection_id)
            elif message_type == "agent_register":
                await self.handle_agent_register(websocket, data, connection_id)
            elif message_type == "agent_command_response":
                await self.handle_command_response(websocket, data, connection_id)
            else:
                logger.warning(f"Unknown message type: {message_type}")
                await self.send_response(websocket, {
                    "type": "error",
                    "message": f"Unknown message type: {message_type}",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                })
        
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON message from {connection_id}: {e}")
            await self.send_response(websocket, {
                "type": "error",
                "message": "Invalid JSON format",
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
        except Exception as e:
            logger.error(f"Error handling message from {connection_id}: {e}")
    
    async def handle_agent_register(self, websocket: WebSocketServerProtocol, data: dict, connection_id: str):
        """Handle agent registration"""
        agent_id = data.get("agent_id")
        if not agent_id:
            await self.send_response(websocket, {
                "type": "error",
                "message": "Missing agent_id",
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
            return
        
        # Register agent
        self.agent_connections[agent_id] = connection_id
        
        logger.info(f"Agent registered: {agent_id} ({connection_id})")
        
        await self.send_response(websocket, {
            "type": "registration_ack",
            "agent_id": agent_id,
            "status": "registered",
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
    
    async def handle_agent_heartbeat(self, websocket: WebSocketServerProtocol, data: dict, connection_id: str):
        """Handle agent heartbeat"""
        agent_id = data.get("agent_id")
        if not agent_id:
            return
        
        logger.debug(f"Heartbeat from agent {agent_id}")
        
        # Update agent status in database
        await self.update_agent_status(agent_id, True)
        
        await self.send_response(websocket, {
            "type": "heartbeat_ack",
            "agent_id": agent_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "received"
        })
    
    async def handle_monitoring_data(self, websocket: WebSocketServerProtocol, data: dict, connection_id: str):
        """Handle monitoring data from agent"""
        agent_id = data.get("agent_id")
        monitoring_data = data.get("data", [])
        
        if not agent_id or not monitoring_data:
            return
        
        logger.info(f"Received monitoring data from agent {agent_id}: {len(monitoring_data)} records")
        
        # Store monitoring data in database
        await self.store_monitoring_data(agent_id, monitoring_data)
        
        await self.send_response(websocket, {
            "type": "data_ack",
            "agent_id": agent_id,
            "count": len(monitoring_data),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "received"
        })
    
    async def handle_command_response(self, websocket: WebSocketServerProtocol, data: dict, connection_id: str):
        """Handle command response from agent"""
        agent_id = data.get("agent_id")
        command_id = data.get("command_id")
        result = data.get("result")
        
        logger.info(f"Command response from agent {agent_id}: {command_id} - {result}")
        
        # Store command response in database
        await self.store_command_response(agent_id, command_id, result)
    
    async def send_response(self, websocket: WebSocketServerProtocol, response: dict):
        """Send response to WebSocket client"""
        try:
            await websocket.send(json.dumps(response))
        except Exception as e:
            logger.error(f"Failed to send response: {e}")
    
    async def broadcast_to_agents(self, message: dict):
        """Broadcast message to all connected agents"""
        for agent_id, connection_id in self.agent_connections.items():
            if connection_id in self.connections:
                try:
                    await self.connections[connection_id].send(json.dumps(message))
                except Exception as e:
                    logger.error(f"Failed to send message to agent {agent_id}: {e}")
    
    async def send_command_to_agent(self, agent_id: str, command: dict):
        """Send command to specific agent"""
        if agent_id in self.agent_connections:
            connection_id = self.agent_connections[agent_id]
            if connection_id in self.connections:
                try:
                    await self.connections[connection_id].send(json.dumps(command))
                    return True
                except Exception as e:
                    logger.error(f"Failed to send command to agent {agent_id}: {e}")
        return False
    
    async def update_agent_status(self, agent_id: str, is_active: bool):
        """Update agent status in database"""
        try:
            # Import here to avoid circular imports
            from app.core.database import SessionLocal
            from app.models.agent import Agent
            
            db = SessionLocal()
            try:
                agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()
                if agent:
                    agent.is_active = is_active
                    agent.last_heartbeat = datetime.now(timezone.utc)
                    db.commit()
            finally:
                db.close()
        except Exception as e:
            logger.error(f"Failed to update agent status: {e}")
    
    async def store_monitoring_data(self, agent_id: str, data: List[dict]):
        """Store monitoring data in database"""
        try:
            from app.core.database import SessionLocal
            from app.models.agent import Agent
            from app.models.monitoring_data import MonitoringData
            
            db = SessionLocal()
            try:
                agent = db.query(Agent).filter(Agent.agent_id == agent_id).first()
                if agent:
                    for item in data:
                        monitoring_data = MonitoringData(
                            agent_id=agent.id,
                            data_type=item.get("data_type", "unknown"),
                            data=item.get("data", {}),
                            timestamp=datetime.fromisoformat(
                                item.get("timestamp", datetime.now(timezone.utc).isoformat())
                            )
                        )
                        db.add(monitoring_data)
                    db.commit()
            finally:
                db.close()
        except Exception as e:
            logger.error(f"Failed to store monitoring data: {e}")
    
    async def store_command_response(self, agent_id: str, command_id: str, result: dict):
        """Store command response in database"""
        try:
            # This would store command responses in a command_responses table
            # For now, just log it
            logger.info(f"Command {command_id} response from {agent_id}: {result}")
        except Exception as e:
            logger.error(f"Failed to store command response: {e}")
    
    def get_connection_stats(self) -> dict:
        """Get connection statistics"""
        return {
            "total_connections": len(self.connections),
            "agent_connections": len(self.agent_connections),
            "agents": list(self.agent_connections.keys())
        }


# Global WebSocket manager
manager = WebSocketManager()

async def websocket_handler(websocket: WebSocketServerProtocol, path: str):
    """WebSocket connection handler"""
    await manager.register_connection(websocket, path)

async def health_check():
    """Periodic health check for agents"""
    while manager.running:
        try:
            # Check for inactive agents
            current_time = datetime.now(timezone.utc)
            inactive_agents = []
            
            for agent_id in manager.agent_connections:
                # This would check last heartbeat time from database
                # For now, just log the check
                logger.debug(f"Health check for agent {agent_id}")
            
            await asyncio.sleep(60)  # Check every minute
        except Exception as e:
            logger.error(f"Health check error: {e}")
            await asyncio.sleep(30)

async def main():
    """Main server function"""
    logger.info("Starting WebSocket server...")
    
    # Start health check task
    health_task = asyncio.create_task(health_check())
    
    try:
        # Start WebSocket server
        server = await websockets.serve(
            websocket_handler,
            "localhost",
            8001,
            ping_interval=30,
            ping_timeout=10
        )
        
        logger.info("WebSocket server started on ws://localhost:8001")
        
        # Keep server running
        await server.wait_closed()
    
    except Exception as e:
        logger.error(f"WebSocket server error: {e}")
    finally:
        manager.running = False
        health_task.cancel()

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    logger.info("Received shutdown signal, stopping server...")
    manager.running = False
    sys.exit(0)

if __name__ == "__main__":
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Run the server
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}")
        sys.exit(1)
