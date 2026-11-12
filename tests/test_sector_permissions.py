from conftest import agent


def test_scope_cannot_be_overridden_and_revokes_immediately(api):
    client, user = api
    a = client.post('/api/employees', json=agent()).json()
    b = client.post('/api/employees', json=agent('32123456', sector='Médicos')).json()
    user.sector_permissions = {'Choferes': 'lectura'}
    assert [e['id'] for e in client.get('/api/employees').json()] == [a['id']]
    assert client.get('/api/employees?sector=Médicos').json() == []
    assert client.get(f"/api/employees/{b['id']}").status_code == 404
    assert client.put(f"/api/employees/{a['id']}", json={'first_name': 'Cambio'}).status_code == 403
    assert client.get('/api/employees/stats').json()['total_employees'] == 1
    user.sector_permissions = {}
    assert client.get('/api/employees').json() == []
    assert client.get(f"/api/employees/{a['id']}").status_code == 404


def test_edit_requires_both_sectors_and_delete_admin(api):
    client, user = api
    a = client.post('/api/employees', json=agent()).json()
    user.sector_permissions = {'Choferes': 'editar', 'Médicos': 'lectura'}
    assert client.put(f"/api/employees/{a['id']}", json={'sector': 'Médicos'}).status_code == 403
    assert client.delete(f"/api/employees/{a['id']}").status_code == 403
    user.sector_permissions['Médicos'] = 'editar'
    assert client.put(f"/api/employees/{a['id']}", json={'sector': 'Médicos'}).status_code == 200


def test_records_reports_and_ai_context_are_scoped(api):
    import io
    from openpyxl import load_workbook
    from app.database import get_db
    from app.routers.ai_assistant import _build_system_context
    client, user = api
    keys = []
    for dni, sector in [('30123456', 'Choferes'), ('32123456', 'Médicos')]:
        emp = client.post('/api/employees', json=agent(dni, sector=sector)).json()
        keys.append(emp['id'])
        assert client.post('/api/overtime', json={'employee_id': emp['id'], 'date': '2026-11-12', 'hours_50': 2}).status_code == 200
        assert client.post('/api/events', data={'employee_id': emp['id'], 'date': '2026-11-12', 'event_type': 'EPP', 'title': 'Entrega'}).status_code == 200
        assert client.post('/api/licenses', data={'employee_id': emp['id'], 'license_type': 'Anual', 'start_date': '2026-11-12', 'end_date': '2026-11-12'}).status_code == 200
    user.sector_permissions = {'Choferes': 'lectura'}
    for route in ['overtime', 'events', 'licenses']:
        data = client.get('/api/' + route).json()
        assert len(data) == 1 and data[0]['employee_id'] == keys[0]
    assert client.get('/api/overtime/summary?period=2026-11').json()['total_period_hours'] == 2
    report = client.get('/api/reports/excel/employees')
    rows = list(load_workbook(io.BytesIO(report.content)).active.values)
    assert len(rows) == 2 and rows[1][0] == '30123456'
    sessions = client.app.dependency_overrides[get_db]()
    try:
        context = _build_system_context(next(sessions), user)
        assert 'Médicos' not in context
    finally:
        sessions.close()


def test_authenticated_files_and_database_permission_revocation(tmp_path, monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.database import Base, get_db
    from app.models.user import User
    from app.models.employee import Employee
    from app.routers import auth, documents, employees, backup, ai_assistant
    from app.security import create_access_token
    engine = create_engine(f"sqlite:///{tmp_path / 'auth.db'}", connect_args={'check_same_thread': False})
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    app = FastAPI()
    for router in [auth.router, documents.router, employees.router, backup.router, ai_assistant.router]:
        app.include_router(router)
    def sessions():
        with factory() as db:
            yield db
    app.dependency_overrides[get_db] = sessions
    monkeypatch.setattr(documents, 'DOCUMENTS_DIR', tmp_path / 'files')
    with factory() as db:
        db.add(User(username='reader', full_name='Reader', hashed_password='unused', role='rrhh', sector_permissions={'Choferes': 'lectura'}))
        db.add_all([Employee(**agent()), Employee(**agent('32123456', sector='Médicos'))])
        db.commit()
    for emp_id in [1, 2]:
        folder = tmp_path / 'files' / str(emp_id)
        folder.mkdir(parents=True)
        (folder / 'note.txt').write_text('private')
    headers = {'Authorization': 'Bearer ' + create_access_token({'sub': 'reader'})}
    with TestClient(app) as client:
        assert client.get('/api/documents/view/1/note.txt').status_code == 401
        assert client.get('/api/documents/view/1/note.txt', headers=headers).status_code == 200
        assert client.get('/api/documents/view/2/note.txt', headers=headers).status_code == 404
        for route in ['/api/backup/config', '/api/backup/list', '/api/ai/status']:
            assert client.get(route, headers=headers).status_code == 403
        with factory() as db:
            db.query(User).first().sector_permissions = {}
            db.commit()
        assert client.get('/api/employees', headers=headers).json() == []
        assert client.get('/api/documents/view/1/note.txt', headers=headers).status_code == 404
    engine.dispose()


def test_permission_migration_is_backed_up_and_idempotent(tmp_path):
    import sqlite3
    from app.permission_migration import migrate_user_permissions
    path = tmp_path / 'old.db'
    with sqlite3.connect(path) as db:
        db.execute('CREATE TABLE users (id INTEGER PRIMARY KEY, role TEXT)')
        db.execute("INSERT INTO users VALUES (1, 'rrhh')")
    backup = migrate_user_permissions(path)
    assert backup.exists()
    with sqlite3.connect(backup) as db:
        assert 'sector_permissions' not in [r[1] for r in db.execute('PRAGMA table_info(users)')]
    with sqlite3.connect(path) as db:
        assert db.execute('SELECT role, sector_permissions FROM users').fetchone() == ('rrhh', None)
    assert migrate_user_permissions(path) is None


def test_invalid_maps_and_last_active_admin_downgrade(tmp_path):
    import pytest
    from fastapi import HTTPException
    from pydantic import ValidationError
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.database import Base
    from app.models.user import User
    from app.schemas.user import UserCreate, UserUpdate
    from app.routers.auth import update_user, delete_user
    for changes in [{'role': 'invented'}, {'sector_permissions': {'Choferes': 'write'}}, {'sector_permissions': {' ': 'editar'}}]:
        with pytest.raises(ValidationError):
            UserCreate(username='new', full_name='New', password='pw', **changes)
    engine = create_engine(f"sqlite:///{tmp_path / 'admins.db'}")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        user = User(username='admin', full_name='Admin', hashed_password='unused', role='admin', is_active=True)
        db.add(user)
        db.commit()
        for changes in [{'role': 'rrhh'}, {'role': 'viewer', 'is_active': False}, {'is_active': False}]:
            with pytest.raises(HTTPException) as failure:
                update_user(user.id, UserUpdate(**changes), db, user)
            assert failure.value.status_code == 400
            assert user.role == 'admin' and user.is_active
    engine.dispose()


def test_legacy_administracion_read_only_and_photo_edit(api):
    client, user = api
    key = client.post('/api/employees', json=agent(sector='Administración')).json()['id']
    user.role = 'administracion'
    assert client.get('/api/employees').status_code == 200
    assert client.put(f'/api/employees/{key}', json={'first_name': 'Cambio'}).status_code == 403
    user.sector_permissions = {'Administración': 'editar'}
    assert client.post(f'/api/employees/{key}/photo', files={'file': ('photo.png', b'photo', 'image/png')}).status_code == 200
    user.sector_permissions = {'Administración': 'lectura'}
    assert client.post(f'/api/employees/{key}/photo', files={'file': ('photo.png', b'photo', 'image/png')}).status_code == 403
