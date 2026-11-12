"""Global appearance and operational catalogs; mutations are administrator-only."""
import json
import re
import uuid
import warnings
from io import BytesIO
from typing import Literal
from PIL import Image, UnidentifiedImageError
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session
from app.config import STORAGE_DIR
from app.database import get_db
from app.models.setting import SystemSetting
from app.models.employee import Employee
from app.models.user import User
from app.security import get_current_user, require_roles

router = APIRouter(prefix='/api/configuration', tags=['Configuración'])
BRANDING_DIR = STORAGE_DIR / 'branding'
DEFAULT_LOGO = '/static/images/default-logo.png'
MAX_LOGO_BYTES = 2 * 1024 * 1024
admin = require_roles(['admin'])


def _read(db, key, default):
    row = db.get(SystemSetting, key)
    return json.loads(row.value) if row and row.value else default


def _write(db, key, value):
    row = db.get(SystemSetting, key)
    if row is None:
        row = SystemSetting(key=key)
        db.add(row)
    row.value = json.dumps(value, ensure_ascii=False)


def _appearance(db):
    saved = _read(db, 'appearance', {})
    theme = saved.get('theme', 'azul')
    if theme not in ('azul', 'verde', 'violeta', 'gris', 'claro'):
        theme = 'azul'
    filename = saved.get('logo')
    logo_url = f'/api/configuration/logo/{filename}' if _safe_filename(filename) else DEFAULT_LOGO
    return {'theme': theme, 'logo_url': logo_url, 'company_name': saved.get('company_name', 'RRHH Operativo')}


def _safe_filename(filename):
    return isinstance(filename, str) and re.fullmatch(r'[a-f0-9]{32}\.(png|jpg|webp)', filename) is not None


class AppearanceUpdate(BaseModel):
    theme: Literal['azul', 'verde', 'violeta', 'gris', 'claro'] | None = None
    company_name: str | None = Field(default=None, min_length=1, max_length=100)

    @field_validator('company_name')
    @classmethod
    def clean_company_name(cls, value):
        if value is None:
            raise ValueError('Ingresá el nombre de la empresa')
        value = value.strip()
        if not value:
            raise ValueError('Ingresá el nombre de la empresa')
        return value


class BaseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    location: str = Field(default='', max_length=300)
    observations: str = Field(default='', max_length=3000)

    @field_validator('name')
    @classmethod
    def clean_name(cls, value):
        value = value.strip()
        if not value or value.casefold() == 'todas':
            raise ValueError('Nombre de base inválido')
        return value


    @field_validator('location', 'observations')
    @classmethod
    def clean_text(cls, value):
        return value.strip()


@router.get('/appearance')
def appearance(db: Session = Depends(get_db)):
    return _appearance(db)


@router.put('/appearance')
def update_appearance(body: AppearanceUpdate, db: Session = Depends(get_db), user=Depends(admin)):
    saved = _read(db, 'appearance', {})
    if body.theme is not None:
        saved['theme'] = body.theme
    if body.company_name is not None:
        saved['company_name'] = body.company_name
    _write(db, 'appearance', saved)
    db.commit()
    return _appearance(db)


@router.post('/logo')
async def upload_logo(file: UploadFile = File(...), db: Session = Depends(get_db), user=Depends(admin)):
    data = await file.read(MAX_LOGO_BYTES + 1)
    if len(data) > MAX_LOGO_BYTES:
        raise HTTPException(413, 'El logo debe pesar como máximo 2 MB')
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(BytesIO(data)) as img:
                fmt = img.format
                if fmt not in ('PNG', 'JPEG', 'WEBP') or min(img.size) < 1 or max(img.size) > 10000:
                    raise ValueError('Formato o dimensiones inválidas')
                img.verify()
            with Image.open(BytesIO(data)) as img:
                img.load()
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise HTTPException(422, 'Se requiere una imagen PNG, JPEG o WebP válida')
    filename = uuid.uuid4().hex + {'PNG':'.png', 'JPEG':'.jpg', 'WEBP':'.webp'}[fmt]
    BRANDING_DIR.mkdir(parents=True, exist_ok=True)
    path = BRANDING_DIR / filename
    path.write_bytes(data)
    saved = _read(db, 'appearance', {})
    previous = saved.get('logo')
    saved['logo'] = filename
    _write(db, 'appearance', saved)
    try:
        db.commit()
    except Exception:
        path.unlink(missing_ok=True)
        raise
    if _safe_filename(previous):
        (BRANDING_DIR / previous).unlink(missing_ok=True)
    return _appearance(db)


@router.get('/logo/{filename}')
def logo(filename: str, db: Session = Depends(get_db)):
    if not _safe_filename(filename) or _read(db, 'appearance', {}).get('logo') != filename:
        raise HTTPException(404, 'Logo no encontrado')
    path = BRANDING_DIR / filename
    if not path.is_file() or path.is_symlink():
        raise HTTPException(404, 'Logo no encontrado')
    return FileResponse(path, headers={'X-Content-Type-Options':'nosniff'})


@router.delete('/logo')
def reset_logo(db: Session = Depends(get_db), user=Depends(admin)):
    saved = _read(db, 'appearance', {})
    previous = saved.pop('logo', None)
    _write(db, 'appearance', saved)
    db.commit()
    if _safe_filename(previous):
        (BRANDING_DIR / previous).unlink(missing_ok=True)
    return _appearance(db)


def _bases(db):
    stored = _read(db, 'operating_bases', None)
    bases = stored if stored is not None else []
    known = {b['name'].casefold() for b in bases}
    names = ['Base Operativa 1', 'Base Operativa 2'] if stored is None else []
    for model in (Employee, User):
        names.extend(value for (value,) in db.query(model.base_operativa).distinct() if value)
    changed = False
    for base in bases:
        for field in ('location', 'observations'):
            if field not in base:
                base[field] = ''
                changed = True
    for name in names:
        name = name.strip()
        if name and name.casefold() != 'todas' and name.casefold() not in known:
            bases.append({'id':uuid.uuid4().hex, 'name':name, 'active':True, 'location':'', 'observations':''})
            known.add(name.casefold())
            changed = True
    if changed:
        _write(db, 'operating_bases', bases)
        db.commit()
    return bases


@router.get('/bases')
def bases(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return _bases(db)


@router.post('/bases', status_code=201)
def create_base(body: BaseCreate, db: Session = Depends(get_db), user=Depends(admin)):
    catalog = _bases(db)
    if any(b['name'].casefold() == body.name.casefold() for b in catalog):
        raise HTTPException(409, 'Ya existe una base con ese nombre')
    base = {'id':uuid.uuid4().hex, **body.model_dump(), 'active':True}
    catalog.append(base)
    _write(db, 'operating_bases', catalog)
    db.commit()
    return base


@router.get('/bases/{base_id}')
def get_base(base_id: str, db: Session = Depends(get_db), user=Depends(get_current_user)):
    catalog = _bases(db)
    base = next((b for b in catalog if b['id'] == base_id), None)
    if base is None:
        raise HTTPException(404, 'Base no encontrada')
    return base


@router.put('/bases/{base_id}')
def update_base(base_id: str, body: BaseCreate, db: Session = Depends(get_db), user=Depends(admin)):
    catalog = _bases(db)
    base = next((item for item in catalog if item['id'] == base_id), None)
    if base is None:
        raise HTTPException(404, 'Base no encontrada')
    if any(item['id'] != base_id and item['name'].strip().casefold() == body.name.casefold() for item in catalog):
        raise HTTPException(409, 'Ya existe una base con ese nombre')
    previous = base['name'].strip().casefold()
    for model in (Employee, User):
        ids = [key for key, name in db.query(model.id, model.base_operativa)
               if name and name.strip().casefold() == previous]
        if ids:
            db.query(model).filter(model.id.in_(ids)).update({'base_operativa':body.name}, synchronize_session='fetch')
    base.update(body.model_dump())
    _write(db, 'operating_bases', catalog)
    db.commit()
    return base


@router.delete('/bases/{base_id}')
def delete_base(base_id: str, db: Session = Depends(get_db), user=Depends(admin)):
    catalog = _bases(db)
    base = next((b for b in catalog if b['id'] == base_id), None)
    if base is None:
        raise HTTPException(404, 'Base no encontrada')
    normalized_name = base['name'].strip().casefold()
    agents = sum(1 for (name,) in db.query(Employee.base_operativa)
                 if name and name.strip().casefold() == normalized_name)
    accounts = sorted(username for username, name in db.query(User.username, User.base_operativa)
                      if name and name.strip().casefold() == normalized_name)
    if agents or accounts:
        blockers = []
        if agents:
            blockers.append(f'{agents} agente(s) asignado(s), incluidos los inactivos')
        if accounts:
            names = ', '.join(accounts[:5]) + ('…' if len(accounts) > 5 else '')
            blockers.append(f'{len(accounts)} cuenta(s) de usuario: {names}')
        instructions = ('Reasigná la base de esas cuentas en Configuración → Usuarios → Editar.'
                        if accounts and not agents else 'Reasigná el personal en Nómina y las cuentas en Configuración → Usuarios → Editar.')
        raise HTTPException(409, 'No se puede eliminar la base. Todavía tiene ' + '; '.join(blockers) + '. ' + instructions)
    _write(db, 'operating_bases', [item for item in catalog if item['id'] != base_id])
    db.commit()
    return {'message':'Base eliminada'}


@router.get('/sectors')
def sectors(db: Session = Depends(get_db), user=Depends(get_current_user)):
    values = {'Choferes', 'Médicos', 'Enfermeros', 'Radioperadores', 'RRHH', 'Administración', 'Maestranza', 'Técnicos'}
    for model in (Employee, User):
        values.update(value.strip() for (value,) in db.query(model.sector).distinct() if value and value.strip())
    for account in db.query(User).all():
        permissions = getattr(account, 'sector_permissions', None)
        if isinstance(permissions, str):
            try:
                permissions = json.loads(permissions)
            except ValueError:
                permissions = None
        if isinstance(permissions, dict):
            values.update(permissions.keys())
    return sorted(values, key=str.casefold)


def ensure_base_available(db: Session, name: str | None, allow_existing: str | None = None):
    """Allow unchanged historical values; new selections must use an active base."""
    if allow_existing is not None and name == allow_existing:
        return
    if not name or not any(b['name'] == name and b['active'] for b in _bases(db)):
        raise HTTPException(422, 'Seleccione una base operativa activa')
