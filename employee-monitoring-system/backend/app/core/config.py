from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from typing import Optional
import os

class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite:///./monitoring.db"
    
    # Development Mode
    development_mode: bool = False
    disable_auth: bool = False
    
    # JWT
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # API
    api_v1_str: str = "/api/v1"
    project_name: str = "Employee Monitoring System"
    
    # WebSocket
    websocket_url: str = "ws://localhost:8000/ws"
    
    # Agent
    agent_heartbeat_interval: int = 30  # seconds
    agent_data_sync_interval: int = 60  # seconds
    
    model_config = ConfigDict(env_file=".env")

settings = Settings()
