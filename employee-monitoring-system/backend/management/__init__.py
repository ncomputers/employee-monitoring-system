"""
Employee Monitoring System Management Module

This module provides management functionality for the Employee Monitoring System,
including service management, agent generation, deployment, and monitoring.
"""

from .service_manager import ServiceManager
from .agent_manager import AgentManager
from .deployment_manager import DeploymentManager
from .system_monitor import SystemMonitor

__all__ = [
    'ServiceManager',
    'AgentManager', 
    'DeploymentManager',
    'SystemMonitor'
]
