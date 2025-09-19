from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, ForeignKey, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class MonitoringData(Base):
    __tablename__ = "monitoring_data"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id"))
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    app_name = Column(String)  # Application name
    window_title = Column(String)  # Window title
    category = Column(String)  # Application category (productivity, entertainment, etc.)
    time_spent = Column(Float, default=0.0)  # Time spent in seconds
    keystrokes = Column(Integer, default=0)  # Number of keystrokes
    mouse_clicks = Column(Integer, default=0)  # Number of mouse clicks
    screenshot_path = Column(String)  # Path to screenshot file
    data_type = Column(String, nullable=False)  # 'application', 'website', 'keystroke', 'screenshot'
    data = Column(JSON)  # Additional flexible data storage
    
    # Relationships
    agent = relationship("Agent", back_populates="monitoring_data")
