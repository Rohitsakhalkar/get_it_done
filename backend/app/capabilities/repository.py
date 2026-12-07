from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.database.models import Capabilities, User
from sqlalchemy.sql import Update

def save_capability(capabitlity: Capabilities, db: Session)-> Capabilities:
    try:
        db.add(capabitlity)
        db.commit()
        db.refresh(capabitlity)
        return capabitlity
    except IntegrityError:
        db.rollback()
        raise
    except SQLAlchemyError:
        db.rollback()
        raise

def get_user_capabilities(user_id: int, db: Session)-> list[Capabilities]:
    try:
       return (db.query(Capabilities)
               .filter(Capabilities.user_id == user_id)
               .all())
    except SQLAlchemyError:
        db.rollback()
        raise

def get_user(user_id: int, db: Session)-> User | None:
    try:
        return db.query(User).filter(User.id == user_id).first()
    except SQLAlchemyError:
        db.rollback()
        raise

def get_capability_with_id(capability_id: int, db: Session)-> Capabilities | None:
    try:
        return (db.query(Capabilities).filter(Capabilities.id == capability_id).first())
    except SQLAlchemyError:
        db.rollback()
        raise

def remove_capability(capability: Capabilities, db: Session)-> None:
    try:
        db.delete(capability)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

def capability_update(capability: Capabilities, query: Update, db: Session)-> Capabilities:
    try:
        result = db.execute(query.execution_options(synchronize_session=False))
        if result.rowcount != 1 :
            db.rollback()
            raise RuntimeError("Capability update had no affect")
        db.commit()
        db.refresh(capability)
        return capability
    except IntegrityError:
        db.rollback()
        raise
    except SQLAlchemyError:
        db.rollback()
        raise
