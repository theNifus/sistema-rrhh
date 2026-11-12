from app.permissions import scoped_query, require_sector
from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, func

from app.database import get_db
from app.models.employee import Employee
from app.models.overtime import EmployeeOvertime
from app.models.user import User
from app.schemas.overtime import OvertimeCreate, OvertimeUpdate, OvertimeResponse
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api/overtime", tags=["Horas Extras"])

def _format_overtime(ot: EmployeeOvertime) -> dict:
    emp = ot.employee
    return {
        "id": ot.id,
        "employee_id": ot.employee_id,
        "employee_name": f"{emp.last_name}, {emp.first_name}" if emp else "Desconocido",
        "employee_legajo": emp.legajo if emp else "",
        "employee_dni": emp.document_number if emp else "",
        "employee_department": emp.department if emp else "",
        "employee_sector": emp.sector if emp else "",
        "employee_base_operativa": emp.base_operativa if emp else "",
        "date": ot.date,
        "period": ot.period,
        "hours_50": ot.hours_50,
        "hours_100": ot.hours_100,
        "total_hours": ot.total_hours,
        "reason": ot.reason,
        "status": ot.status,
        "approved_by": ot.approved_by,
        "created_at": ot.created_at,
    }

@router.get("")
def list_overtimes(
    employee_id: Optional[int] = Query(None),
    period: Optional[str] = Query(None, description="Formato YYYY-MM"),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = scoped_query(db, EmployeeOvertime, current_user)
    if employee_id:
        query = query.filter(EmployeeOvertime.employee_id == employee_id)
    if period:
        query = query.filter(EmployeeOvertime.period == period)
    if status:
        query = query.filter(EmployeeOvertime.status == status)

    overtimes = query.order_by(desc(EmployeeOvertime.date)).all()
    return [_format_overtime(ot) for ot in overtimes]

@router.get("/summary")
def get_overtime_summary(
    period: Optional[str] = Query(None, description="Formato YYYY-MM"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target_period = period or date.today().strftime("%Y-%m")
    
    records = scoped_query(db, EmployeeOvertime, current_user).filter(EmployeeOvertime.period == target_period).all()

    summary_by_employee = {}
    for r in records:
        emp = r.employee
        emp_id = r.employee_id
        if emp_id not in summary_by_employee:
            summary_by_employee[emp_id] = {
                "employee_id": emp_id,
                "legajo": emp.legajo if emp else "",
                "employee_dni": emp.document_number if emp else "",
                "employee_name": f"{emp.last_name}, {emp.first_name}" if emp else "Desconocido",
                "department": emp.department if emp else "",
                "hours_50": 0.0,
                "hours_100": 0.0,
                "total_hours": 0.0,
                "records_count": 0,
            }
        summary_by_employee[emp_id]["hours_50"] += (r.hours_50 or 0.0)
        summary_by_employee[emp_id]["hours_100"] += (r.hours_100 or 0.0)
        summary_by_employee[emp_id]["total_hours"] += r.total_hours
        summary_by_employee[emp_id]["records_count"] += 1

    return {
        "period": target_period,
        "employees": list(summary_by_employee.values()),
        "total_period_hours_50": sum(e["hours_50"] for e in summary_by_employee.values()),
        "total_period_hours_100": sum(e["hours_100"] for e in summary_by_employee.values()),
        "total_period_hours": sum(e["total_hours"] for e in summary_by_employee.values()),
    }

@router.post("")
def create_overtime(
    ot_in: OvertimeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    employee = scoped_query(db, Employee, current_user).filter(Employee.id == ot_in.employee_id).first()
    if not employee:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")
    require_sector(current_user, employee.sector, write=True)
    if employee.status != "Activo":
        raise HTTPException(status_code=400, detail="El agente está INACTIVO; no se pueden cargar nuevas extras o guardias")

    period = ot_in.period or ot_in.date.strftime("%Y-%m")
    
    ot = EmployeeOvertime(
        employee_id=ot_in.employee_id,
        date=ot_in.date,
        period=period,
        hours_50=ot_in.hours_50 or 0.0,
        hours_100=ot_in.hours_100 or 0.0,
        reason=ot_in.reason,
        status=ot_in.status or "Aprobada",
        approved_by=ot_in.approved_by or current_user.full_name,
    )
    db.add(ot)
    db.commit()
    db.refresh(ot)
    return _format_overtime(ot)

@router.put("/{overtime_id}")
def update_overtime(
    overtime_id: int,
    ot_in: OvertimeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ot = scoped_query(db, EmployeeOvertime, current_user).filter(EmployeeOvertime.id == overtime_id).first()
    if not ot:
        raise HTTPException(status_code=404, detail="Registro de horas extras no encontrado")

    require_sector(current_user, ot.employee.sector, write=True)
    update_data = ot_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(ot, key, value)

    if "date" in update_data and ot.date:
        ot.period = ot.date.strftime("%Y-%m")

    db.commit()
    db.refresh(ot)
    return _format_overtime(ot)

@router.delete("/{overtime_id}")
def delete_overtime(
    overtime_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    ot = scoped_query(db, EmployeeOvertime, current_user).filter(EmployeeOvertime.id == overtime_id).first()
    if not ot:
        raise HTTPException(status_code=404, detail="Registro no encontrado")

    db.delete(ot)
    db.commit()
    return {"message": "Registro de horas extras eliminado exitosamente"}


