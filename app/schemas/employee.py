from typing import Optional, List
from datetime import date, datetime
from pydantic import BaseModel

class EmployeeBase(BaseModel):
    legajo: str
    document_number: str
    first_name: str
    last_name: str
    gender: Optional[str] = "Masculino"
    birth_date: Optional[date] = None
    nationality: Optional[str] = "Argentina"
    marital_status: Optional[str] = "Soltero/a"
    
    # Base Operativa y Sector
    base_operativa: Optional[str] = "Base Operativa 1"
    sector: Optional[str] = "RRHH" # Choferes, Médicos, Enfermeros, Radioperadores, RRHH, Administración
    
    # Habilitación / Matrícula profesional
    professional_license_number: Optional[str] = None
    professional_license_category: Optional[str] = None
    professional_license_expiry: Optional[date] = None

    # Contacto
    phone: Optional[str] = None
    personal_email: Optional[str] = None
    work_email: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    postal_code: Optional[str] = None
    
    # Emergencia
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    emergency_contact_relationship: Optional[str] = None

    # Laboral
    job_title: str
    department: str
    manager: Optional[str] = None
    hire_date: Optional[date] = None
    contract_type: Optional[str] = "Indeterminado"
    work_schedule: Optional[str] = "Guardia 24x48"
    salary: Optional[float] = 0.0
    bank_name: Optional[str] = None
    bank_cbu: Optional[str] = None
    health_insurance: Optional[str] = None
    status: Optional[str] = "Activo"
    termination_date: Optional[date] = None
    notes: Optional[str] = None
    photo_path: Optional[str] = None

class EmployeeCreate(EmployeeBase):
    pass

class EmployeeUpdate(BaseModel):
    legajo: Optional[str] = None
    document_number: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    gender: Optional[str] = None
    birth_date: Optional[date] = None
    nationality: Optional[str] = None
    marital_status: Optional[str] = None
    
    base_operativa: Optional[str] = None
    sector: Optional[str] = None
    professional_license_number: Optional[str] = None
    professional_license_category: Optional[str] = None
    professional_license_expiry: Optional[date] = None

    phone: Optional[str] = None
    personal_email: Optional[str] = None
    work_email: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    postal_code: Optional[str] = None
    
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    emergency_contact_relationship: Optional[str] = None

    job_title: Optional[str] = None
    department: Optional[str] = None
    manager: Optional[str] = None
    hire_date: Optional[date] = None
    contract_type: Optional[str] = None
    work_schedule: Optional[str] = None
    salary: Optional[float] = None
    bank_name: Optional[str] = None
    bank_cbu: Optional[str] = None
    health_insurance: Optional[str] = None
    status: Optional[str] = None
    termination_date: Optional[date] = None
    notes: Optional[str] = None
    photo_path: Optional[str] = None

class EmployeeSummary(BaseModel):
    id: int
    legajo: str
    document_number: str
    first_name: str
    last_name: str
    job_title: str
    department: str
    base_operativa: Optional[str] = None
    sector: Optional[str] = None
    status: str
    phone: Optional[str] = None
    work_email: Optional[str] = None
    hire_date: Optional[date] = None
    photo_path: Optional[str] = None

    class Config:
        from_attributes = True

class EmployeeResponse(EmployeeBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
