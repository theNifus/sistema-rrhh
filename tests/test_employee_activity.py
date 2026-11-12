from conftest import agent
import pytest
from datetime import date
from app.database import get_db
from app.routers.ai_assistant import _build_system_context


def test_inactive_agent_keeps_history_and_notes_but_cannot_receive_new_work(api):
    client, _ = api
    created = client.post('/api/employees', json=agent()).json()
    key = created['id']
    event = {'employee_id':key, 'event_type':'Capacitación', 'title':'Anterior', 'date':'2026-10-19'}
    extra = {'employee_id':key, 'date':'2026-10-19', 'hours_50':2}
    assert client.post('/api/events', data=event).status_code == 200
    assert client.post('/api/overtime', json=extra).status_code == 200
    response = client.put(f'/api/employees/{key}', json={'status':'Inactivo','notes':'Terminó la contingencia.'})
    assert response.status_code == 200
    for route, kwargs in [('events', {'data':event}), ('overtime', {'json':extra})]:
        rejected = client.post(f'/api/{route}', **kwargs)
        assert rejected.status_code == 400, rejected.text
        assert len(client.get(f'/api/{route}', params={'employee_id':key}).json()) == 1
    assert client.get('/api/employees', params={'status':'Activo'}).json() == []
    saved = client.get(f'/api/employees/{key}').json()
    assert saved['notes'] == 'Terminó la contingencia.'
    assert saved['document_number'] == '30123456'
    assert client.put(f'/api/employees/{key}', json={'status':'Activo'}).status_code == 200
    assert client.post('/api/overtime', json=extra).status_code == 200


@pytest.mark.parametrize('status', ['Licencia','Baja','',None])
def test_work_status_has_only_active_and_inactive(api, status):
    client, _ = api
    key = client.post('/api/employees', json=agent()).json()['id']
    assert client.put(f'/api/employees/{key}', json={'status':status}).status_code == 422


def test_leave_is_an_absence_not_an_employment_state(api):
    client, current = api
    current.role = 'admin'
    key = client.post('/api/employees', json=agent()).json()['id']
    today = date.today().isoformat()
    data = {'employee_id':key, 'license_type':'Médica / Enfermedad', 'start_date':today, 'end_date':today}
    assert client.post('/api/licenses', data=data).status_code == 200
    assert client.get(f'/api/employees/{key}').json()['status'] == 'Activo'
    stats = client.get('/api/employees/stats').json()
    assert stats['on_leave_employees'] == 1
    assert stats['active_employees'] == 1
    client.put(f'/api/employees/{key}', json={'status':'Inactivo'})
    assert client.post('/api/licenses', data=data).status_code == 400
    assert len(client.get('/api/licenses', params={'employee_id':key}).json()) == 1
    assert client.get('/api/licenses/active-today').json() == []
    assert client.get('/api/licenses', params={'active_today':True}).json() == []
    sessions = client.app.dependency_overrides[get_db]()
    try:
        context = _build_system_context(next(sessions))
        assert 'Prueba, Ana' not in context
    finally:
        sessions.close()


def test_rrhh_can_register_leave_for_the_selected_active_agent(api):
    client, _ = api
    key = client.post('/api/employees', json=agent()).json()['id']
    response = client.post('/api/licenses', data={'employee_id':key,
        'license_type':'Médica / Enfermedad', 'start_date':'2026-10-19', 'end_date':'2026-10-19'})
    assert response.status_code == 200, response.text
    assert response.json()['employee_id'] == key

