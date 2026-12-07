from app.database.models import User
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from app.users.repository import (save_user,
                                  get_user,
                                  get_user_by_identifier,
                                  get_user_by_id,
                                  update_user,
                                  get_users,
                                  get_user_by_username)
from app.schemas.users import (ShowUser, 
                               UserCreate, 
                               UserLogin, 
                               UpdateUser, 
                               ShowSearchedUsers,
                               PublicProfile,
                               UserResponse)
from app.security import (hash_password, 
                          create_access_token, 
                          verify_password)


def create_user(db: Session, user: UserCreate)-> UserResponse:
    try:
        exisiting_user = get_user(user, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    if exisiting_user:
        raise HTTPException(status_code = 409 , detail = "username or email already exist")
    
    db_user = User(
        name = user.name,
        username = user.username,
        password_hash = hash_password(user.password),
        email = user.email,
        work_location = user.work_location,
        home_location = user.home_location,
        bio = user.bio,
        gender = user.gender
    )
    try:
        db_user = save_user(db_user, db)
    except IntegrityError:
        raise HTTPException(status_code = 409, detail = "username or email already exist")
    except SQLAlchemyError:
        raise HTTPException(status_code = 500 , detail = "user registration failed")
    
    response = UserResponse(
        message = "User created successfully",
        id = db_user.id,
        username = db_user.username,
    )
    return response

def user_login(db: Session, user: UserLogin)-> str:
    try:
        db_user = get_user_by_identifier(user, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    if db_user is None:
        raise HTTPException(status_code = 401 ,detail = "Unauthorized login")
    
    if verify_password(user.password,db_user.password_hash):
        data = {
            "sub": str(db_user.id)
        }
        return create_access_token(data)
    else:
        raise HTTPException(status_code = 401, detail = "Unauthorized login")
    
def show_user(id: int, db: Session)-> ShowUser:
    try:
        user = get_user_by_id(id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "internal server error")
    if user is None:
        raise HTTPException(status_code = 404, detail = "User not found")
    response = ShowUser(
        id = user.id,
        name = user.name,
        username = user.username,
        gender = user.gender,
        email = user.email,
        bio = user.bio,
        home_location = user.home_location,
        work_location = user.work_location,
        created_at = user.created_at,
        updated_at = user.updated_at
    ) 
    return response

def update_user_data(user: UpdateUser, db: Session, current_user: User)-> ShowUser:

    update_data = user.model_dump(exclude_unset = True)

    if not update_data:
        raise HTTPException(status_code = 400, detail = "empty json")
    for fields, values in update_data.items():
        setattr(current_user, fields, values)
    try:
        db_user = update_user(current_user, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "User updation failed")
    
    return show_user(db_user.id, db)

def search_users(identifier: str, db: Session, limit: int, offset: int)-> list[ShowSearchedUsers]:
    try:
        users = get_users(identifier, limit, offset, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    user_list = []
    for user in users:
         response = ShowSearchedUsers(
                id = user.id,
                name = user.name,
                username = user.username,
            ) 
         user_list.append(response)
    return user_list

def search_user(username: str, db: Session)-> PublicProfile:
    try:
        user = get_user_by_username(username, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    if user is None:
        raise HTTPException(status_code = 404, detail = "user does not exist")
    
    response = PublicProfile(
            id = user.id,
            name = user.name,
            username = user.username,
            bio = user.bio,
        ) 
    return response