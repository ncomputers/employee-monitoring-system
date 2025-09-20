from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Agent(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    computer_name = Column(String, nullable=False)
    ip_address = Column(String)
    mac_address = Column(String)
    os_version = Column(String)
    version = Column(String, default="1.0.0")
    capabilities = Column(JSON)  # Store agent capabilities as JSON
    is_active = Column(Boolean, default=True)
    last_heartbeat = Column(DateTime(timezone=True))
    policy_id = Column(Integer, ForeignKey("policies.id"))
    group_id = Column(Integer, ForeignKey("agent_groups.id"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    policy = relationship("Policy", back_populates="agents")
    group = relationship("AgentGroup", back_populates="agents")
    monitoring_data = relationship("MonitoringData", back_populates="agent")
    policy_violations = relationship("PolicyViolation", back_populates="agent")
    policy_compliance = relationship("PolicyCompliance", back_populates="agent")
