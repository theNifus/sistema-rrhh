from app.permissions import scoped_query, require_sector
import shutil
import re
import calendar
from pathlib import Path
from typing import List, Optional
from datetime import date, datetime
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.database import get_db
from app.config import DOCUMENTS_DIR
from app.models.employee import Employee
from app.models.event import EmployeeEvent
from app.models.user import User
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api/events", tags=["Eventos y Novedades"])

def event_month_bounds(period: str):
    """Validate an explicit calendar month and return inclusive SQL date bounds."""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}", period):
        raise HTTPException(status_code=422, detail="Período inválido. Usar YYYY-MM")
    try:
        year, month = map(int, period.split("-"))
        start = date(year, month, 1)
        end = date(year, month, calendar.monthrange(year, month)[1])
    except ValueError:
        raise HTTPException(status_code=422, detail="Período inválido. Usar YYYY-MM")
    return start, end

def _format_event(ev: EmployeeEvent) -> dict:
    emp = ev.employee
    return {
        "id": ev.id,
        "employee_id": ev.employee_id,
        "employee_name": f"{emp.last_name}, {emp.first_name}" if emp else "Desconocido",
        "employee_legajo": emp.legajo if emp else "",
        "employee_dni": emp.document_number if emp else "",
        "employee_sector": emp.sector if emp else "",
        "employee_base_operativa": emp.base_operativa if emp else "",
        "event_type": ev.event_type,
        "title": ev.title,
        "description": ev.description,
        "date": ev.date,
        "attachment_path": ev.attachment_path,
        "registered_by": ev.registered_by,
        "created_at": ev.created_at,
    }

@router.get("")
def list_events(
    employee_id: Optional[int] = Query(None),
    event_type: Optional[str] = Query(None),
    period: Optional[str] = Query(None, description="YYYY-MM"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = scoped_query(db, EmployeeEvent, current_user)
    if period is not None:
        start, end = event_month_bounds(period)
        query = query.filter(EmployeeEvent.date >= start, EmployeeEvent.date <= end)
    if employee_id:
        query = query.filter(EmployeeEvent.employee_id == employee_id)
    if event_type:
        query = query.filter(EmployeeEvent.event_type == event_type)

    events = query.order_by(desc(EmployeeEvent.date)).all()
    return [_format_event(ev) for ev in events]

@router.post("")
def create_event(
    employee_id: int = Form(...),
    event_type: str = Form(...),
    title: str = Form(...),
    date_str: str = Form(..., alias="date"),
    description: Optional[str] = Form(None),
    attachment_file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    employee = scoped_query(db, Employee, current_user).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")
    require_sector(current_user, employee.sector, write=True)
    if employee.status != "Activo":
        raise HTTPException(status_code=400, detail="El agente está INACTIVO; no se pueden cargar nuevos eventos")

    try:
        event_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Formato de fecha inválido. Usar YYYY-MM-DD")

    attachment_url = None
    if attachment_file and attachment_file.filename:
        emp_folder = DOCUMENTS_DIR / str(employee.id)
        emp_folder.mkdir(parents=True, exist_ok=True)
        safe_name = f"evento_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{Path(attachment_file.filename).name}"
        save_path = emp_folder / safe_name
        with open(save_path, "wb") as f:
            shutil.copyfileobj(attachment_file.file, f)
        attachment_url = f"/api/documents/view/{employee.id}/{safe_name}"

    event_record = EmployeeEvent(
        employee_id=employee_id,
        event_type=event_type,
        title=title,
        description=description,
        date=event_date,
        attachment_path=attachment_url,
        registered_by=current_user.full_name,
    )
    db.add(event_record)
    db.commit()
    db.refresh(event_record)
    return _format_event(event_record)

@router.delete("/{event_id}")
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    event = scoped_query(db, EmployeeEvent, current_user).filter(EmployeeEvent.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Evento no encontrado")

    db.delete(event)
    db.commit()
    return {"message": "Evento eliminado exitosamente"}


