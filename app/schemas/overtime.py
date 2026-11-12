from typing import Optional
from datetime import date, datetime
from pydantic import BaseModel

class OvertimeBase(BaseModel):
    employee_id: int
    date: date
    period: Optional[str] = None # Auto-computed as YYYY-MM if omitted
    hours_50: Optional[float] = 0.0
    hours_100: Optional[float] = 0.0
    reason: Optional[str] = None
    status: Optional[str] = "Aprobada"
    approved_by: Optional[str] = None

class OvertimeCreate(OvertimeBase):
    pass

class OvertimeUpdate(BaseModel):
    date: Optional[date] = None
    hours_50: Optional[float] = None
    hours_100: Optional[float] = None
    reason: Optional[str] = None
    status: Optional[str] = None
    approved_by: Optional[str] = None

class OvertimeResponse(OvertimeBase):
    id: int
    total_hours: float
    created_at: datetime
    employee_name: Optional[str] = None
    employee_legajo: Optional[str] = None

    class Config:
        from_attributes = True

