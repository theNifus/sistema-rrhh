import os
import hashlib
import re
import sys
import socket
import webbrowser
import threading
import time
from pathlib import Path
import uvicorn
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware

from app.config import APP_TITLE, APP_VERSION, BASE_DIR
from app.init_db import init_database
from app.backup_service import start_backup_scheduler, stop_backup_scheduler
from app.routers.configuration import router as configuration_router
from app.routers.forum import router as forum_router
from app.routers import (
    auth_router,
    employees_router,
    licenses_router,
    documents_router,
    overtime_router,
    events_router,
    reports_router,
    backup_router,
    ai_assistant_router,
)

app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description="Sistema de RRHH con Soporte Multi-Base, Sectores Operativos y Asistente IA Google Gemini",
)

# CORS Middleware (permite conexiones desde otras computadoras de la red)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth_router)
app.include_router(employees_router)
app.include_router(licenses_router)
app.include_router(documents_router)
app.include_router(overtime_router)
app.include_router(events_router)
app.include_router(reports_router)
app.include_router(backup_router)
app.include_router(ai_assistant_router)
app.include_router(configuration_router)
app.include_router(forum_router)

# Static and Templates
static_dir = BASE_DIR / "app" / "static"
templates_dir = BASE_DIR / "app" / "templates"

if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

@app.on_event("startup")
def on_startup():
    init_database()
    start_backup_scheduler()

@app.on_event("shutdown")
def on_shutdown():
    stop_backup_scheduler()

@app.get("/", response_class=HTMLResponse)
def read_root():
    index_file = templates_dir / "index.html"
    if index_file.exists():
        with open(index_file, "r", encoding="utf-8") as f:
            html = f.read()
        # A changed asset gets a new URL, avoiding mixed old JS and new forms.
        def version_asset(match):
            url = match.group(1)
            asset = static_dir / url.removeprefix('/static/')
            if not asset.is_file():
                return match.group(0)
            version = hashlib.sha256(asset.read_bytes()).hexdigest()[:16]
            return f'"{url}?v={version}"'
        html = re.sub(r'"(/static/[^"?]+)"', version_asset, html)
        return HTMLResponse(content=html, headers={"Cache-Control": "no-store"})
    return HTMLResponse("<h1>Sistema RRHH inicializando...</h1>")

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def open_browser():
    time.sleep(1.2)
    webbrowser.open("http://localhost:8000")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    local_ip = get_local_ip()

    print("=" * 70)
    print(f"🚀 {APP_TITLE} v{APP_VERSION}")
    print("=" * 70)
    print(f"💻 Acceso en esta PC:            http://localhost:{port}")
    print(f"🌐 Acceso desde otras oficinas:   http://{local_ip}:{port}")
    print("-" * 70)
    print("👤 Usuarios por sector predeterminados:")
    print("   • Administrador:  admin / admin123")
    print("   • RRHH:           rrhh / rrhh123")
    print("   • Choferes:       choferes / chofer123")
    print("   • Médicos:        medicos / medico123")
    print("   • Enfermeros:     enfermeros / enfermero123")
    print("   • Radioperadores: radio / radio123")
    print("   • Administración: adminis / adminis123")
    print("=" * 70)

    # Launch browser automatically
    threading.Thread(target=open_browser, daemon=True).start()

    # Escucha en 0.0.0.0 para que otras PCs de la red local u oficinas puedan ingresar
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)


