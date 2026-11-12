from datetime import datetime
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.backup_service import get_backup_scheduler, completed_archives, valid_archive
from app.database import get_db
from app.config import DATA_DIR, STORAGE_DIR, DOCUMENTS_DIR, BACKUPS_DIR
from app.models.setting import SystemSetting
from app.models.employee import Employee
from app.models.document import EmployeeDocument
from app.models.user import User
from app.security import require_roles

router = APIRouter(prefix="/api/backup", tags=["Copias de Seguridad y Google Drive"])

def _get_setting(db: Session, key: str, default: str = "") -> str:
    setting = db.query(SystemSetting).filter(SystemSetting.key == key).first()
    return setting.value if setting else default

def _set_setting(db: Session, key: str, value: str, description: str = ""):
    setting = db.query(SystemSetting).filter(SystemSetting.key == key).first()
    if not setting:
        setting = SystemSetting(key=key, value=value, description=description)
        db.add(setting)
    else:
        setting.value = value
        if description:
            setting.description = description
    db.commit()

def _get_directory_size(path: Path) -> int:
    total = 0
    if path.exists():
        for entry in path.rglob('*'):
            if entry.is_file():
                try:
                    total += entry.stat().st_size
                except Exception:
                    pass
    return total

@router.get("/config")
def get_backup_config(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    drive_path_str = _get_setting(db, "custom_drive_path", "")
    drive_path = Path(drive_path_str) if drive_path_str else None
    drive_valid = drive_path.exists() and drive_path.is_dir() if drive_path else False

    db_path = DATA_DIR / "rrhh.db"
    db_size = db_path.stat().st_size if db_path.exists() else 0
    docs_size = _get_directory_size(DOCUMENTS_DIR)
    docs_count = db.query(EmployeeDocument).count()
    employees_count = db.query(Employee).count()

    # Get last backup info
    backups = completed_archives(BACKUPS_DIR)
    last_backup = None
    if backups:
        last_f = backups[0]
        last_backup = {
            "filename": last_f.name,
            "size_mb": round(last_f.stat().st_size / (1024 * 1024), 2),
            "date": datetime.fromtimestamp(last_f.stat().st_mtime).isoformat(),
        }

    return {
        "automatic": get_backup_scheduler().status(),
        "local_backups_dir": str(BACKUPS_DIR),
        "custom_drive_path": drive_path_str,
        "custom_drive_valid": drive_valid,
        "database_size_bytes": db_size,
        "database_size_mb": round(db_size / (1024 * 1024), 2),
        "documents_size_bytes": docs_size,
        "documents_size_mb": round(docs_size / (1024 * 1024), 2),
        "documents_count": docs_count,
        "employees_count": employees_count,
        "last_backup": last_backup,
    }

@router.post("/config")
def update_backup_config(
    custom_drive_path: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    path_val = (custom_drive_path or "").strip()
    if path_val:
        p = Path(path_val)
        if not p.exists():
            try:
                p.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                raise HTTPException(
                    status_code=400,
                    detail=f"No se pudo crear ni acceder a la ruta especificada: {str(e)}"
                )
    _set_setting(db, "custom_drive_path", path_val, "Ruta de carpeta de Google Drive o externa")
    return {"message": "Configuración guardada exitosamente", "custom_drive_path": path_val}

@router.post("/create")
def create_backup(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    try:
        return get_backup_scheduler().create({
            "created_by": current_user.full_name,
            "employees_count": db.query(Employee).count(),
            "documents_count": db.query(EmployeeDocument).count(),
        }, drive_path=_get_setting(db, "custom_drive_path", ""))
    except FileNotFoundError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Error creando el archivo de backup: {error}")

@router.get("/list")
def list_backups(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    results = []
    for f in completed_archives(BACKUPS_DIR):
        mtime = datetime.fromtimestamp(f.stat().st_mtime)
        results.append({
            "filename": f.name,
            "size_mb": round(f.stat().st_size / (1024 * 1024), 2),
            "created_at": mtime.strftime("%d/%m/%Y %H:%M:%S"),
            "location": "Local",
        })

    # Also check Drive folder if configured
    drive_path_str = _get_setting(db, "custom_drive_path", "")
    if drive_path_str:
        drive_dir = Path(drive_path_str)
        if drive_dir.exists() and drive_dir.is_dir() and drive_dir != BACKUPS_DIR:
            for f in completed_archives(drive_dir):
                # Don't list duplicate if same name
                if not any(r["filename"] == f.name for r in results):
                    mtime = datetime.fromtimestamp(f.stat().st_mtime)
                    results.append({
                        "filename": f.name,
                        "size_mb": round(f.stat().st_size / (1024 * 1024), 2),
                        "created_at": mtime.strftime("%d/%m/%Y %H:%M:%S"),
                        "location": "Google Drive / Nube",
                    })

    return results

@router.get("/download/{filename}")
def download_backup_file(
    filename: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    if Path(filename).name != filename or not filename.startswith("backup_rrhh_") or not filename.endswith(".zip"):
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    target = BACKUPS_DIR / filename
    if not target.exists():
        # Check Drive path if configured
        drive_path_str = _get_setting(db, "custom_drive_path", "")
        if drive_path_str:
            target = Path(drive_path_str) / filename

    if not target.exists() or not target.is_file() or not valid_archive(target):
        raise HTTPException(status_code=404, detail="Archivo de copia de seguridad no encontrado")

    return FileResponse(
        target,
        media_type="application/zip",
        filename=filename,
    )

