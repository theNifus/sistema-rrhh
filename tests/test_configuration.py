from types import SimpleNamespace
from io import BytesIO
from datetime import date
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from PIL import Image
from app.database import Base, get_db
from app.security import get_current_user
from app.models.user import User
from app.models.employee import Employee
from app.models.event import EmployeeEvent
from app.routers import configuration

@pytest.fixture
def config_api(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'config.db'}", connect_args={'check_same_thread': False})
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    app = FastAPI()
    app.include_router(configuration.router)
    current = SimpleNamespace(role='admin')
    def db_session():
        with factory() as db:
            yield db
    app.dependency_overrides[get_db] = db_session
    app.dependency_overrides[get_current_user] = lambda: current
    monkeypatch.setattr(configuration, 'BRANDING_DIR', tmp_path / 'branding')
    with TestClient(app) as client:
        yield client, current, factory, app
    engine.dispose()

def test_appearance_safe_and_admin(config_api):
    client, current, _, app = config_api
    assert client.get('/api/configuration/appearance').json() == {'theme':'azul', 'logo_url':'/static/images/default-logo.png', 'company_name':'RRHH Operativo'}
    assert client.put('/api/configuration/appearance', json={'theme':'verde'}).json()['theme'] == 'verde'
    assert client.put('/api/configuration/appearance', json={'theme':'evil'}).status_code == 422
    current.role = 'viewer'
    assert client.put('/api/configuration/appearance', json={'theme':'azul'}).status_code == 403
    app.dependency_overrides.pop(get_current_user)
    assert client.get('/api/configuration/appearance').status_code == 200
    assert client.get('/api/configuration/bases').status_code == 401

def test_modifying_base_preserves_assignments_and_history(config_api):
    client, _, factory, _ = config_api
    with factory() as db:
        employee = Employee(document_number='30123456', first_name='Ana', last_name='Prueba', job_title='Chofer', department='SIES', base_operativa='Hospital')
        db.add(employee)
        db.flush()
        key = employee.id
        db.add(EmployeeEvent(employee_id=key, event_type='Capacitación', title='Historia conservada', date=date(2026, 1, 1)))
        db.add(User(username='assigned', full_name='Asignado', hashed_password='x', base_operativa=' hospital '))
        db.commit()
    base = next(b for b in client.get('/api/configuration/bases').json() if b['name'] == 'Hospital')
    result = client.put(f"/api/configuration/bases/{base['id']}", json={'name':'Central', 'location':'Calle 123', 'observations':'Portón lateral'})
    assert result.status_code == 200
    assert result.json()['id'] == base['id']
    assert result.json()['location'] == 'Calle 123'
    assert result.json()['observations'] == 'Portón lateral'
    assert client.delete(f"/api/configuration/bases/{base['id']}").status_code == 409
    with factory() as db:
        assert db.get(Employee, key).base_operativa == 'Central'
        assert db.query(User).one().base_operativa == 'Central'
        assert db.query(EmployeeEvent).one().employee_id == key
    catalog = client.get('/api/configuration/bases').json()
    assert not any(b['name'].casefold() == 'hospital' for b in catalog)
    assert client.post('/api/configuration/bases', json={'name':' CENTRAL '}).status_code == 409
    assert client.post('/api/configuration/bases', json={'name':'Todas'}).status_code == 422


def test_base_modification_requires_admin_and_unique_name(config_api):
    client, current, _, _ = config_api
    catalog = client.get('/api/configuration/bases').json()
    first, second = catalog[:2]
    current.role = 'viewer'
    assert client.put(f"/api/configuration/bases/{first['id']}", json={'name':'Privada'}).status_code == 403
    current.role = 'admin'
    assert client.put(f"/api/configuration/bases/{first['id']}", json={'name':second['name'].lower()}).status_code == 409
    assert client.get(f"/api/configuration/bases/{first['id']}").json()['name'] == first['name']
    assert client.put('/api/configuration/bases/missing', json={'name':'Privada'}).status_code == 404


def test_logo_validation_replacement_and_reset(config_api):
    client, _, _, _ = config_api
    assert client.post('/api/configuration/logo', files={'file':('x.png',b'not image','image/png')}).status_code == 422
    assert client.post('/api/configuration/logo', files={'file':('x.png',b'x'*(2*1024*1024+1),'image/png')}).status_code == 413
    stream = BytesIO()
    Image.new('RGB', (20,20)).save(stream, 'PNG')
    result = client.post('/api/configuration/logo', files={'file':('x.png',stream.getvalue(),'image/png')})
    assert result.status_code == 200
    url = result.json()['logo_url']
    assert client.get(url).status_code == 200
    assert client.get('/api/configuration/logo/unrelated.png').status_code == 404
    assert client.delete('/api/configuration/logo').json()['logo_url'].endswith('default-logo.png')
    assert client.get(url).status_code == 404


def test_deleted_default_base_does_not_reseed(config_api):
    client, _, _, _ = config_api
    base = client.get('/api/configuration/bases').json()[0]
    assert client.delete(f"/api/configuration/bases/{base['id']}").status_code == 200
    assert not any(b['name'] == base['name'] for b in client.get('/api/configuration/bases').json())


def test_sector_catalog_contains_permission_keys(config_api):
    client, current, factory, _ = config_api
    with factory() as db:
        user = User(username='sector', full_name='Catalog', hashed_password='x', sector='Logística')
        if hasattr(User, 'sector_permissions'):
            user.sector_permissions = {'Especial': 'lectura'}
        db.add(user)
        db.commit()
    current.role = 'viewer'
    sectors = client.get('/api/configuration/sectors').json()
    assert {'Logística', 'Maestranza', 'Técnicos'} <= set(sectors)
    if hasattr(User, 'sector_permissions'):
        assert 'Especial' in sectors


def test_base_details_delete_and_no_reappearance(config_api):
    client, current, _, _ = config_api
    payload = {'name':'  Base Norte  ', 'location':'Av. Central 123', 'observations':'Ingreso por portón lateral'}
    response = client.post('/api/configuration/bases', json=payload)
    assert response.status_code == 201
    base = response.json()
    assert base['name'] == 'Base Norte'
    assert base['location'] == payload['location']
    assert base['observations'] == payload['observations']
    assert client.get(f"/api/configuration/bases/{base['id']}").json() == base
    current.role = 'viewer'
    assert client.delete(f"/api/configuration/bases/{base['id']}").status_code == 403
    current.role = 'admin'
    assert client.delete(f"/api/configuration/bases/{base['id']}").status_code == 200
    assert client.get(f"/api/configuration/bases/{base['id']}").status_code == 404
    assert not any(b['id'] == base['id'] for b in client.get('/api/configuration/bases').json())
    assert client.delete(f"/api/configuration/bases/{base['id']}").status_code == 404


def test_base_in_use_cannot_be_deleted(config_api):
    client, _, factory, _ = config_api
    base = client.post('/api/configuration/bases', json={'name':'Base en uso'}).json()
    with factory() as db:
        db.add(User(username='assigned', full_name='Asignado', hashed_password='x', base_operativa=base['name']))
        db.commit()
    blocked = client.delete(f"/api/configuration/bases/{base['id']}")
    assert blocked.status_code == 409
    assert 'cuenta' in blocked.json()['detail'].lower()
    assert 'assigned' in blocked.json()['detail']
    with factory() as db:
        assert db.query(User).one().base_operativa == base['name']
        db.query(User).one().base_operativa = 'Todas'
        db.commit()
    assert client.delete(f"/api/configuration/bases/{base['id']}").status_code == 200


@pytest.mark.parametrize('assigned_name', ['  Base Norte  ', 'base norte', '\tBase Norte\n'])
def test_legacy_base_reference_blocks_delete(config_api, assigned_name):
    client, _, factory, _ = config_api
    base = client.post('/api/configuration/bases', json={'name':'Base Norte'}).json()
    with factory() as db:
        db.add(User(username='legacy', full_name='Histórico', hashed_password='x', base_operativa=assigned_name))
        db.commit()
    assert client.delete(f"/api/configuration/bases/{base['id']}").status_code == 409
    assert any(b['id'] == base['id'] for b in client.get('/api/configuration/bases').json())


def test_base_selection_rejects_inactive_and_none(config_api):
    client, _, factory, _ = config_api
    base = client.get('/api/configuration/bases').json()[0]
    with factory() as db:
        configuration.ensure_base_available(db, base['name'])
    with factory() as db:
        catalog = configuration._bases(db)
        next(b for b in catalog if b['id'] == base['id'])['active'] = False
        configuration._write(db, 'operating_bases', catalog)
        db.commit()
    with factory() as db:
        for name in (base['name'], None, 'Desconocida'):
            with pytest.raises(HTTPException) as error:
                configuration.ensure_base_available(db, name)
            assert error.value.status_code == 422
        configuration.ensure_base_available(db, base['name'], allow_existing=base['name'])


def test_company_name_persists_independently_and_requires_admin(config_api):
    client, current, _, _ = config_api
    assert client.put('/api/configuration/appearance', json={'company_name':'  Mi empresa  '}).json()['company_name'] == 'Mi empresa'
    assert client.put('/api/configuration/appearance', json={'theme':'verde'}).json()['company_name'] == 'Mi empresa'
    assert client.get('/api/configuration/appearance').json()['theme'] == 'verde'
    for name in ['', '   ', 'x'*101, None]:
        assert client.put('/api/configuration/appearance', json={'company_name':name}).status_code == 422
    current.role = 'viewer'
    assert client.put('/api/configuration/appearance', json={'company_name':'Otra'}).status_code == 403
    assert client.get('/api/configuration/appearance').json()['company_name'] == 'Mi empresa'
