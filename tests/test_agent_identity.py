from datetime import date, timedelta
import pytest
from conftest import agent
from io import BytesIO
from openpyxl import load_workbook


def test_multiple_agents_can_be_created_without_legajo(api):
    client, _ = api
    for dni in ('30123456', '30123457'):
        result = client.post('/api/employees', json=agent(dni))
        assert result.status_code == 200, result.text
        assert result.json()['legajo'] is None


def test_dni_is_normalized_and_unique(api):
    client, _ = api
    assert client.post('/api/employees', json=agent('30.123.456', legajo='A')).json()['document_number'] == '30123456'
    assert client.post('/api/employees', json=agent('30123456', legajo='B')).status_code == 400


@pytest.mark.parametrize('dni', ['', ' ', 'ABC12345', '20123456789', None])
def test_invalid_dni_is_rejected(api, dni):
    client, _ = api
    assert client.post('/api/employees', json=agent(dni, legajo='A')).status_code == 422


def test_office_fields_and_driver_expiry_survive_save_and_edit(api):
    client, _ = api
    expiry = (date.today() + timedelta(days=20)).isoformat()
    result = client.post('/api/employees', json=agent(legajo='A',
        employment_condition='PLANTA_PERMANENTE', legal_regime='10430',
        recognized_seniority_date='2008-03-01', professional_license_expiry=expiry))
    assert result.status_code == 200, result.text
    key = result.json()['id']
    assert result.json().get('recognized_seniority_date') == '2008-03-01'
    edited = client.put(f'/api/employees/{key}', json={'phone': '1122334455'})
    assert edited.status_code == 200
    saved = client.get(f'/api/employees/{key}').json()
    assert saved['legal_regime'] == '10430'
    assert saved['employment_condition'] == 'PLANTA_PERMANENTE'
    alerts = client.get('/api/employees/stats').json()['expiring_professional_licenses']
    assert alerts[0]['expiry_date'] == expiry


def test_history_remains_attached_after_legajo_changes(api):
    client, _ = api
    response = client.post('/api/employees', json=agent(legajo='A'))
    assert response.status_code == 200, response.text
    key = response.json()['id']
    ev = client.post('/api/events', data={'employee_id': key, 'event_type': 'Capacitación',
        'title': 'Práctica', 'date': '2026-10-19'})
    assert ev.status_code == 200, ev.text
    ot = client.post('/api/overtime', json={'employee_id':key, 'date':'2026-10-19', 'hours_50': 2})
    assert ot.status_code == 200, ot.text
    for new_legajo in ('B', None):
        changed = client.put(f'/api/employees/{key}', json={'legajo':new_legajo})
        assert changed.status_code == 200, changed.text
        for route in ('events', 'overtime'):
            rows = client.get(f'/api/{route}', params={'employee_id':key}).json()
            assert len(rows) == 1
            assert rows[0]['employee_id'] == key
            assert rows[0].get('employee_dni') == '30123456'
    assert client.get('/api/employees', params={'q':'30123456'}).json()[0]['id'] == key


def test_viewer_cannot_create_agents_or_novelties(api):
    client, current = api
    result = client.post('/api/employees', json=agent(legajo='A'))
    key = result.json()['id']
    current.role = 'viewer'
    assert client.post('/api/employees', json=agent('30123457', legajo='B')).status_code == 403
    assert client.post('/api/events', data={'employee_id':key,'event_type':'EPP','title':'Entrega','date':'2026-10-19'}).status_code == 403
    assert client.post('/api/overtime', json={'employee_id':key,'date':'2026-10-19','hours_50':2}).status_code == 403


def test_reports_identify_agents_by_dni_without_legajo(api):
    client, _ = api
    result = client.post('/api/employees', json=agent())
    assert result.status_code == 200
    client.post('/api/overtime', json={'employee_id':result.json()['id'],'date':'2026-10-19','hours_50':2})
    for route in ('employees', 'overtime?period=2026-10'):
        report = client.get(f'/api/reports/excel/{route}')
        assert report.status_code == 200
        sheet = load_workbook(BytesIO(report.content), read_only=True).active
        rows = list(sheet.values)
        index = rows[0].index('DNI')
        assert rows[1][index] == '30123456'


def test_overtime_export_uses_total_without_pay_rates(api):
    client, _ = api
    key = client.post('/api/employees', json=agent()).json()['id']
    client.post('/api/overtime', json={'employee_id':key, 'date':'2026-10-19',
        'hours_50':2, 'hours_100':3, 'reason':'Cobertura'})
    response = client.get('/api/reports/excel/overtime', params={'period':'2026-10'})
    assert response.status_code == 200
    rows = list(load_workbook(BytesIO(response.content)).active.values)
    assert rows[0][-2:] == ('Horas', 'Observaciones')
    assert rows[1][-2:] == (5, 'Cobertura')
    assert not any('%' in str(cell) for cell in rows[0])


def test_html_versions_static_assets_and_disables_cache(api):
    import hashlib
    from pathlib import Path
    client, _ = api
    from main import read_root
    response = read_root()
    assert response.headers['cache-control'] == 'no-store'
    source = Path('app/static/js/app.js').read_bytes()
    version = hashlib.sha256(source).hexdigest()[:16]
    assert f'/static/js/app.js?v={version}' in response.body.decode('utf-8')

