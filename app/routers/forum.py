"""Authenticated general discussion, independent of employee-sector permissions."""
from datetime import timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import and_, func, or_, case
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.forum import ForumTopic, ForumReply, ForumRead, ForumTopicDeletion, utcnow
from app.models.user import User
from app.security import get_current_user, require_roles

router = APIRouter(prefix='/api/forum', tags=['Foro'])


class MessageInput(BaseModel):
    body: str = Field(max_length=10000)

    @field_validator('body')
    @classmethod
    def clean_body(cls, value):
        value = value.strip()
        if not value:
            raise ValueError('El mensaje no puede estar vacío')
        return value


class TopicInput(MessageInput):
    title: str = Field(max_length=160)

    @field_validator('title')
    @classmethod
    def clean_title(cls, value):
        value = value.strip()
        if not value:
            raise ValueError('El título no puede estar vacío')
        return value


class ReadInput(BaseModel):
    last_reply_id: int = Field(ge=0)


def stamp(value):
    return value.replace(tzinfo=timezone.utc).isoformat()


def message_json(item):
    return dict(id=item.id, body=item.body, author_name=item.author_name,
                author_username=item.author_username, created_at=stamp(item.created_at))


def topic_query(db, user):
    count = db.query(func.count(ForumReply.id)).filter(ForumReply.topic_id == ForumTopic.id).correlate(ForumTopic).scalar_subquery()
    unread = db.query(func.count(ForumReply.id)).filter(
        ForumReply.topic_id == ForumTopic.id,
        ForumReply.id > func.coalesce(ForumRead.last_reply_id, 0),
        or_(ForumReply.author_id.is_(None), ForumReply.author_id != user.id),
    ).correlate(ForumTopic, ForumRead).scalar_subquery()
    unread_root = case((ForumRead.id.is_(None), 1), else_=0)
    return db.query(ForumTopic, count.label('reply_count'), (unread + unread_root).label('unread_count')).filter(
        ~ForumTopic.id.in_(db.query(ForumTopicDeletion.topic_id))).outerjoin(
        ForumRead, and_(ForumRead.topic_id == ForumTopic.id, ForumRead.user_id == user.id))


def topic_json(row):
    item, count, unread = row
    return dict(**message_json(item), title=item.title, last_activity_at=stamp(item.last_activity_at), reply_count=count, unread_count=unread)


def require_topic(db, topic_id):
    item = db.get(ForumTopic, topic_id)
    if item is None or db.get(ForumTopicDeletion, topic_id) is not None:
        raise HTTPException(404, 'Tema no encontrado')
    return item


def acknowledge(db, topic_id, user_id, cursor):
    statement = insert(ForumRead).values(topic_id=topic_id, user_id=user_id, last_reply_id=cursor)
    db.execute(statement.on_conflict_do_update(index_elements=['topic_id', 'user_id'], set_={
        'last_reply_id': func.max(ForumRead.last_reply_id, statement.excluded.last_reply_id)}))


@router.get('/topics')
def topics(offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    rows = topic_query(db, user).order_by(ForumTopic.last_activity_at.desc(), ForumTopic.id.desc()).offset(offset).limit(limit).all()
    return dict(items=[topic_json(row) for row in rows], total=db.query(ForumTopic).filter(~ForumTopic.id.in_(db.query(ForumTopicDeletion.topic_id))).count(), offset=offset, limit=limit)


@router.get('/unread')
def unread(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    counts = topic_query(db, user).subquery()
    row = db.query(func.count().filter(counts.c.unread_count > 0), func.coalesce(func.sum(counts.c.unread_count), 0)).select_from(counts).one()
    return dict(topics=row[0], messages=row[1])


@router.post('/topics', status_code=201)
def create_topic(data: TopicInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    now = utcnow()
    topic = ForumTopic(**data.model_dump(), author_id=user.id, author_name=user.full_name, author_username=user.username, created_at=now, last_activity_at=now)
    db.add(topic)
    db.flush()
    acknowledge(db, topic.id, user.id, 0)
    db.commit()
    return topic_json(topic_query(db, user).filter(ForumTopic.id == topic.id).one())


@router.get('/topics/{topic_id}')
def detail(topic_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    require_topic(db, topic_id)
    row = topic_query(db, user).filter(ForumTopic.id == topic_id).first()
    if row is None:
        raise HTTPException(404, 'Tema no encontrado')
    result = topic_json(row)
    replies = db.query(ForumReply).filter_by(topic_id=topic_id).order_by(ForumReply.created_at, ForumReply.id).all()
    return dict(**result, replies=[message_json(reply) for reply in replies], last_reply_id=max((reply.id for reply in replies), default=0))


@router.post('/topics/{topic_id}/replies', status_code=201)
def reply(topic_id: int, data: MessageInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    require_topic(db, topic_id)
    now = utcnow()
    item = ForumReply(topic_id=topic_id, body=data.body, author_id=user.id, author_name=user.full_name, author_username=user.username, created_at=now)
    db.add(item)
    # Update atomically so concurrent replies cannot move last activity backwards.
    changed = db.query(ForumTopic).filter(ForumTopic.id == topic_id, ~ForumTopic.id.in_(db.query(ForumTopicDeletion.topic_id))).update({ForumTopic.last_activity_at: func.max(ForumTopic.last_activity_at, now)})
    if not changed:
        db.rollback()
        raise HTTPException(404, 'Tema no encontrado')
    db.commit()
    return message_json(item)


@router.delete('/topics/{topic_id}')
def delete_topic(topic_id: int, db: Session = Depends(get_db), user: User = Depends(require_roles(['admin']))):
    require_topic(db, topic_id)
    # Preserve IDs so open readers cannot accidentally reply to a different, reused topic.
    result = db.execute(insert(ForumTopicDeletion).values(topic_id=topic_id).on_conflict_do_nothing(index_elements=['topic_id']))
    if not result.rowcount:
        db.rollback()
        raise HTTPException(404, 'Tema no encontrado')
    db.commit()
    return {'message':'Tema eliminado del foro'}


@router.post('/topics/{topic_id}/read')
def read(topic_id: int, data: ReadInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    require_topic(db, topic_id)
    # A cursor must belong to this topic; never accept a future/global reply ID.
    if data.last_reply_id and not db.query(ForumReply.id).filter_by(topic_id=topic_id, id=data.last_reply_id).first():
        raise HTTPException(422, 'Respuesta no válida para este tema')
    acknowledge(db, topic_id, user.id, data.last_reply_id)
    db.commit()
    cursor = db.query(ForumRead.last_reply_id).filter_by(topic_id=topic_id, user_id=user.id).scalar()
    return dict(last_reply_id=cursor)
