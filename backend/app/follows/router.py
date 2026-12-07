from fastapi import APIRouter, Depends, Query
from app.dependencies import get_current_user
from app.database.connection import get_db
from sqlalchemy.orm import Session
from app.database.models import User
from app.schemas.follows import  ShowFollowed, ShowFollower, ShowFollowing
from app.follows.service import (follow_user,
                                 unfollow_user,
                                 get_follower_count,
                                 get_following_count,
                                 get_followers,
                                 get_followings)


router = APIRouter()

@router.post("/users/{username}/follow", response_model=ShowFollowed)
def follow(username: str, 
           db: Session = Depends(get_db), 
           current_user: User = Depends(get_current_user)):
    return follow_user(username, db, current_user)

@router.delete("/users/{username}/follow", status_code = 204, response_model=None)
def unfollow(username: str, 
             db: Session = Depends(get_db), 
             current_user: User = Depends(get_current_user)):
    unfollow_user(username,db,current_user)


@router.get("/users/{username}/followers/count", response_model=int)
def get_follower_count_route(username: str, 
                             db: Session = Depends(get_db)):
    return get_follower_count(username, db)

@router.get("/users/{username}/followings/count", response_model=int)
def get_following_count_route(username: str, 
                              db: Session = Depends(get_db)):
    return get_following_count(username,db)

@router.get("/users/{username}/followers", response_model=list[ShowFollower])
def get_followers_route(username: str,
                         db: Session = Depends(get_db),
                         limit: int = Query(default = 10 , le = 100, ge = 1),
                        offset: int = Query(default = 0, ge = 0) ):
    return get_followers(username,db,limit,offset)

@router.get("/users/{username}/followings", response_model=list[ShowFollowing])
def get_following_route(username: str, 
                        db: Session = Depends(get_db),
                        limit: int = Query(default = 10 , le = 100, ge = 1),
                        offset: int = Query(default = 0, ge = 0)):
    return get_followings(username, db,limit,offset)

