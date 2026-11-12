from app.permissions import scoped_query, require_sector
import shutil
from pathlib import Path
from typing import List, Optional
from datetime import date, datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import or_, extract
from sqlalchemy.exc import IntegrityError
from app.identity import normalize_dni

from app.database import get_db
from app.config import DOCUMENTS_DIR
from app.models.employee import Employee
from app.models.license import EmployeeLicense
from app.models.document import EmployeeDocument
from app.models.overtime import EmployeeOvertime
from app.models.event import EmployeeEvent
from app.models.user import User
from app.schemas.employee import (
    EmployeeCreate,
    EmployeeUpdate,
    EmployeeResponse,
    EmployeeSummary,
)
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api/employees", tags=["Empleados"])

@router.get("", response_model=List[EmployeeResponse])
def list_employees(
    q: Optional[str] = Query(None, description="Buscar por legajo, DNI, nombre, puesto, base o sector"),
    status: Optional[str] = Query(None, description="Filtrar por estado (Activo, Licencia, Inactivo)"),
    department: Optional[str] = Query(None, description="Filtrar por departamento"),
    base_operativa: Optional[str] = Query(None, description="Filtrar por base operativa"),
    sector: Optional[str] = Query(None, description="Filtrar por sector"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = scoped_query(db, Employee, current_user)
    
    if base_operativa:
        query = query.filter(Employee.base_operativa == base_operativa)
    if sector:
        query = query.filter(Employee.sector == sector)
    if status:
        query = query.filter(Employee.status == status)
    if department:
        query = query.filter(Employee.department == department)
    if q:
        search_pattern = f"%{q.strip()}%"
        try:
            dni_search = normalize_dni(q)
        except ValueError:
            dni_search = q.strip()
        query = query.filter(
            or_(
                Employee.legajo.ilike(search_pattern),
                Employee.document_number.ilike(search_pattern),
                Employee.document_number == dni_search,
                Employee.first_name.ilike(search_pattern),
                Employee.last_name.ilike(search_pattern),
                Employee.job_title.ilike(search_pattern),
                Employee.department.ilike(search_pattern),
                Employee.base_operativa.ilike(search_pattern),
                Employee.sector.ilike(search_pattern),
            )
        )
    return query.order_by(Employee.last_name, Employee.first_name).all()

@router.get("/stats")
def get_employees_statistics(
    base_operativa: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    today = date.today()
    base_query = scoped_query(db, Employee, current_user)
    if base_operativa:
        base_query = base_query.filter(Employee.base_operativa == base_operativa)

    total = base_query.count()
    active = base_query.filter(Employee.status == "Activo").count()
    inactive = base_query.filter(Employee.status.in_(["Inactivo", "Baja"])).count()
    
    # Check licenses active today
    active_licenses_query = scoped_query(db, EmployeeLicense, current_user).join(Employee).filter(
        EmployeeLicense.start_date <= today,
        EmployeeLicense.end_date >= today,
        EmployeeLicense.status == "Aprobada",
        Employee.status == "Activo"
    )
    if base_operativa:
        active_licenses_query = active_licenses_query.filter(Employee.base_operativa == base_operativa)
    active_licenses_today = active_licenses_query.count()
    on_leave = active_licenses_query.with_entities(EmployeeLicense.employee_id).distinct().count()

    # Birthdays in current month
    current_month = today.month
    birthdays_query = base_query.filter(
        Employee.status == "Activo",
        extract("month", Employee.birth_date) == current_month
    ).order_by(extract("day", Employee.birth_date))
    birthdays_month = birthdays_query.all()
    
    # Group by sector
    sectors_count = {}
    for emp in base_query.filter(Employee.status == "Activo").all():
        sec = emp.sector or "Otros"
        sectors_count[sec] = sectors_count.get(sec, 0) + 1

    # Group by base
    bases_count = {}
    for emp in scoped_query(db, Employee, current_user).filter(Employee.status == "Activo").all():
        b = emp.base_operativa or "Sin Base"
        bases_count[b] = bases_count.get(b, 0) + 1

    # Expiring driver licenses or medical licenses in next 30 days
    limit_date = today + timedelta(days=30)
    expiring_licenses = base_query.filter(
        Employee.status == "Activo",
        Employee.professional_license_expiry.isnot(None),
        Employee.professional_license_expiry <= limit_date
    ).all()

    return {
        "total_employees": total,
        "active_employees": active,
        "on_leave_employees": on_leave,
        "inactive_employees": inactive,
        "active_licenses_today": active_licenses_today,
        "sectors_count": sectors_count,
        "bases_count": bases_count,
        "expiring_professional_licenses": [
            {
                "id": emp.id,
                "full_name": emp.full_name,
                "sector": emp.sector,
                "base_operativa": emp.base_operativa,
                "license_number": emp.professional_license_number,
                "expiry_date": emp.professional_license_expiry.isoformat() if emp.professional_license_expiry else None,
                "is_expired": emp.professional_license_expiry < today if emp.professional_license_expiry else False,
            }
            for emp in expiring_licenses
        ],
        "birthdays_month": [
            {
                "id": b.id,
                "full_name": b.full_name,
                "legajo": b.legajo,
                "department": b.department,
                "sector": b.sector,
                "base_operativa": b.base_operativa,
                "birth_date": b.birth_date.isoformat() if b.birth_date else None,
                "day": b.birth_date.day if b.birth_date else None,
            }
            for b in birthdays_month
        ]
    }

@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    employee = scoped_query(db, Employee, current_user).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")
    return employee

@router.post("", response_model=EmployeeResponse)
def create_employee(
    employee_in: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    from app.routers.configuration import ensure_base_available
    ensure_base_available(db, employee_in.base_operativa)
    require_sector(current_user, employee_in.sector, write=True)
    if employee_in.legajo and scoped_query(db, Employee, current_user).filter(Employee.legajo == employee_in.legajo).first():
        raise HTTPException(status_code=400, detail="El número de legajo ya está registrado")
    
    if scoped_query(db, Employee, current_user).filter(Employee.document_number == employee_in.document_number).first():
        raise HTTPException(status_code=400, detail="El DNI ya está registrado")

    employee = Employee(**employee_in.model_dump())
    db.add(employee)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="El DNI o legajo ya está registrado")
    db.refresh(employee)
    
    emp_folder = DOCUMENTS_DIR / str(employee.id)
    emp_folder.mkdir(parents=True, exist_ok=True)

    return employee

@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: int,
    employee_in: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    employee = scoped_query(db, Employee, current_user).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")

    require_sector(current_user, employee.sector, write=True)
    update_data = employee_in.model_dump(exclude_unset=True)
    if "base_operativa" in update_data:
        from app.routers.configuration import ensure_base_available
        ensure_base_available(db, update_data["base_operativa"], allow_existing=employee.base_operativa)
    if "sector" in update_data:
        require_sector(current_user, update_data["sector"], write=True)
    
    if update_data.get("legajo") and update_data["legajo"] != employee.legajo:
        if scoped_query(db, Employee, current_user).filter(Employee.legajo == update_data["legajo"]).first():
            raise HTTPException(status_code=400, detail="El legajo ya está en uso por otro empleado")
    
    if "document_number" in update_data and update_data["document_number"] != employee.document_number:
        if scoped_query(db, Employee, current_user).filter(Employee.document_number == update_data["document_number"]).first():
            raise HTTPException(status_code=400, detail="El DNI ya está en uso por otro agente")

    for key, value in update_data.items():
        setattr(employee, key, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="El DNI o legajo ya está registrado")
    db.refresh(employee)
    return employee

@router.delete("/{employee_id}")
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    employee = scoped_query(db, Employee, current_user).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")

    emp_folder = DOCUMENTS_DIR / str(employee.id)
    if emp_folder.exists():
        shutil.rmtree(emp_folder, ignore_errors=True)

    db.delete(employee)
    db.commit()
    return {"message": "Empleado y todos sus registros asociados eliminados exitosamente"}

@router.post("/{employee_id}/photo")
def upload_employee_photo(
    employee_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    employee = scoped_query(db, Employee, current_user).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")

    emp_folder = DOCUMENTS_DIR / str(employee.id)
    emp_folder.mkdir(parents=True, exist_ok=True)

    require_sector(current_user, employee.sector, write=True)
    ext = Path(file.filename).suffix.lower()
    if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
        raise HTTPException(status_code=400, detail="Formato de imagen inválido. Solo se admiten JPG, PNG, WEBP.")

    photo_filename = f"avatar_{employee.id}{ext}"
    photo_file_path = emp_folder / photo_filename

    with open(photo_file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    relative_url = f"/api/documents/view/{employee.id}/{photo_filename}"
    employee.photo_path = relative_url
    db.commit()

    return {"photo_path": relative_url, "message": "Foto actualizada exitosamente"}


