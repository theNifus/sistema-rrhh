from app.permissions import scoped_query, require_sector
import shutil
from pathlib import Path
from typing import List, Optional
from datetime import date, datetime
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.config import DOCUMENTS_DIR
from app.models.employee import Employee
from app.models.license import EmployeeLicense
from app.models.user import User
from app.schemas.license import LicenseCreate, LicenseUpdate, LicenseResponse
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api/licenses", tags=["Licencias"])

def _format_license(lic: EmployeeLicense) -> dict:
    emp = lic.employee
    return {
        "id": lic.id,
        "employee_id": lic.employee_id,
        "employee_name": f"{emp.last_name}, {emp.first_name}" if emp else "Desconocido",
        "employee_legajo": emp.legajo if emp else "",
        "employee_dni": emp.document_number if emp else "",
        "license_type": lic.license_type,
        "start_date": lic.start_date,
        "end_date": lic.end_date,
        "days_count": lic.days_count,
        "reason": lic.reason,
        "status": lic.status,
        "certificate_file": lic.certificate_file,
        "approved_by": lic.approved_by,
        "created_at": lic.created_at,
    }

@router.get("")
def list_licenses(
    employee_id: Optional[int] = Query(None),
    license_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    active_today: Optional[bool] = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = scoped_query(db, EmployeeLicense, current_user)
    today = date.today()

    if employee_id:
        query = query.filter(EmployeeLicense.employee_id == employee_id)
    if license_type:
        query = query.filter(EmployeeLicense.license_type == license_type)
    if status:
        query = query.filter(EmployeeLicense.status == status)
    if active_today:
        query = query.join(Employee).filter(
            Employee.status == "Activo",
            EmployeeLicense.start_date <= today,
            EmployeeLicense.end_date >= today,
            EmployeeLicense.status == "Aprobada",
        )

    licenses = query.order_by(desc(EmployeeLicense.start_date)).all()
    return [_format_license(lic) for lic in licenses]

@router.get("/active-today")
def get_active_licenses_today(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    today = date.today()
    licenses = scoped_query(db, EmployeeLicense, current_user).join(Employee).filter(
        Employee.status == "Activo",
        EmployeeLicense.start_date <= today,
        EmployeeLicense.end_date >= today,
        EmployeeLicense.status == "Aprobada",
    ).all()
    return [_format_license(lic) for lic in licenses]

@router.post("")
def create_license(
    employee_id: int = Form(...),
    license_type: str = Form(...),
    start_date_str: str = Form(..., alias="start_date"),
    end_date_str: str = Form(..., alias="end_date"),
    reason: Optional[str] = Form(None),
    status: Optional[str] = Form("Aprobada"),
    approved_by: Optional[str] = Form(None),
    certificate_file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    employee = scoped_query(db, Employee, current_user).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")
    require_sector(current_user, employee.sector, write=True)
    if employee.status != "Activo":
        raise HTTPException(status_code=400, detail="El agente está INACTIVO; no se pueden cargar nuevas licencias")

    try:
        start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Formato de fecha inválido. Usar YYYY-MM-DD")

    if end_date < start_date:
        raise HTTPException(status_code=400, detail="La fecha de fin no puede ser anterior a la fecha de inicio")

    days_count = (end_date - start_date).days + 1

    cert_path_str = None
    if certificate_file and certificate_file.filename:
        emp_folder = DOCUMENTS_DIR / str(employee.id)
        emp_folder.mkdir(parents=True, exist_ok=True)
        safe_filename = f"licencia_{start_date.isoformat()}_{Path(certificate_file.filename).name}"
        save_file = emp_folder / safe_filename
        with open(save_file, "wb") as f:
            shutil.copyfileobj(certificate_file.file, f)
        cert_path_str = f"/api/documents/view/{employee.id}/{safe_filename}"

    license_record = EmployeeLicense(
        employee_id=employee_id,
        license_type=license_type,
        start_date=start_date,
        end_date=end_date,
        days_count=days_count,
        reason=reason,
        status=status,
        certificate_file=cert_path_str,
        approved_by=approved_by or current_user.full_name,
    )
    db.add(license_record)

    db.commit()
    db.refresh(license_record)

    return _format_license(license_record)

@router.put("/{license_id}")
def update_license(
    license_id: int,
    license_in: LicenseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lic = scoped_query(db, EmployeeLicense, current_user).filter(EmployeeLicense.id == license_id).first()
    if not lic:
        raise HTTPException(status_code=404, detail="Licencia no encontrada")

    require_sector(current_user, lic.employee.sector, write=True)
    update_data = license_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(lic, key, value)

    if "start_date" in update_data or "end_date" in update_data:
        lic.days_count = (lic.end_date - lic.start_date).days + 1

    db.commit()
    db.refresh(lic)
    return _format_license(lic)

@router.delete("/{license_id}")
def delete_license(
    license_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    lic = scoped_query(db, EmployeeLicense, current_user).filter(EmployeeLicense.id == license_id).first()
    if not lic:
        raise HTTPException(status_code=404, detail="Licencia no encontrada")

    db.delete(lic)
    db.commit()
    return {"message": "Licencia eliminada exitosamente"}


