from typing import Optional
from datetime import date, datetime
from pydantic import BaseModel

class DocumentBase(BaseModel):
    employee_id: int
    category: str
    title: str
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None

class DocumentResponse(DocumentBase):
    id: int
    file_path: str
    file_name: str
    file_size: int
    mime_type: Optional[str] = None
    created_at: datetime
    is_expired: Optional[bool] = False
    days_to_expire: Optional[int] = None

    class Config:
        from_attributes = True

