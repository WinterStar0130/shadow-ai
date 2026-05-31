import uuid
from sqlalchemy.orm import Session
from . import models


def create_user(db: Session, email: str = None, phone: str = None, wechat_id: str = None):
    token = str(uuid.uuid4())
    user = models.User(email=email, phone=phone, wechat_id=wechat_id, token=token, remaining_chars=2000)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_token(db: Session, token: str):
    return db.query(models.User).filter(models.User.token == token).first()


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def get_user_by_phone(db: Session, phone: str):
    return db.query(models.User).filter(models.User.phone == phone).first()


def save_upload(db: Session, user: models.User, filename: str, file_type: str, content: str = None):
    upload = models.UploadRecord(user_id=user.id, filename=filename, file_type=file_type, content=content)
    db.add(upload)
    db.commit()
    db.refresh(upload)
    return upload


def save_usage(db: Session, user: models.User, action: str, detail: str = None):
    usage = models.UsageRecord(user_id=user.id, action=action, detail=detail)
    db.add(usage)
    db.commit()
    db.refresh(usage)
    return usage


def consume_chars(db: Session, user: models.User, count: int):
    user.remaining_chars = max(user.remaining_chars - count, 0)
    db.commit()
    db.refresh(user)
    return user


def get_upload_by_id(db: Session, upload_id: int):
    return db.query(models.UploadRecord).filter(models.UploadRecord.id == upload_id).first()
