import os
import shutil
import zipfile
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.config import BASE_DIR, DATA_DIR, STORAGE_DIR, DOCUMENTS_DIR, BACKUPS_DIR
from app.models.setting import SystemSetting
from app.models.employee import Employee
from app.models.document import EmployeeDocument
from app.models.user import User
from app.security import get_current_user, require_roles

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
    current_user: User = Depends(get_current_user),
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
    backups = sorted(BACKUPS_DIR.glob("backup_rrhh_*.zip"), key=lambda f: f.stat().st_mtime, reverse=True)
    last_backup = None
    if backups:
        last_f = backups[0]
        last_backup = {
            "filename": last_f.name,
            "size_mb": round(last_f.stat().st_size / (1024 * 1024), 2),
            "date": datetime.fromtimestamp(last_f.stat().st_mtime).isoformat(),
        }

    return {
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
    current_user: User = Depends(require_roles(["admin", "operator"])),
):
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"backup_rrhh_{timestamp}.zip"
    backup_path = BACKUPS_DIR / backup_filename

    db_path = DATA_DIR / "rrhh.db"
    if not db_path.exists():
        raise HTTPException(status_code=400, detail="Base de datos no encontrada para respaldar")

    manifest = {
        "version": "1.0.0",
        "created_at": datetime.utcnow().isoformat(),
        "created_by": current_user.full_name,
        "employees_count": db.query(Employee).count(),
        "documents_count": db.query(EmployeeDocument).count(),
    }

    try:
        with zipfile.ZipFile(backup_path, "w", zipfile.ZIP_DEFLATED) as zf:
            # 1. Database file
            zf.write(db_path, arcname="rrhh.db")
            
            # 2. Manifest file
            zf.writestr("manifest.json", json.dumps(manifest, indent=2))
            
            # 3. Documents folder
            if DOCUMENTS_DIR.exists():
                for root, _, files in os.walk(DOCUMENTS_DIR):
                    for file in files:
                        full_f_path = Path(root) / file
                        rel_path = full_f_path.relative_to(STORAGE_DIR)
                        zf.write(full_f_path, arcname=str(Path("storage") / rel_path))

        file_size_mb = round(backup_path.stat().st_size / (1024 * 1024), 2)

        # Check if Google Drive path is configured and copy there
        drive_path_str = _get_setting(db, "custom_drive_path", "")
        copied_to_drive = False
        drive_destination = ""
        if drive_path_str:
            drive_dir = Path(drive_path_str)
            if drive_dir.exists() and drive_dir.is_dir():
                try:
                    drive_target_file = drive_dir / backup_filename
                    shutil.copy2(backup_path, drive_target_file)
                    copied_to_drive = True
                    drive_destination = str(drive_target_file)
                except Exception as e:
                    drive_destination = f"Error al copiar a Drive: {str(e)}"

        return {
            "message": "Copia de seguridad generada con éxito",
            "filename": backup_filename,
            "size_mb": file_size_mb,
            "local_path": str(backup_path),
            "copied_to_drive": copied_to_drive,
            "drive_destination": drive_destination,
        }

    except Exception as e:
        if backup_path.exists():
            backup_path.unlink()
        raise HTTPException(status_code=500, detail=f"Error creando el archivo de backup: {str(e)}")

@router.get("/list")
def list_backups(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    results = []
    for f in sorted(BACKUPS_DIR.glob("backup_rrhh_*.zip"), key=lambda x: x.stat().st_mtime, reverse=True):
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
            for f in sorted(drive_dir.glob("backup_rrhh_*.zip"), key=lambda x: x.stat().st_mtime, reverse=True):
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
    target = BACKUPS_DIR / filename
    if not target.exists():
        # Check Drive path if configured
        drive_path_str = _get_setting(db, "custom_drive_path", "")
        if drive_path_str:
            target = Path(drive_path_str) / filename

    if not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="Archivo de copia de seguridad no encontrado")

    return FileResponse(
        target,
        media_type="application/zip",
        filename=filename,
    )
