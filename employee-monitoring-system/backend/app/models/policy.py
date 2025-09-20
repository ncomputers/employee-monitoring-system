from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Policy(Base):
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    monitoring_level = Column(String, default="standard")  # basic, standard, strict
    screenshot_interval = Column(Integer, default=300)  # seconds between screenshots
    data_retention_days = Column(Integer, default=30)  # days to keep data
    settings = Column(JSON, default=dict)  # flexible settings storage
    is_active = Column(Boolean, default=True)
    
    # Policy settings
    track_applications = Column(Boolean, default=True)
    track_websites = Column(Boolean, default=True)
    track_keystrokes = Column(Boolean, default=False)
    track_screenshots = Column(Boolean, default=False)
    track_file_access = Column(Boolean, default=False)
    
    # Allowed/blocked applications and websites
    allowed_applications = Column(JSON, default=list)
    blocked_applications = Column(JSON, default=list)
    allowed_websites = Column(JSON, default=list)
    blocked_websites = Column(JSON, default=list)
    
    # Time restrictions
    work_hours_start = Column(String, default="09:00")
    work_hours_end = Column(String, default="17:00")
    work_days = Column(JSON, default=[1, 2, 3, 4, 5])  # Monday to Friday
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    agents = relationship("Agent", back_populates="policy")
    agent_groups = relationship("AgentGroup", back_populates="policy")
    policy_violations = relationship("PolicyViolation", back_populates="policy")
    policy_history = relationship("PolicyHistory", back_populates="policy")
    policy_compliance = relationship("PolicyCompliance", back_populates="policy")
