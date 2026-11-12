from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class EmployeeOvertime(Base):
    __tablename__ = "employee_overtimes"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    date = Column(Date, nullable=False)
    period = Column(String(7), nullable=False, index=True) # YYYY-MM
    hours_50 = Column(Float, default=0.0) # Horas al 50%
    hours_100 = Column(Float, default=0.0) # Horas al 100% / feriados / nocturnas
    reason = Column(Text, nullable=True) # Tarea / Motivo
    status = Column(String(30), default="Aprobada") # Pendiente, Aprobada, Liquidada, Rechazada
    approved_by = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee", back_populates="overtimes")

    @property
    def total_hours(self) -> float:
        return (self.hours_50 or 0.0) + (self.hours_100 or 0.0)

