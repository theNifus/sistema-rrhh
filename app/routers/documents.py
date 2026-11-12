from app.permissions import scoped_query, require_sector
import os
import shutil
from pathlib import Path
from typing import List, Optional
from datetime import date, datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.config import DOCUMENTS_DIR
from app.models.employee import Employee
from app.models.document import EmployeeDocument
from app.models.user import User
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api/documents", tags=["Documentos"])

def _format_document(doc: EmployeeDocument) -> dict:
    today = date.today()
    is_expired = False
    days_to_expire = None
    if doc.expiry_date:
        days_to_expire = (doc.expiry_date - today).days
        is_expired = days_to_expire < 0

    emp = doc.employee
    return {
        "id": doc.id,
        "employee_id": doc.employee_id,
        "employee_name": f"{emp.last_name}, {emp.first_name}" if emp else "Desconocido",
        "employee_legajo": emp.legajo if emp else "",
        "employee_dni": emp.document_number if emp else "",
        "category": doc.category,
        "title": doc.title,
        "file_name": doc.file_name,
        "file_path": doc.file_path,
        "file_size": doc.file_size,
        "mime_type": doc.mime_type,
        "issue_date": doc.issue_date,
        "expiry_date": doc.expiry_date,
        "created_at": doc.created_at,
        "is_expired": is_expired,
        "days_to_expire": days_to_expire,
    }

@router.get("")
def list_documents(
    employee_id: Optional[int] = Query(None),
    category: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = scoped_query(db, EmployeeDocument, current_user)
    if employee_id:
        query = query.filter(EmployeeDocument.employee_id == employee_id)
    if category:
        query = query.filter(EmployeeDocument.category == category)
    
    docs = query.order_by(desc(EmployeeDocument.created_at)).all()
    return [_format_document(doc) for doc in docs]

@router.get("/expiring-alerts")
def get_expiring_alerts(
    days: int = Query(30, description="Días para aviso de vencimiento"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    today = date.today()
    limit_date = today + timedelta(days=days)

    docs = scoped_query(db, EmployeeDocument, current_user).filter(
        EmployeeDocument.expiry_date.isnot(None),
        EmployeeDocument.expiry_date <= limit_date,
    ).order_by(EmployeeDocument.expiry_date).all()

    return [_format_document(doc) for doc in docs]

@router.post("/upload")
def upload_document(
    employee_id: int = Form(...),
    category: str = Form(...),
    title: str = Form(...),
    issue_date_str: Optional[str] = Form(None, alias="issue_date"),
    expiry_date_str: Optional[str] = Form(None, alias="expiry_date"),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    employee = scoped_query(db, Employee, current_user).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")

    require_sector(current_user, employee.sector, write=True)
    issue_date = None
    if issue_date_str and issue_date_str.strip():
        try:
            issue_date = datetime.strptime(issue_date_str.strip(), "%Y-%m-%d").date()
        except ValueError:
            pass

    expiry_date = None
    if expiry_date_str and expiry_date_str.strip():
        try:
            expiry_date = datetime.strptime(expiry_date_str.strip(), "%Y-%m-%d").date()
        except ValueError:
            pass

    emp_folder = DOCUMENTS_DIR / str(employee.id)
    emp_folder.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    clean_filename = f"{timestamp}_{Path(file.filename).name}"
    target_path = emp_folder / clean_filename

    with open(target_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    file_size = target_path.stat().st_size
    relative_url = f"/api/documents/view/{employee.id}/{clean_filename}"

    doc = EmployeeDocument(
        employee_id=employee_id,
        category=category,
        title=title,
        file_path=relative_url,
        file_name=file.filename,
        file_size=file_size,
        mime_type=file.content_type,
        issue_date=issue_date,
        expiry_date=expiry_date,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    return _format_document(doc)

@router.get("/view/{employee_id}/{filename}")
def view_document_file(
    employee_id: int,
    filename: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    employee = scoped_query(db, Employee, current_user).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")
    if Path(filename).name != filename or filename in (".", ".."):
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    file_path = DOCUMENTS_DIR / str(employee_id) / filename
    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    return FileResponse(file_path)

@router.get("/{document_id}/download")
def download_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doc = scoped_query(db, EmployeeDocument, current_user).filter(EmployeeDocument.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Documento no encontrado")

    filename = Path(doc.file_path).name
    file_path = DOCUMENTS_DIR / str(doc.employee_id) / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Archivo físico no encontrado en el servidor")

    return FileResponse(
        file_path,
        media_type="application/octet-stream",
        filename=doc.file_name,
    )

@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    doc = scoped_query(db, EmployeeDocument, current_user).filter(EmployeeDocument.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Documento no encontrado")

    # Remove physical file
    filename = Path(doc.file_path).name
    file_path = DOCUMENTS_DIR / str(doc.employee_id) / filename
    if file_path.exists():
        try:
            file_path.unlink()
        except Exception:
            pass

    db.delete(doc)
    db.commit()
    return {"message": "Documento eliminado exitosamente"}


