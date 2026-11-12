from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.models import employee, event as event_model, overtime, license, document, user
from app.routers import employees, events, reports, licenses, overtime as overtime_routes
from app.security import get_current_user


@pytest.fixture
def api(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread": False})
    @event.listens_for(engine, 'connect')
    def foreign_keys(conn, _):
        conn.execute('PRAGMA foreign_keys=ON')
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    app = FastAPI()
    for router in (employees.router, events.router, overtime_routes.router, reports.router, licenses.router):
        app.include_router(router)
    current = SimpleNamespace(role='rrhh', full_name='RRHH de prueba')
    def db_session():
        with factory() as session:
            yield session
    app.dependency_overrides[get_db] = db_session
    app.dependency_overrides[get_current_user] = lambda: current
    monkeypatch.setattr(employees, 'DOCUMENTS_DIR', tmp_path / 'documents')
    with TestClient(app) as client:
        yield client, current
    engine.dispose()


def agent(dni='30123456', **changes):
    data = dict(document_number=dni, first_name='Ana', last_name='Prueba',
                job_title='Chofer', department='SIES VI', sector='Choferes')
    data.update(changes)
    return data

