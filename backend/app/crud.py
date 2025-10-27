# backend/app/crud.py
from sqlalchemy.orm import Session
from . import models, schemas

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user_in: schemas.UserCreate, hashed_password: str):
    db_user = models.User(username=user_in.username, password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def create_record(db: Session, owner_id: int, record_in: schemas.RecordCreate, summary: str, key_terms_json: str):
    db_record = models.Record(
        title=record_in.title, 
        original_text=record_in.original_text,
        summary=summary,
        key_terms=key_terms_json,
        owner_id=owner_id
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

def get_records_by_user(db: Session, user_id: int):
    return db.query(models.Record).filter(models.Record.owner_id == user_id).order_by(models.Record.created_at.desc()).all()
