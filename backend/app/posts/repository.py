from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.database.models import User, Post
from sqlalchemy.sql.dml import Update


def save_post(post: Post, db: Session)-> Post:
    try:
        db.add(post)
        db.commit()
        db.refresh(post)
    except IntegrityError:
        db.rollback()
        raise
    except SQLAlchemyError:
        db.rollback()
        raise
    return post

def get_posts(db: Session, limit: int, offset: int)-> list[tuple[User, Post]]:
    """ gets all posts with limit and offset for main feed """
    try:
        return (db.query(User, Post)
                .join(User, User.id == Post.user_id)
                .order_by(Post.id.desc())
                .limit(limit)
                .offset(offset)
                .all())
    except SQLAlchemyError:
        db.rollback()
        raise

def get_post_by_id(post_id: int, db: Session)-> Post | None:
    """gets only the post of the specific id"""
    try:
        return (db.query(Post)
                .filter(Post.id == post_id)
                .first())
    except SQLAlchemyError:
        db.rollback()
        raise

def delete_post(post: Post, db: Session)-> None:
    try:
        db.delete(post)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

def update_post(post: Post, update_query: Update, db: Session)-> Post:
    try:
        result = db.execute(update_query.execution_options(synchronize_session=False))
        if result.rowcount != 1:
            db.rollback()
            raise RuntimeError
        db.commit()
        db.refresh(post)
    except IntegrityError:
        db.rollback()
        raise
    except SQLAlchemyError:
        db.rollback()
        raise
    return post

def get_post_with_user(post_id: int, db: Session)-> tuple[User, Post] | None:
    """gets post with inner joins to user"""
    try:
        return (db.query(User, Post)
                .join(User, User.id == Post.user_id)
                .filter(Post.id == post_id)
                .first())
    except SQLAlchemyError:
        db.rollback()
        raise

def get_user_post(username: str, limit: int, offset: int, db: Session)-> list[tuple[Post, User]]:
    """gets a specific users post"""
    try:
        return (db.query(Post, User)
                .join(User, User.id == Post.user_id)
                .filter(User.username == username)
                .order_by(Post.id.desc())
                .limit(limit)
                .offset(offset)
                .all())
    except SQLAlchemyError:
        db.rollback()
        raise

def get_user(username: str, db: Session)-> User | None:
    try:
        return (db.query(User)
                .filter(User.username == username)
                .first())
    except SQLAlchemyError:
        db.rollback()
        raise