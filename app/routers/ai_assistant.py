from app.permissions import scoped_query, require_sector
import os
import json
import urllib.request
import urllib.error
from typing import Optional, List, Dict
from datetime import date
from types import SimpleNamespace
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.setting import SystemSetting
from app.models.employee import Employee
from app.models.license import EmployeeLicense
from app.models.overtime import EmployeeOvertime
from app.models.user import User
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api/ai", tags=["Asistente IA Gemini"])

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"

def _get_api_key(db: Session) -> Optional[str]:
    # Check database setting first, then environment variable
    setting = db.query(SystemSetting).filter(SystemSetting.key == "gemini_api_key").first()
    if setting and setting.value and setting.value.strip():
        return setting.value.strip()
    return os.environ.get("GEMINI_API_KEY", "").strip() or None

def _get_model(db: Session) -> str:
    setting = db.query(SystemSetting).filter(SystemSetting.key == "gemini_model").first()
    return setting.value if setting and setting.value else DEFAULT_GEMINI_MODEL

def _build_system_context(db: Session, current_user: User = None) -> str:
    # Internal legacy callers use the historical RRHH scope; API callers always pass their DB user.
    current_user = current_user if current_user is not None else SimpleNamespace(role="rrhh")
    today = date.today()
    employees = scoped_query(db, Employee, current_user).filter(Employee.status == "Activo").all()
    
    # Active licenses
    active_licenses = scoped_query(db, EmployeeLicense, current_user).join(Employee).filter(
        Employee.status == "Activo",
        EmployeeLicense.start_date <= today,
        EmployeeLicense.end_date >= today,
        EmployeeLicense.status == "Aprobada"
    ).all()
    
    # Overtime summary for current month
    current_period = today.strftime("%Y-%m")
    overtimes = scoped_query(db, EmployeeOvertime, current_user).filter(EmployeeOvertime.period == current_period).all()
    total_ot_hours = sum(o.total_hours for o in overtimes)

    # Breakdown by sector & base
    sectors_map = {}
    bases_map = {}
    expiring_licenses = []

    for e in employees:
        sectors_map[e.sector] = sectors_map.get(e.sector, 0) + 1
        bases_map[e.base_operativa] = bases_map.get(e.base_operativa, 0) + 1
        if e.professional_license_expiry and (e.professional_license_expiry - today).days <= 30:
            expiring_licenses.append(f"{e.full_name} ({e.sector} - {e.base_operativa}): Vence {e.professional_license_expiry}")

    lines = [
        f"Fecha actual del sistema: {today.isoformat()}",
        f"Total de personal activo: {len(employees)}",
        f"Distribución por bases operativas: {json.dumps(bases_map, ensure_ascii=False)}",
        f"Distribución por sectores: {json.dumps(sectors_map, ensure_ascii=False)}",
        f"Personal ausente/en licencia hoy: {len(active_licenses)}",
    ]

    if active_licenses:
        absent_details = [f"{l.employee.full_name if l.employee else 'Emp'} ({l.license_type} hasta {l.end_date})" for l in active_licenses]
        lines.append(f"Detalle de ausentes hoy: {', '.join(absent_details)}")

    if expiring_licenses:
        lines.append(f"Matrículas o carnets habilitantes por vencer/vencidos: {'; '.join(expiring_licenses)}")

    lines.append(f"Total de horas extras registradas en el período actual ({current_period}): {total_ot_hours} horas")
    
    return "\n".join(lines)

@router.get("/status")
def get_ai_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    api_key = _get_api_key(db)
    return {
        "configured": bool(api_key),
        "model": _get_model(db),
        "has_key": bool(api_key),
        "masked_key": f"••••••••••••{api_key[-4:]}" if api_key and len(api_key) > 6 else None
    }

@router.post("/config")
def save_ai_config(
    api_key: Optional[str] = Body(None, embed=True),
    model: Optional[str] = Body(None, embed=True),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    if api_key is not None:
        key_setting = db.query(SystemSetting).filter(SystemSetting.key == "gemini_api_key").first()
        if not key_setting:
            key_setting = SystemSetting(key="gemini_api_key", value=api_key.strip(), description="API Key de Google Gemini")
            db.add(key_setting)
        else:
            key_setting.value = api_key.strip()

    if model:
        model_setting = db.query(SystemSetting).filter(SystemSetting.key == "gemini_model").first()
        if not model_setting:
            model_setting = SystemSetting(key="gemini_model", value=model.strip(), description="Modelo de Gemini")
            db.add(model_setting)
        else:
            model_setting.value = model.strip()

    db.commit()
    return {"message": "Configuración de Gemini actualizada correctamente"}

@router.post("/chat")
def chat_with_gemini(
    prompt: str = Body(..., embed=True),
    conversation_history: Optional[List[Dict[str, str]]] = Body(default=[], embed=True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    api_key = _get_api_key(db)
    if not api_key:
        return {
            "response": (
                "⚠️ **La clave de API de Google Gemini aún no ha sido configurada.**\n\n"
                "Para activar el asistente inteligente de inmediato:\n"
                "1. Obtén tu clave gratuita en [Google AI Studio](https://aistudio.google.com/).\n"
                "2. Ve a la pestaña **'Drive y Configuración'** en este sistema e ingresa tu API Key en la sección de **Google Gemini**.\n\n"
                "¡Una vez configurada podré responder consultas en tiempo real sobre tu personal, redactar notas, constancias y más!"
            ),
            "configured": False
        }

    model = _get_model(db)
    system_context = _build_system_context(db, current_user)

    system_instruction = (
        "Eres el Asistente Inteligente de Recursos Humanos (RRHH) especializado en servicios de salud, "
        "emergencias prehospitalarias, bases operativas, choferes, médicos, enfermeros y radioperadores.\n"
        "Tu objetivo es brindar respuestas precisas, formales y concisas a las consultas del sector administrativo y operativo.\n"
        "Tienes acceso al siguiente contexto en tiempo real de la base de datos de la empresa:\n"
        f"--- CONTEXTO ACTUAL DEL SISTEMA ---\n{system_context}\n----------------------------------\n"
        "Responde siempre en español formal pero cordial, utilizando formato Markdown claro y profesional."
    )

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

    # Build contents payload
    contents = []
    # Add history
    for msg in conversation_history[-6:]: # keep last 6 turns
        contents.append({
            "role": "user" if msg.get("role") == "user" else "model",
            "parts": [{"text": msg.get("content", "")}]
        })
    # Add current prompt
    contents.append({
        "role": "user",
        "parts": [{"text": prompt}]
    })

    payload = {
        "system_instruction": {
            "parts": [{"text": system_instruction}]
        },
        "contents": contents,
        "generationConfig": {
            "temperature": 0.4,
            "maxOutputTokens": 2048,
        }
    }

    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            
            candidates = data.get("candidates", [])
            if candidates and "content" in candidates[0] and "parts" in candidates[0]["content"]:
                answer_text = "".join(p.get("text", "") for p in candidates[0]["content"]["parts"])
                return {"response": answer_text, "configured": True}
            else:
                return {"response": "No se recibió una respuesta válida de Gemini.", "configured": True}

    except urllib.error.HTTPError as e:
        error_msg = e.read().decode("utf-8")
        try:
            err_json = json.loads(error_msg)
            message = err_json.get("error", {}).get("message", str(e))
        except Exception:
            message = error_msg
        return {
            "response": f"❌ Error de la API de Google Gemini ({e.code}): {message}",
            "configured": True,
            "error": True
        }
    except Exception as e:
        return {
            "response": f"❌ Error de conexión al consultar Gemini: {str(e)}",
            "configured": True,
            "error": True
        }

@router.post("/generate-document")
def generate_document_template(
    doc_type: str = Body(..., embed=True), # 'certificado_trabajo', 'llamado_atencion', 'acta_epp', 'solicitud_licencia'
    employee_id: int = Body(..., embed=True),
    custom_notes: Optional[str] = Body(default="", embed=True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    emp = scoped_query(db, Employee, current_user).filter(Employee.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Empleado no encontrado")

    company_name_setting = db.query(SystemSetting).filter(SystemSetting.key == "company_name").first()
    company_name = company_name_setting.value if company_name_setting else "Empresa de Emergencias y Salud"

    today_str = date.today().strftime("%d de %B de %Y")
    hire_str = emp.hire_date.strftime("%d/%m/%Y") if emp.hire_date else "la fecha correspondiente"

    api_key = _get_api_key(db)

    # Fallback professional templates if Gemini is not configured
    if doc_type == "certificado_trabajo":
        template = (
            f"# CERTIFICADO DE TRABAJO\n\n"
            f"**A QUIEN CORRESPONDA:**\n\n"
            f"Por medio de la presente, la empresa **{company_name}** certifica que el/la Sr./Sra. **{emp.full_name}**, "
            f"titular del DNI/CUIL N° **{emp.document_number}**, presta servicios para nuestra institución desde el "
            f"**{hire_str}**, desempeñándose en la actualidad en el puesto de **{emp.job_title}** dentro del sector de "
            f"**{emp.sector}** en nuestra **{emp.base_operativa}**.\n\n"
            f"El/la mencionado/a cumple funciones bajo la modalidad contractual de **{emp.contract_type}** y jornada de **{emp.work_schedule}**.\n\n"
            f"A pedido de la parte interesada y para ser presentado ante las autoridades que lo requieran, se expide el presente en la ciudad de {emp.city or 'la sede central'}, a los {today_str}.\n\n\n\n"
            f"______________________________________\n"
            f"Firma y Sello de Recursos Humanos\n"
            f"**{company_name}**"
        )
    elif doc_type == "llamado_atencion":
        template = (
            f"# NOTIFICACIÓN DE LLAMADO DE ATENCIÓN DISCIPLINARIO\n\n"
            f"**Lugar y Fecha:** {today_str}\n"
            f"**Destinatario:** {emp.full_name} (Legajo: {emp.legajo} - DNI: {emp.document_number})\n"
            f"**Sector / Base:** {emp.sector} - {emp.base_operativa}\n"
            f"**Cargo:** {emp.job_title}\n\n"
            f"Por medio de la presente se le notifica formalmente el presente **LLAMADO DE ATENCIÓN** con motivo del siguiente hecho:\n\n"
            f"> *Motivo:* {custom_notes or 'Incumplimiento de horario y/o pautas operativas del sector asignado.'}\n\n"
            f"Se le exhorta a mantener en lo sucesivo la debida diligencia, puntualidad y cumplimiento de las directivas institucionales y de seguridad vigentes, advirtiéndole que la reiteración de conductas similares dará lugar a la aplicación de sanciones disciplinarias de mayor gravedad de conformidad con la legislación laboral aplicable.\n\n"
            f"Queda Ud. debidamente notificado.\n\n\n"
            f"______________________________                  ______________________________\n"
            f"Firma del Empleador / RRHH                      Firma del Empleado (Notificado)\n"
            f"Aclaración: __________________                  Aclaración: __________________\n"
            f"Fecha: ___/___/______                           Fecha: ___/___/______\n"
        )
    elif doc_type == "acta_epp":
        template = (
            f"# ACTA DE ENTREGA DE ROPA DE TRABAJO Y ELEMENTOS DE PROTECCIÓN PERSONAL (EPP)\n\n"
            f"**Fecha:** {today_str}\n"
            f"**Trabajador:** {emp.full_name} | **Legajo:** {emp.legajo} | **DNI:** {emp.document_number}\n"
            f"**Sector:** {emp.sector} | **Base Operativa:** {emp.base_operativa}\n\n"
            f"En cumplimiento de la normativa vigente de Higiene y Seguridad en el Trabajo, se deja constancia de la entrega de los siguientes elementos en perfecto estado de uso y conservación:\n\n"
            f"- [ ] Indumentaria reglamentaria / Ambo / Chaquetilla / Campera reflectiva\n"
            f"- [ ] Calzado de seguridad reglamentario\n"
            f"- [ ] Guantes / Protección ocular / Mascarillas\n"
            f"- [ ] Observaciones específicas: {custom_notes or 'Entrega reglamentaria para funciones operativas.'}\n\n"
            f"El trabajador se compromete al uso obligatorio de los elementos entregados durante el desempeño de sus tareas habituales y de guardia.\n\n\n"
            f"______________________________________\n"
            f"Firma de Conformidad del Trabajador\n"
            f"DNI: {emp.document_number}"
        )
    else:
        template = f"Documento generado para {emp.full_name} en fecha {today_str}."

    return {
        "title": f"{doc_type.replace('_', ' ').title()} - {emp.full_name}",
        "markdown_content": template
    }


