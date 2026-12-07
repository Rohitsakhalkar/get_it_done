from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.database.models import Task, User

def save_task(task: Task, db: Session)-> Task:
    try: 
        db.add(task)
        db.commit()
        db.refresh(task)
    except IntegrityError:
        db.rollback()
        raise
    except SQLAlchemyError:
        db.rollback()
        raise
    return task

def get_tasks(location: str, limit: int, offset: int, db: Session)-> tuple[Task,User]:
    try:
        result = (db.query(Task, User)
                  .join(User, User.id == Task.user_id)
                  .filter(Task.location.ilike(f"%{location}%"),
                    (Task.status == "open"))
                    .order_by(Task.id.desc())
                    .limit(limit)
                    .offset(offset)
                    .all()
                  )
    except SQLAlchemyError:
        db.rollback()
        raise
    return result

def get_task(task_id: int, db: Session)-> tuple[Task,User]:
    """ 
        get task by id but joins the user and task table to
        get username and name of user used to form ShowTask
    
    """
    try:
        result = (db.query(Task, User)
                  .join(User, User.id == Task.user_id)
                  .filter(Task.id == task_id)
                  .first())
    except SQLAlchemyError:
        db.rollback()
        raise
    return result

def get_task_by_id(task_id: int, db: Session)-> Task | None:
    """
        gets a specific task by id 
    """
    try:
        return db.query(Task).filter(Task.id == task_id).first()
    except SQLAlchemyError:
        db.rollback()
        raise

def update_task_in_db(task:Task ,db: Session)-> Task:
    try:
        db.commit()
        db.refresh(task)
    except IntegrityError:
        db.rollback()
        raise
    except SQLAlchemyError:
        db.rollback()
        raise
    return task