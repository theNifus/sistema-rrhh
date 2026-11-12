from typing import Optional, List, Literal
from datetime import date, datetime
from pydantic import BaseModel, field_validator
from app.identity import normalize_dni

EmploymentCondition = Literal['PLANTA_PERMANENTE', 'BECADO', 'BECA_IRAB', 'ART_48']
LegalRegime = Literal['10430', '10471']


class IdentityInput(BaseModel):
    @field_validator('status', mode='before', check_fields=False)
    @classmethod
    def validate_work_status(cls, value):
        if value not in ('Activo', 'Inactivo'):
            raise ValueError('El estado laboral debe ser Activo o Inactivo')
        return value

    @field_validator('document_number', mode='before', check_fields=False)
    @classmethod
    def validate_dni(cls, value):
        return normalize_dni(value)

    @field_validator('legajo', mode='before', check_fields=False)
    @classmethod
    def optional_legajo(cls, value):
        return value.strip() or None if isinstance(value, str) else value

    @field_validator('first_name', 'last_name', 'job_title', 'department', mode='before', check_fields=False)
    @classmethod
    def required_text(cls, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError('Este dato es obligatorio')
        return value.strip()

class EmployeeBase(BaseModel):
    legajo: Optional[str] = None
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
    employment_condition: Optional[EmploymentCondition] = None
    legal_regime: Optional[LegalRegime] = None
    recognized_seniority_date: Optional[date] = None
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

class EmployeeCreate(EmployeeBase, IdentityInput):
    pass

class EmployeeUpdate(IdentityInput):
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
    employment_condition: Optional[EmploymentCondition] = None
    legal_regime: Optional[LegalRegime] = None
    recognized_seniority_date: Optional[date] = None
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
    legajo: Optional[str] = None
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


