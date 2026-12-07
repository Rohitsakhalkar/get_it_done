from fastapi import APIRouter, Depends, Query
from app.database.models import User
from app.dependencies import get_current_user
from app.database.connection import get_db
from sqlalchemy.orm import Session
from app.schemas.users import (UserCreate,
                               UserLogin,
                               UpdateUser,
                               PublicProfile,
                               ShowSearchedUsers,
                               UserResponse,
                               ShowUser)
from app.users.service import (user_login,
                               search_user,
                               search_users,
                               create_user,
                               update_user_data)


router = APIRouter()

@router.post("/login", response_model=str)
def login(user: UserLogin, 
          db: Session = Depends(get_db) ):
    return user_login(db,user)

@router.get("/users/{username}", response_model=PublicProfile)
def get_user(username: str,
              db: Session = Depends(get_db)):
    return search_user(username,db)

@router.get("/users", response_model=list[ShowSearchedUsers])
def get_users(identifier: str = Query(min_length = 1),
               db: Session = Depends(get_db), 
              limit : int = Query(default = 10 , ge = 1, le = 100),
              offset: int = Query(default = 0, ge = 0)):
    return search_users(identifier, db, limit, offset)

@router.post("/signup", status_code = 201, response_model=UserResponse)
def create_users(user: UserCreate,
                 db: Session = Depends(get_db)):
    return create_user(db,user)

@router.patch("/users/me", response_model=ShowUser)
def update_user(user: UpdateUser, 
                db: Session = Depends(get_db), 
                current_user: User = Depends(get_current_user)):
    return update_user_data(user, db, current_user)
