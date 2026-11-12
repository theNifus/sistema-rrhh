"""General forum, with historical author snapshots and per-account read cursors."""
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, UniqueConstraint
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class ForumTopic(Base):
    __tablename__ = 'forum_topics'
    id = Column(Integer, primary_key=True)
    title = Column(String(160), nullable=False)
    body = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    author_name = Column(String(100), nullable=False)
    author_username = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    last_activity_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)


class ForumReply(Base):
    __tablename__ = 'forum_replies'
    id = Column(Integer, primary_key=True)
    topic_id = Column(Integer, ForeignKey('forum_topics.id', ondelete='CASCADE'), nullable=False, index=True)
    body = Column(Text, nullable=False)
    author_id = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    author_name = Column(String(100), nullable=False)
    author_username = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)


class ForumRead(Base):
    __tablename__ = 'forum_reads'
    __table_args__ = (UniqueConstraint('topic_id', 'user_id'),)
    id = Column(Integer, primary_key=True)
    topic_id = Column(Integer, ForeignKey('forum_topics.id', ondelete='CASCADE'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    last_reply_id = Column(Integer, nullable=False, default=0)


class ForumTopicDeletion(Base):
    __tablename__ = 'forum_topic_deletions'
    topic_id = Column(Integer, ForeignKey('forum_topics.id', ondelete='CASCADE'), primary_key=True)
    deleted_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
