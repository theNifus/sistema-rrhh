from app.routers.auth import router as auth_router
from app.routers.employees import router as employees_router
from app.routers.licenses import router as licenses_router
from app.routers.documents import router as documents_router
from app.routers.overtime import router as overtime_router
from app.routers.events import router as events_router
from app.routers.reports import router as reports_router
from app.routers.backup import router as backup_router
from app.routers.ai_assistant import router as ai_assistant_router

__all__ = [
    "auth_router",
    "employees_router",
    "licenses_router",
    "documents_router",
    "overtime_router",
    "events_router",
    "reports_router",
    "backup_router",
    "ai_assistant_router",
]

