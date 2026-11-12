from datetime import datetime
from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class EmployeeEvent(Base):
    __tablename__ = "employee_events"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    event_type = Column(String(50), nullable=False) # Sanción, Felicitación, EPP, Capacitación, etc.
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    date = Column(Date, nullable=False)
    attachment_path = Column(String(255), nullable=True)
    registered_by = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee", back_populates="events")

