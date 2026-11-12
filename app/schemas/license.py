from typing import Optional
from datetime import date, datetime
from pydantic import BaseModel

class LicenseBase(BaseModel):
    employee_id: int
    license_type: str
    start_date: date
    end_date: date
    days_count: Optional[int] = 1
    reason: Optional[str] = None
    status: Optional[str] = "Aprobada"
    certificate_file: Optional[str] = None
    approved_by: Optional[str] = None

class LicenseCreate(LicenseBase):
    pass

class LicenseUpdate(BaseModel):
    license_type: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    days_count: Optional[int] = None
    reason: Optional[str] = None
    status: Optional[str] = None
    approved_by: Optional[str] = None

class LicenseResponse(LicenseBase):
    id: int
    created_at: datetime
    employee_name: Optional[str] = None
    employee_legajo: Optional[str] = None

    class Config:
        from_attributes = True

