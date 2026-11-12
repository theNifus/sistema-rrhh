"""Single authorization policy for employee data, evaluated against the current DB user."""
from fastapi import HTTPException
from sqlalchemy import false
from app.models.employee import Employee

SECTORS = ('RRHH', 'Administración', 'Choferes', 'Médicos', 'Enfermeros', 'Radioperadores')
ROLE_SECTORS = {'administracion': 'Administración', 'choferes': 'Choferes', 'medicos': 'Médicos', 'enfermeros': 'Enfermeros', 'radioperadores': 'Radioperadores'}
ROLES = ('admin', 'rrhh', 'administracion', 'choferes', 'medicos', 'enfermeros', 'radioperadores', 'viewer', 'operator', 'user')


def allowed_sectors(user, write=False):
    """None means unrestricted; an empty collection always means no access."""
    if user.role == 'admin':
        return None
    permissions = getattr(user, 'sector_permissions', None)
    if permissions is not None:
        if user.role not in ROLES or not isinstance(permissions, dict):
            return []
        return [s for s, level in permissions.items() if isinstance(s, str) and s.strip() and len(s) <= 100 and level in (('editar',) if write else ('lectura', 'editar'))]
    if user.role in ('rrhh', 'operator') or (user.role in ('viewer', 'administracion') and not write):
        return None
    if user.role in ('administracion', 'viewer'):
        return []
    return [ROLE_SECTORS[user.role]] if user.role in ROLE_SECTORS else []


def require_sector(user, sector, write=False):
    sectors = allowed_sectors(user, write)
    if sectors is not None and sector not in sectors:
        raise HTTPException(status_code=403, detail='Sin permiso para este sector')


def scoped_query(db, model, user):
    query = db.query(model)
    sectors = allowed_sectors(user)
    if sectors is None:
        return query
    if not sectors:
        return query.filter(false())
    if model is Employee:
        return query.filter(Employee.sector.in_(sectors))
    return query.filter(model.employee_id.in_(db.query(Employee.id).filter(Employee.sector.in_(sectors))))
