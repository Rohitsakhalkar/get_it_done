from app.database.models import Follows, User
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from fastapi import HTTPException
from app.schemas.follows import  ShowFollowed, ShowFollower, ShowFollowing
from sqlalchemy.orm import Session
from app.follows.repository import (follow ,
                                    get_user_by_username,
                                    get_a_follower,
                                    unfollow,
                                    follower_count,
                                    following_count,
                                    get_user_followers,
                                    get_user_following)

def follow_user(followed_username: str, db: Session, current_user: User)-> ShowFollowed:
    try:
        user = get_user_by_username(followed_username, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    if user is None:
        raise HTTPException(status_code = 404, detail = "user does not exist")
    if current_user.id == user.id:
        raise HTTPException(status_code = 400, detail = "you cannot follow yourself")
    try:
        existing_follower = get_a_follower(current_user.id, user.id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    if existing_follower:
        raise HTTPException(status_code = 409, detail = "you have already followed")
    db_followed = Follows(
        followed_by = current_user.id,
        followed_to = user.id
    )
    
    try:
        db_followed = follow(db_followed, db)
    except IntegrityError:
        raise HTTPException(status_code = 409, detail = "user already followed")
    except SQLAlchemyError:
        raise HTTPException(status_code = 500 , detail = "could not follow user")

    response = ShowFollowed(
        id =  db_followed.id,
        followed_by = db_followed.followed_by,
        followed_by_username = current_user.username,
        followed_to = db_followed.followed_to,
        followed_to_username = user.username,
        created_at = db_followed.created_at
    )
    return response

def unfollow_user(unfollowed_username: str, db: Session, current_user: User)-> None:
    try:    
        user = get_user_by_username(unfollowed_username,db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    if user is None:
        raise HTTPException(status_code = 404, detail = "user does not exist")
    try:
        follower = get_a_follower(current_user.id, user.id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    if follower is None:
        raise HTTPException(status_code = 404, detail = "you don't follow this user")

    try:
        unfollow(follower, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "could not unfollow")

def get_follower_count(username: str, db: Session)-> int:
    try:
        user = get_user_by_username(username, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    if user is None:
        raise HTTPException(status_code = 404, detail = "user not found")
    try:
        followers = follower_count(user.id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    return followers

def get_following_count(username: str, db: Session)-> int:
    try:    
        user = get_user_by_username(username, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    if user is None:
        raise HTTPException(status_code = 404, detail = "user not found")
    try:
        following = following_count(user.id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    return following

def get_followers(username: str, db: Session, limit: int, offset: int)-> list[ShowFollower]:
    try:
        user = get_user_by_username(username, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    if user is None:
        raise HTTPException(status_code = 404, detail = "user not found")
    
    try:
        followers = get_user_followers(user.id, limit, offset, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    followers_list = []
    for _, follow_user in followers:
        response = ShowFollower(
            follower_id = follow_user.id,
            follower_username = follow_user.username,
            follower_name = follow_user.name
        )
        followers_list.append(response)
    return followers_list

def get_followings(username: str, db: Session, limit: int, offset: int)-> list[ShowFollowing]:
    try:
        user = get_user_by_username(username, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    if user is None:
        raise HTTPException(status_code = 404, detail = "user not found")
    try:
        following = get_user_following(user.id, limit, offset, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    following_list = []
    for _, follow_user in following:
        response = ShowFollowing(
            following_id = follow_user.id,
            following_username = follow_user.username,
            following_name = follow_user.name
        )
        following_list.append(response)
        
    return following_list