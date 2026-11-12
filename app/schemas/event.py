from typing import Optional
from datetime import date, datetime
from pydantic import BaseModel

class EventBase(BaseModel):
    employee_id: int
    event_type: str
    title: str
    description: Optional[str] = None
    date: date
    attachment_path: Optional[str] = None
    registered_by: Optional[str] = None

class EventCreate(EventBase):
    pass

class EventResponse(EventBase):
    id: int
    created_at: datetime
    employee_name: Optional[str] = None
    employee_legajo: Optional[str] = None

    class Config:
        from_attributes = True

