import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
STORAGE_DIR = BASE_DIR / "storage"
DOCUMENTS_DIR = STORAGE_DIR / "documents"
TEMP_DIR = STORAGE_DIR / "temp"
BACKUPS_DIR = BASE_DIR / "backups"

# Ensure all critical folders exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
STORAGE_DIR.mkdir(parents=True, exist_ok=True)
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)
BACKUPS_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_URL = f"sqlite:///{DATA_DIR / 'rrhh.db'}"

SECRET_KEY = os.environ.get("RRHH_SECRET_KEY", "rrhh-super-secret-key-antigravity-local-2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days session

APP_TITLE = "Sistema de Gestión y Consulta de RRHH"
APP_VERSION = "1.0.0"

