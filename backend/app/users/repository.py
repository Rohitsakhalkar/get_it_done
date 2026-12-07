from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.models import User
from app.schemas.users import UserCreate, UserLogin


def save_user(user: User, db: Session) -> User:
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise
    except SQLAlchemyError:
        db.rollback()
        raise
    return user


def get_user(user: UserCreate, db: Session) -> User | None:
    try:
        return (
            db.query(User)
            .filter(or_(User.username == user.username, User.email == user.email))
            .first()
        )
    except SQLAlchemyError:
        db.rollback()
        raise


def get_user_by_identifier(user: UserLogin, db: Session) -> User | None:
    try:
        return (
            db.query(User)
            .filter(
                or_(User.username == user.identifier, User.email == user.identifier)
            )
            .first()
        )
    except SQLAlchemyError:
        db.rollback()
        raise


def get_user_by_id(id: int, db: Session) -> User | None:
    try:
        return db.query(User).filter(User.id == id).first()
    except SQLAlchemyError:
        db.rollback()
        raise


def update_user(user: User, db: Session) -> User:
    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise
    except SQLAlchemyError:
        db.rollback()
        raise
    return user


def get_users(identifier: str, limit: int, offset: int, db: Session) -> list[User]:
    try:
        return (
            db.query(User)
            .filter(
                or_(
                    User.username.ilike(f"%{identifier}%"),
                    User.name.ilike(f"%{identifier}%"),
                )
            )
            .order_by(User.id.desc())
            .limit(limit)
            .offset(offset)
            .all()
        )
    except SQLAlchemyError:
        db.rollback()
        raise


def get_user_by_username(username: str, db: Session) -> User | None:
    try:
        return db.query(User).filter(User.username == username).first()
    except SQLAlchemyError:
        db.rollback()
        raise
