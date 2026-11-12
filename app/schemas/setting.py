from typing import Optional
from datetime import datetime
from pydantic import BaseModel

class SettingBase(BaseModel):
    key: str
    value: Optional[str] = None
    description: Optional[str] = None

class SettingCreateOrUpdate(BaseModel):
    value: Optional[str] = None
    description: Optional[str] = None

class SettingResponse(SettingBase):
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class BackupConfig(BaseModel):
    custom_drive_path: Optional[str] = None
    auto_backup: bool = True
    company_name: Optional[str] = "Empresa"

