from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.dependencies import get_current_user
from app.database.models import User
from app.tasks.service import (
    create_task,
    show_task,
    update_task,
    show_tasks,
)

from app.schemas.tasks import (
    CreateTask,
    UpdateTask,
    ShowTask
)


router = APIRouter()

@router.post("/tasks", response_model = ShowTask)
def create_task_route(task: CreateTask, 
                    db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_user)):
    return create_task(task, db, current_user)

@router.get("/tasks", response_model = list[ShowTask])
def get_tasks(location: str | None = Query(default = None),
             current_user: User = Depends(get_current_user),
             db: Session = Depends(get_db), 
             limit: int = Query(default = 10, ge = 1, le = 100), 
             offset: int = Query(default = 0, ge = 0)):
    return show_tasks(location, current_user, db, limit, offset)

@router.patch("/tasks/{task_id}", response_model = ShowTask)
def update_task_details(task_id: int , 
                 details: UpdateTask, 
                 db: Session = Depends(get_db), 
                 current_user: User = Depends(get_current_user)):
    return update_task(task_id, details, db, current_user)

@router.get("/tasks/{task_id}", response_model = ShowTask)
def get_task(task_id: int, db: Session = Depends(get_db)):
    return show_task(task_id, db)