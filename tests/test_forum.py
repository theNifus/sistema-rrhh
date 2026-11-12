import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.models.user import User
from app.models import forum as forum_models
from app.routers import forum
from app.security import create_access_token


@pytest.fixture
def board(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'forum.db'}", connect_args={"check_same_thread": False})
    @event.listens_for(engine, 'connect')
    def enable_fk(conn, _):
        conn.execute('PRAGMA foreign_keys=ON')
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    with factory() as db:
        db.add_all([User(username=name, full_name=name.title(), hashed_password='unused', role='viewer', sector_permissions={}) for name in ('ana', 'bob')])
        db.commit()
    app = FastAPI()
    app.include_router(forum.router)
    def session():
        with factory() as db:
            yield db
    app.dependency_overrides[get_db] = session
    with TestClient(app) as client:
        yield client, factory
    engine.dispose()


def auth(name):
    return {'Authorization': 'Bearer ' + create_access_token({'sub': name})}


def test_auth_and_revocation(board):
    client, factory = board
    assert client.get('/api/forum/topics').status_code == 401
    assert client.post('/api/forum/topics', json={'title':'t', 'body':'b'}).status_code == 401
    with factory() as db:
        db.query(User).filter_by(username='ana').first().is_active = False
        db.commit()
    assert client.get('/api/forum/unread', headers=auth('ana')).status_code == 401


def test_only_admin_can_delete_topic_and_its_replies(board):
    client, factory = board
    tid = client.post('/api/forum/topics', json={'title':'Tema', 'body':'Mensaje'}, headers=auth('ana')).json()['id']
    client.post(f'/api/forum/topics/{tid}/replies', json={'body':'Respuesta'}, headers=auth('bob'))
    client.post(f'/api/forum/topics/{tid}/read', json={'last_reply_id':0}, headers=auth('bob'))
    assert client.delete(f'/api/forum/topics/{tid}').status_code == 401
    assert client.delete(f'/api/forum/topics/{tid}', headers=auth('ana')).status_code == 403
    assert client.delete(f'/api/forum/topics/{tid}', headers=auth('bob')).status_code == 403
    assert client.get(f'/api/forum/topics/{tid}', headers=auth('ana')).status_code == 200
    with factory() as db:
        db.query(User).filter_by(username='bob').one().role = 'admin'
        db.commit()
    assert client.delete(f'/api/forum/topics/{tid}', headers=auth('bob')).status_code == 200
    assert client.get(f'/api/forum/topics/{tid}', headers=auth('ana')).status_code == 404
    assert client.get('/api/forum/unread', headers=auth('ana')).json() == {'topics':0,'messages':0}
    with factory() as db:
        assert db.get(forum_models.ForumTopicDeletion, tid) is not None
    assert client.get('/api/forum/topics', headers=auth('ana')).json()['total'] == 0
    newer = client.post('/api/forum/topics', json={'title':'Nuevo', 'body':'Nuevo tema'}, headers=auth('ana')).json()
    assert newer['id'] != tid
    assert client.post(f'/api/forum/topics/{tid}/replies', json={'body':'No debe entrar'}, headers=auth('ana')).status_code == 404
    assert client.delete(f'/api/forum/topics/{tid}', headers=auth('bob')).status_code == 404


def test_general_board_unread_and_ack_race(board):
    client, _ = board
    def post(path, data, name='ana'):
        result = client.post('/api/forum' + path, json=data, headers=auth(name))
        assert result.status_code in (200, 201), result.text
        return result.json()
    topic = post('/topics', {'title':'  Tema  ', 'body':' Mensaje ', 'author_name':'Fake'})
    assert topic['author_name'] == 'Ana'
    assert topic['title'] == 'Tema'
    assert topic['created_at'].endswith(('+00:00', 'Z'))
    tid = topic['id']
    assert client.get('/api/forum/unread', headers=auth('bob')).json() == {'topics':1, 'messages':1}
    post(f'/topics/{tid}/read', {'last_reply_id':0}, 'bob')
    first = post(f'/topics/{tid}/replies', {'body':'Primera'})
    detail = client.get(f'/api/forum/topics/{tid}', headers=auth('bob')).json()
    assert detail['last_reply_id'] == first['id']
    post(f'/topics/{tid}/replies', {'body':'Segunda'})
    post(f'/topics/{tid}/read', {'last_reply_id':detail['last_reply_id']}, 'bob')
    post(f'/topics/{tid}/read', {'last_reply_id':0}, 'bob')
    assert client.get('/api/forum/unread', headers=auth('bob')).json() == {'topics':1, 'messages':1}
    assert client.get('/api/forum/unread', headers=auth('ana')).json() == {'topics':0, 'messages':0}
    assert client.get('/api/forum/topics', headers=auth('bob')).json()['items'][0]['reply_count'] == 2


def test_sort_validation_and_historical_author(board):
    client, factory = board
    def topic(title):
        return client.post('/api/forum/topics', json={'title':title, 'body':'<script>text</script>'}, headers=auth('ana')).json()
    older, newer = topic('Uno'), topic('Dos')
    client.post(f"/api/forum/topics/{older['id']}/replies", json={'body':'Respuesta'}, headers=auth('bob'))
    listing = client.get('/api/forum/topics?limit=1', headers=auth('bob')).json()
    assert listing['total'] == 2 and listing['items'][0]['id'] == older['id']
    for payload in ({'title':' ', 'body':'b'}, {'title':'x'*161, 'body':'b'}, {'title':'x', 'body':' '}):
        assert client.post('/api/forum/topics', json=payload, headers=auth('bob')).status_code == 422
    assert client.get('/api/forum/topics?offset=-1', headers=auth('bob')).status_code == 422
    with factory() as db:
        db.delete(db.query(User).filter_by(username='ana').one())
        db.commit()
    detail = client.get(f"/api/forum/topics/{older['id']}", headers=auth('bob')).json()
    assert detail['author_name'] == 'Ana' and detail['author_username'] == 'ana'
    assert detail['body'] == '<script>text</script>'


def test_own_reply_does_not_consume_unseen_siblings(board):
    client, _ = board
    tid = client.post('/api/forum/topics', json={'title':'Tema', 'body':'Raíz'}, headers=auth('ana')).json()['id']
    first = client.post(f'/api/forum/topics/{tid}/replies', json={'body':'De Bob'}, headers=auth('bob')).json()
    own = client.post(f'/api/forum/topics/{tid}/replies', json={'body':'De Ana'}, headers=auth('ana')).json()
    assert client.get('/api/forum/unread', headers=auth('ana')).json() == {'topics':1, 'messages':1}
    assert client.post(f'/api/forum/topics/{tid}/read', json={'last_reply_id':own['id'] + 100}, headers=auth('ana')).status_code == 422
    client.post(f'/api/forum/topics/{tid}/read', json={'last_reply_id':own['id']}, headers=auth('ana'))
    client.post(f'/api/forum/topics/{tid}/read', json={'last_reply_id':first['id']}, headers=auth('ana'))
    assert client.get('/api/forum/unread', headers=auth('ana')).json() == {'topics':0, 'messages':0}
    for method, path, payload in [('get', f'/topics/{tid}', None), ('get', '/unread', None), ('post', f'/topics/{tid}/read', {'last_reply_id':0}), ('post', f'/topics/{tid}/replies', {'body':'x'})]:
        kwargs = {'json':payload} if payload is not None else {}
        assert getattr(client, method)('/api/forum' + path, **kwargs).status_code == 401
