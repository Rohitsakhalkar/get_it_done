from app.schemas.tasks import CreateTask, ShowTask, UpdateTask
from app.database.models import Task, User
from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from sqlalchemy.orm import Session
from app.tasks.repository import save_task, get_tasks, get_task, get_task_by_id, update_task_in_db


def create_task(task: CreateTask, db: Session, current_user: User)-> ShowTask:
    db_task = Task(
        user_id = current_user.id,
        title = task.title,
        description = task.description,
        location = task.location,
        payment = task.payment 
    )
    try:
        db_task = save_task(db_task, db)
    except IntegrityError:
        raise HTTPException(status_code=422, detail="Integrity error task couldn't create")
    except SQLAlchemyError:
        raise HTTPException(status_code=500, detail="couldn't create task")
    response = ShowTask(
        id = db_task.id,
        title = db_task.title,
        description = db_task.description,
        name = current_user.name,
        username = current_user.username,
        location = db_task.location,
        payment = db_task.payment,
        status = db_task.status,
        created_at = db_task.created_at,
        updated_at = db_task.updated_at
    )
    return response

def show_tasks(location: str | None, current_user: User, db: Session, limit: int, offset: int)-> list[ShowTask]:
    if location is None:
        location = current_user.work_location
        if location is None:
            raise HTTPException(status_code = 400, detail = "location not provided")
    try:
        result = get_tasks(location, limit, offset, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail="couldn't get tasks")
    
    response = []
    for task, user in result:
        single_task = ShowTask(
            id = task.id,
            title = task.title,
            description = task.description,
            name = user.name,
            username = user.username,
            location = task.location,
            payment = task.payment,
            status = task.status,
            created_at = task.created_at,
            updated_at = task.updated_at
        )
        response.append(single_task)
    return response

def update_task(task_id: int, details: UpdateTask, db: Session, current_user: User)-> ShowTask:
    updates = details.model_dump(exclude_unset = True)
    if not updates:
        raise HTTPException(status_code = 400, detail = "empty json")
    try:
        task = get_task_by_id(task_id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    if task is None: 
        raise HTTPException(status_code = 404, detail = "task doesn't exist")
    
    if current_user.id != task.user_id:
        raise HTTPException(status_code = 403, detail = "unauthorized user") 
    
    if task.status == "open":
        for field,value in updates.items():
            setattr(task, field, value)
    else:
        raise HTTPException(status_code = 409, 
                            detail = "task already assigned to someone cannot change the details")
    try: 
        task = update_task_in_db(task, db)
    except IntegrityError:
        raise HTTPException(status_code = 422, detail = "Integrity Error task couldn't update")
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "couldn't update task")
    response = ShowTask(
            id = task.id,
            title = task.title,
            description = task.description,
            username = current_user.username,
            name = current_user.name,
            location = task.location,
            payment = task.payment,
            status = task.status,
            created_at = task.created_at,
            updated_at = task.updated_at 
        ) 
    return response

def show_task(task_id: int, db: Session)-> ShowTask:
    try:
        result = get_task(task_id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal Server Error")
    if result is None:
        raise HTTPException(status_code = 404, detail = "task not found")
    
    task, user = result

    response = ShowTask(
        id = task.id,
        title = task.title,
        description = task.description,
        username = user.username,
        name = user.name,
        location = task.location,
        payment = task.payment,
        status = task.status,
        created_at = task.created_at,
        updated_at = task.updated_at 
    ) 
    return response