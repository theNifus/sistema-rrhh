from app.permissions import scoped_query, require_sector
import io
from datetime import date, datetime
from typing import Optional
from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from app.database import get_db
from app.models.employee import Employee
from app.models.license import EmployeeLicense
from app.models.overtime import EmployeeOvertime
from app.models.event import EmployeeEvent
from app.routers.events import event_month_bounds
from app.models.user import User
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api/reports", tags=["Reportes y Exportación"])

def _style_header_row(ws, columns):
    ws.append(columns)
    header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid") # Dark Blue
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    thin_border = Border(
        left=Side(style='thin', color='D1D5DB'),
        right=Side(style='thin', color='D1D5DB'),
        top=Side(style='thin', color='D1D5DB'),
        bottom=Side(style='thin', color='D1D5DB'),
    )
    for col_idx in range(1, len(columns) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border
    ws.row_dimensions[1].height = 28

def _autofit_columns(ws):
    for col in ws.columns:
        max_len = 0
        col_letter = col[0].column_letter
        for cell in col:
            val_str = str(cell.value or "")
            if len(val_str) > max_len:
                max_len = len(val_str)
        ws.column_dimensions[col_letter].width = max(max_len + 4, 12)

@router.get("/excel/employees")
def export_employees_excel(
    department: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = scoped_query(db, Employee, current_user)
    if department:
        query = query.filter(Employee.department == department)
    if status:
        query = query.filter(Employee.status == status)

    employees = query.order_by(Employee.last_name, Employee.first_name).all()

    wb = Workbook()
    ws = wb.active
    ws.title = "Nómina de Empleados"

    columns = [
        "DNI", "Legajo", "Apellido", "Nombre", "Puesto", "Departamento",
        "Estado", "Fecha Ingreso", "Tipo Contrato", "Horario", "Sueldo",
        "Teléfono", "Email Laboral", "Email Personal", "Obra Social",
        "Contacto Emergencia", "Tel. Emergencia", "Parentesco Emergencia"
    ]
    _style_header_row(ws, columns)

    for emp in employees:
        ws.append([
            emp.document_number,
            emp.legajo,
            emp.last_name,
            emp.first_name,
            emp.job_title,
            emp.department,
            emp.status,
            emp.hire_date.strftime("%d/%m/%Y") if emp.hire_date else "",
            emp.contract_type or "",
            emp.work_schedule or "",
            emp.salary or 0.0,
            emp.phone or "",
            emp.work_email or "",
            emp.personal_email or "",
            emp.health_insurance or "",
            emp.emergency_contact_name or "",
            emp.emergency_contact_phone or "",
            emp.emergency_contact_relationship or ""
        ])

    _autofit_columns(ws)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    filename = f"nomina_rrhh_{date.today().strftime('%Y%m%d')}.xlsx"
    return Response(
        content=output.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/excel/overtime")
def export_overtime_excel(
    period: Optional[str] = Query(None, description="YYYY-MM"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target_period = period or date.today().strftime("%Y-%m")
    query = scoped_query(db, EmployeeOvertime, current_user).filter(EmployeeOvertime.period == target_period)
    records = query.order_by(EmployeeOvertime.date).all()

    wb = Workbook()
    ws = wb.active
    ws.title = f"Horas Extras {target_period}"

    columns = [
        "Periodo", "Fecha", "DNI", "Legajo", "Empleado", "Departamento",
        "Horas", "Observaciones"
    ]
    _style_header_row(ws, columns)

    for r in records:
        emp = r.employee
        ws.append([
            r.period,
            r.date.strftime("%d/%m/%Y") if r.date else "",
            emp.document_number if emp else "",
            emp.legajo if emp else "",
            f"{emp.last_name}, {emp.first_name}" if emp else "Desconocido",
            emp.department if emp else "",
            r.total_hours,
            r.reason or ""
        ])

    _autofit_columns(ws)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    filename = f"horas_extras_{target_period}.xlsx"
    return Response(
        content=output.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.get("/excel/events")
def export_events_excel(
    period: Optional[str] = Query(None, description="YYYY-MM"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    target_period = period if period is not None else date.today().strftime("%Y-%m")
    start, end = event_month_bounds(target_period)
    records = scoped_query(db, EmployeeEvent, current_user).filter(
        EmployeeEvent.date >= start, EmployeeEvent.date <= end
    ).order_by(EmployeeEvent.date, EmployeeEvent.id).all()

    wb = Workbook()
    ws = wb.active
    ws.title = f"Eventos {target_period}"
    _style_header_row(ws, [
        "Periodo", "Fecha", "DNI", "Legajo", "Empleado", "Sector",
        "Base Operativa", "Tipo", "Nombre del evento", "Descripción",
    ])
    for record in records:
        emp = record.employee
        values = [
            target_period, record.date.strftime("%d/%m/%Y"),
            emp.document_number if emp else "", emp.legajo if emp else "",
            f"{emp.last_name}, {emp.first_name}" if emp else "Desconocido",
            emp.sector if emp else "", emp.base_operativa if emp else "",
            record.event_type, record.title, record.description,
        ]
        ws.append([str(value) if value is not None else "" for value in values])
        # Explicit string types preserve original text without executing formulas.
        for cell in ws[ws.max_row]:
            cell.data_type = "s"

    _autofit_columns(ws)
    output = io.BytesIO()
    wb.save(output)
    return Response(
        content=output.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=eventos_{target_period}.xlsx"},
    )


@router.get("/excel/licenses")
def export_licenses_excel(
    license_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = scoped_query(db, EmployeeLicense, current_user)
    if license_type:
        query = query.filter(EmployeeLicense.license_type == license_type)
    if status:
        query = query.filter(EmployeeLicense.status == status)

    licenses = query.order_by(EmployeeLicense.start_date.desc()).all()

    wb = Workbook()
    ws = wb.active
    ws.title = "Registro de Licencias"

    columns = [
        "DNI", "Legajo", "Empleado", "Departamento", "Tipo Licencia",
        "Desde", "Hasta", "Total Días", "Diagnóstico/Motivo", "Estado", "Aprobado Por"
    ]
    _style_header_row(ws, columns)

    for lic in licenses:
        emp = lic.employee
        ws.append([
            emp.document_number if emp else "",
            emp.legajo if emp else "",
            f"{emp.last_name}, {emp.first_name}" if emp else "Desconocido",
            emp.department if emp else "",
            lic.license_type,
            lic.start_date.strftime("%d/%m/%Y") if lic.start_date else "",
            lic.end_date.strftime("%d/%m/%Y") if lic.end_date else "",
            lic.days_count,
            lic.reason or "",
            lic.status,
            lic.approved_by or ""
        ])

    _autofit_columns(ws)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    filename = f"licencias_rrhh_{date.today().strftime('%Y%m%d')}.xlsx"
    return Response(
        content=output.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


