from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class PolicyHistory(Base):
    __tablename__ = "policy_history"

    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, ForeignKey("policies.id"), nullable=False)
    changed_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    change_type = Column(String(20), nullable=False)  # 'created', 'updated', 'deleted', 'assigned', 'unassigned'
    old_values = Column(Text)  # JSON of old values
    new_values = Column(Text)  # JSON of new values
    change_reason = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    policy = relationship("Policy", back_populates="policy_history")
    user = relationship("User", foreign_keys=[changed_by])
