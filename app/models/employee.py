from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Text
from sqlalchemy.orm import relationship
from app.database import Base

class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    legajo = Column(String(50), unique=True, index=True, nullable=True)
    document_number = Column(String(30), unique=True, index=True, nullable=False) # DNI
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    gender = Column(String(30), nullable=True) # Masculino, Femenino, Otro
    birth_date = Column(Date, nullable=True)
    nationality = Column(String(50), default="Argentina")
    marital_status = Column(String(30), nullable=True)
    
    # Base Operativa y Sector de Salud/Emergencias
    base_operativa = Column(String(100), default="Base Operativa 1", index=True)
    sector = Column(String(50), default="RRHH", index=True) # Choferes, Médicos, Enfermeros, Radioperadores, RRHH, Administración
    
    # Matrícula Profesional / Carnet Habilitante (Crítico para Médicos, Enfermeros y Choferes de ambulancia)
    professional_license_number = Column(String(50), nullable=True) # N° Matrícula o Carnet
    professional_license_category = Column(String(50), nullable=True) # Nac./Prov., Categoría D3 (Emergencias)
    professional_license_expiry = Column(Date, nullable=True) # Fecha de vencimiento

    # Contacto
    phone = Column(String(50), nullable=True)
    personal_email = Column(String(100), nullable=True)
    work_email = Column(String(100), nullable=True)
    address = Column(String(200), nullable=True)
    city = Column(String(100), nullable=True)
    postal_code = Column(String(20), nullable=True)
    
    # Contacto de Emergencia
    emergency_contact_name = Column(String(100), nullable=True)
    emergency_contact_phone = Column(String(50), nullable=True)
    emergency_contact_relationship = Column(String(50), nullable=True)

    # Datos Laborales
    employment_condition = Column(String(30), nullable=True)
    legal_regime = Column(String(10), nullable=True)
    recognized_seniority_date = Column(Date, nullable=True)
    job_title = Column(String(100), nullable=False) # Cargo / Puesto
    department = Column(String(100), nullable=False) # Área / Departamento
    manager = Column(String(100), nullable=True) # Jefe directo / Coordinador de Base
    hire_date = Column(Date, default=date.today) # Fecha de ingreso
    contract_type = Column(String(50), default="Indeterminado") # Indeterminado, Plazo fijo, Pasantía, Eventual
    work_schedule = Column(String(100), default="Guardia 24x48") # Turno / Guardia (ej. 12x36, 24x48, 08 a 17)
    salary = Column(Float, default=0.0)
    bank_name = Column(String(50), nullable=True)
    bank_cbu = Column(String(50), nullable=True)
    health_insurance = Column(String(100), nullable=True) # Obra Social / Prepaga
    status = Column(String(30), default="Activo") # Estado laboral: Activo o Inactivo
    termination_date = Column(Date, nullable=True) # Fecha de egreso si aplica
    
    # Multimedia & Extras
    photo_path = Column(String(255), nullable=True)
    notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relaciones
    licenses = relationship("EmployeeLicense", back_populates="employee", cascade="all, delete-orphan", order_by="desc(EmployeeLicense.start_date)")
    documents = relationship("EmployeeDocument", back_populates="employee", cascade="all, delete-orphan", order_by="desc(EmployeeDocument.created_at)")
    overtimes = relationship("EmployeeOvertime", back_populates="employee", cascade="all, delete-orphan", order_by="desc(EmployeeOvertime.date)")
    events = relationship("EmployeeEvent", back_populates="employee", cascade="all, delete-orphan", order_by="desc(EmployeeEvent.date)")

    @property
    def full_name(self) -> str:
        return f"{self.last_name}, {self.first_name}"


