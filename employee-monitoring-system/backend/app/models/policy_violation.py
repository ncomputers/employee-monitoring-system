from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class PolicyViolation(Base):
    __tablename__ = "policy_violations"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=False)
    violation_type = Column(String(50), nullable=False)  # 'application', 'website', 'time', 'keystroke', 'screenshot'
    violation_data = Column(Text)  # JSON data about the violation
    severity = Column(String(20), default="medium")  # 'low', 'medium', 'high', 'critical'
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime(timezone=True))
    resolved_by = Column(Integer, ForeignKey("users.id"))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    agent = relationship("Agent", back_populates="policy_violations")
    policy = relationship("Policy", back_populates="policy_violations")
    resolver = relationship("User", foreign_keys=[resolved_by])
