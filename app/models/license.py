from datetime import datetime
from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class EmployeeLicense(Base):
    __tablename__ = "employee_licenses"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"), nullable=False)
    license_type = Column(String(50), nullable=False) # Vacaciones, Médica, Estudio, etc.
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    days_count = Column(Integer, default=1)
    reason = Column(Text, nullable=True) # Diagnóstico, Materia de examen, etc.
    status = Column(String(30), default="Aprobada") # Aprobada, Pendiente, Rechazada
    certificate_file = Column(String(255), nullable=True) # Path to attached certificate
    approved_by = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee", back_populates="licenses")

