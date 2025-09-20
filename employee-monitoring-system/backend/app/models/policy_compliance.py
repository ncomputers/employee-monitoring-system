from sqlalchemy import Column, Integer, String, DateTime, Text, Float, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class PolicyCompliance(Base):
    __tablename__ = "policy_compliance"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=False)
    compliance_score = Column(Float, default=100.0)  # 0-100 compliance score
    last_check = Column(DateTime(timezone=True), server_default=func.now())
    violations_count = Column(Integer, default=0)
    last_violation = Column(DateTime(timezone=True))
    status = Column(String(20), default="compliant")  # 'compliant', 'warning', 'violation', 'critical'
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    agent = relationship("Agent", back_populates="policy_compliance")
    policy = relationship("Policy", back_populates="policy_compliance")
