from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserResponse, Token, LoginRequest
from app.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    get_current_user,
    require_roles,
)

router = APIRouter(prefix="/api/auth", tags=["Autenticación"])

@router.post("/login", response_model=Token)
def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == login_data.username).first()
    if not user or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El usuario se encuentra inactivo",
        )
    
    user.last_login = datetime.utcnow()
    db.commit()
    db.refresh(user)

    access_token = create_access_token(data={"sub": user.username, "role": user.role})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user,
    }

@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/users", response_model=List[UserResponse])
def list_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    return db.query(User).order_by(User.id).all()

@router.post("/users", response_model=UserResponse)
def create_user(
    user_in: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    if user_in.base_operativa and user_in.base_operativa != "Todas":
        from app.routers.configuration import ensure_base_available
        ensure_base_available(db, user_in.base_operativa)
    existing = db.query(User).filter(User.username == user_in.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="El nombre de usuario ya existe")
    
    if user_in.email:
        existing_email = db.query(User).filter(User.email == user_in.email).first()
        if existing_email:
            raise HTTPException(status_code=400, detail="El correo electrónico ya está registrado")

    user = User(
        username=user_in.username,
        full_name=user_in.full_name,
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        role=user_in.role,
        sector=user_in.sector,
        base_operativa=user_in.base_operativa,
        sector_permissions=user_in.sector_permissions,
        is_active=user_in.is_active,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.put("/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_in: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    if "base_operativa" in user_in.model_fields_set and user_in.base_operativa and user_in.base_operativa != "Todas":
        from app.routers.configuration import ensure_base_available
        ensure_base_available(db, user_in.base_operativa, allow_existing=user.base_operativa)
    next_role = user_in.role if user_in.role is not None else user.role
    next_active = user_in.is_active if user_in.is_active is not None else user.is_active
    if user.role == "admin" and user.is_active and (next_role != "admin" or not next_active):
        if db.query(User).filter(User.role == "admin", User.is_active == True).count() <= 1:
            raise HTTPException(status_code=400, detail="Debe conservar un administrador activo")
    for field in ("sector", "base_operativa", "sector_permissions"):
        if field in user_in.model_fields_set:
            setattr(user, field, getattr(user_in, field))
    if user_in.full_name is not None:
        user.full_name = user_in.full_name
    if user_in.email is not None:
        user.email = user_in.email
    if user_in.role is not None:
        user.role = user_in.role
    if user_in.is_active is not None:
        # Prevent disabling the last admin
        if not user_in.is_active and user.role == "admin":
            admin_count = db.query(User).filter(User.role == "admin", User.is_active == True).count()
            if admin_count <= 1:
                raise HTTPException(status_code=400, detail="No se puede desactivar al único administrador activo")
        user.is_active = user_in.is_active
    if user_in.password:
        user.hashed_password = get_password_hash(user_in.password)

    db.commit()
    db.refresh(user)
    return user

@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="No puedes eliminar tu propia cuenta de usuario")
    
    if user.role == "admin" and user.is_active:
        if db.query(User).filter(User.role == "admin", User.is_active == True).count() <= 1:
            raise HTTPException(status_code=400, detail="Debe conservar un administrador activo")
    db.delete(user)
    db.commit()
    return {"message": "Usuario eliminado exitosamente"}

