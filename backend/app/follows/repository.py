from sqlalchemy.orm import Session
from app.database.models import User, Follows
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

def follow(follow_relationship: Follows, db: Session)-> Follows:
    try:
        db.add(follow_relationship)
        db.commit()
        db.refresh(follow_relationship)
        return follow_relationship
    except IntegrityError:
        db.rollback()
        raise
    except SQLAlchemyError:
        db.rollback()
        raise

def get_user_by_username(username: str, db: Session)-> User | None:
    try:
        return (db.query(User)
                .filter(User.username == username)
                .first())
    except SQLAlchemyError:
        db.rollback()
        raise 

def get_a_follower(followed_by: int, followed_to: int, db: Session)-> Follows | None:
    try:
       return (db.query(Follows)
               .filter(Follows.followed_by == followed_by,
                       Follows.followed_to == followed_to)
                .first())
    except SQLAlchemyError:
        db.rollback()
        raise

def unfollow(follow: Follows, db: Session)-> None:
    try:
        db.delete(follow)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

def follower_count(user_id: int, db: Session)-> int:
    try:
        return (db.query(Follows)
                .filter(Follows.followed_to == user_id)
                .count())
    except SQLAlchemyError:
        db.rollback()
        raise

def following_count(user_id: int, db: Session)-> int:
    try:
        return (db.query(Follows)
                .filter(Follows.followed_by == user_id)
                .count())
    except SQLAlchemyError:
        db.rollback()
        raise

def get_user_followers(followed_to: int, limit: int, offset: int, db: Session)-> list[tuple[Follows,User]]:
    try:
        return (db.query(Follows, User)
                .join(User, User.id == Follows.followed_by)
                .filter(Follows.followed_to == followed_to)
                .order_by(User.id)
                .limit(limit)
                .offset(offset)
                .all())
    except SQLAlchemyError:
        db.rollback()
        raise

def get_user_following(followed_by: int, limit: int, offset: int, db: Session)-> list[tuple[Follows,User]]:
    try:
        return (db.query(Follows, User)
                .join(User, User.id == Follows.followed_to)
                .filter(Follows.followed_by == followed_by)
                .order_by(User.id)
                .limit(limit)
                .offset(offset)
                .all())
    except SQLAlchemyError:
        db.rollback()
        raise