import io
from datetime import date

import pytest
from openpyxl import load_workbook

from conftest import agent
from app.database import get_db
from app.models.employee import Employee


def add_employee(client, **changes):
    sessions = client.app.dependency_overrides[get_db]()
    try:
        db = next(sessions)
        emp = Employee(**agent(**changes))
        db.add(emp)
        db.commit()
        db.refresh(emp)
        return {"id": emp.id}
    finally:
        sessions.close()


def add_event(client, employee_id, day, title='Entrega', event_type='EPP', description='Detalle'):
    response = client.post('/api/events', data=dict(employee_id=employee_id, date=day,
        title=title, event_type=event_type, description=description))
    assert response.status_code == 200
    return response.json()


def test_month_boundaries_and_legacy_filters(api):
    client, _ = api
    emp = add_employee(client, base_operativa='Base Norte')
    for day in ['2026-10-31', '2026-11-01', '2026-11-30', '2026-12-01']:
        add_event(client, emp['id'], day)
    assert len(client.get('/api/events').json()) == 4
    rows = client.get('/api/events?period=2026-11').json()
    assert [row['date'] for row in rows] == ['2026-11-30', '2026-11-01']
    assert rows[0]['employee_sector'] == 'Choferes'
    assert rows[0]['employee_base_operativa'] == 'Base Norte'
    assert client.get('/api/events?period=2026-11&event_type=Otra').json() == []
    assert client.get('/api/events?period=2026-11&employee_id=999').json() == []
    add_event(client, emp['id'], '2028-02-29')
    assert len(client.get('/api/events?period=2028-02').json()) == 1
    add_event(client, emp['id'], '9999-12-31')
    assert len(client.get('/api/events?period=9999-12').json()) == 1


@pytest.mark.parametrize('period', ['', '2026-1', '26-11', '2026-00', '2026-13', '2026-11-01', ' 2026-11', '0000-01', '２０２６-１１'])
def test_invalid_periods(api, period):
    client, _ = api
    for endpoint in ['/api/events', '/api/reports/excel/events']:
        assert client.get(endpoint, params={'period': period}).status_code == 422


def test_export_month_scope_text_and_read_only(api):
    client, user = api
    emp = add_employee(client, legajo='=1+1', base_operativa='=BASE()')
    other = add_employee(client, dni='32123456', sector='Médicos')
    add_event(client, emp['id'], '2026-11-02', '=TITLE()', '=TYPE()', '=DESCRIPTION()')
    add_event(client, emp['id'], '2026-10-31', 'Fuera del mes')
    add_event(client, other['id'], '2026-11-03', 'Fuera del sector')
    assert client.post('/api/overtime', json={'employee_id': emp['id'], 'date': '2026-11-02', 'hours_50': 2, 'reason': 'Solo extra'}).status_code == 200
    before = client.get('/api/events').json()
    user.sector_permissions = {'Choferes': 'lectura'}
    assert len(client.get('/api/events?period=2026-11').json()) == 1
    response = client.get('/api/reports/excel/events?period=2026-11')
    assert response.status_code == 200
    assert 'eventos_2026-11.xlsx' in response.headers['content-disposition']
    sheet = load_workbook(io.BytesIO(response.content)).active
    rows = list(sheet.values)
    assert len(rows) == 2
    record = dict(zip(rows[0], rows[1]))
    assert record['Fecha'] == '02/11/2026'
    assert record['DNI'] == '30123456'
    assert record['Empleado'] == 'Prueba, Ana'
    assert record['Nombre del evento'] == '=TITLE()'
    assert record['Tipo'] == '=TYPE()'
    assert record['Descripción'] == '=DESCRIPTION()'
    assert all(cell.data_type == 's' for cell in sheet[2])
    user.sector_permissions = {}
    assert client.get('/api/events?period=2026-11').json() == []
    assert len(list(load_workbook(io.BytesIO(client.get('/api/reports/excel/events?period=2026-11').content)).active.values)) == 1
    user.sector_permissions = None
    assert client.get('/api/events').json() == before
    assert len(client.get('/api/overtime').json()) == 1


def test_export_defaults_current_month_and_legacy_scope(api):
    client, user = api
    emp = add_employee(client)
    add_event(client, emp['id'], date.today().isoformat())
    user.role = 'choferes'
    response = client.get('/api/reports/excel/events')
    assert len(list(load_workbook(io.BytesIO(response.content)).active.values)) == 2
    user.role = 'medicos'
    assert len(list(load_workbook(io.BytesIO(client.get('/api/reports/excel/events').content)).active.values)) == 1
