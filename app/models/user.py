from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(30), default="operator")  
    # Roles soportados:
    # "admin" (Administrador total)
    # "rrhh" (Sector RRHH)
    # "administracion" (Administración general)
    # "medicos" (Sector Médico)
    # "enfermeros" (Sector Enfermería)
    # "choferes" (Sector Choferes / Móviles)
    # "radioperadores" (Sector Radioperadores / Despacho)
    # "viewer" (Solo Consulta)

    sector = Column(String(50), default="RRHH", nullable=True)
    base_operativa = Column(String(100), default="Todas", nullable=True) # "Todas", "Base Operativa 1", "Base Operativa 2"

    sector_permissions = Column(JSON(none_as_null=True), nullable=True)

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

