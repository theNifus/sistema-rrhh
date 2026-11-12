from typing import Optional, Literal
from datetime import datetime
from pydantic import BaseModel, field_validator
from app.permissions import SECTORS

Role = Literal["admin", "rrhh", "administracion", "medicos", "enfermeros", "choferes", "radioperadores", "viewer", "operator", "user"]
PermissionMap = dict[str, Literal["oculto", "lectura", "editar"]]

class PermissionFields(BaseModel):
    sector_permissions: Optional[PermissionMap] = None

    @field_validator("sector_permissions")
    @classmethod
    def valid_sectors(cls, value):
        if value is not None and any(not key.strip() or key != key.strip() or len(key) > 100 for key in value):
            raise ValueError("Sector desconocido")
        return value


class UserBase(PermissionFields):
    username: str
    full_name: str
    email: Optional[str] = None
    role: Role = "rrhh"  # admin, rrhh, administracion, medicos, enfermeros, choferes, radioperadores, viewer
    sector: Optional[str] = "RRHH"
    base_operativa: Optional[str] = "Todas"
    is_active: bool = True

class UserCreate(UserBase):
    password: str

class UserUpdate(PermissionFields):
    full_name: Optional[str] = None
    email: Optional[str] = None
    role: Optional[Role] = None
    sector: Optional[str] = None
    base_operativa: Optional[str] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None

class UserResponse(UserBase):
    id: int
    created_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class LoginRequest(BaseModel):
    username: str
    password: str

