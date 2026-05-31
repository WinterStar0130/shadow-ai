from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=True)
    phone = Column(String, unique=True, index=True, nullable=True)
    wechat_id = Column(String, unique=True, index=True, nullable=True)
    token = Column(String, unique=True, index=True, nullable=False)
    remaining_chars = Column(Integer, default=2000)
    created_at = Column(DateTime, default=datetime.utcnow)
    uploads = relationship('UploadRecord', back_populates='user')
    history = relationship('UsageRecord', back_populates='user')


class UploadRecord(Base):
    __tablename__ = 'upload_records'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    content = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship('User', back_populates='uploads')


class UsageRecord(Base):
    __tablename__ = 'usage_records'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey('users.id'))
    action = Column(String, nullable=False)
    detail = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship('User', back_populates='history')
