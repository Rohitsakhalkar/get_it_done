from app.database.models import Post, User
from app.schemas.posts import CreatePosts, ShowPosts, UpdatePost
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session
from sqlalchemy import update
from app.posts.repository import (get_user,
                                  get_user_post,
                                  get_post_with_user,
                                  update_post,
                                  delete_post,
                                  get_post_by_id,
                                  get_posts,
                                  save_post)

def create_post(db: Session, post: CreatePosts, current_user: User)-> ShowPosts:
    
    db_post = Post(
        user_id = current_user.id,
        caption = post.caption
    )
    try:
        db_post = save_post(db_post, db)
    except IntegrityError:
        raise HTTPException(status_code= 422, detail = "integrity error couldn't creat a post")
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "couldn't create a post")
    show_post = ShowPosts(
        id = db_post.id,
        name = current_user.name,
        username = current_user.username,
        caption = db_post.caption,
        created_at = db_post.created_at,
        updated_at = db_post.updated_at
    )
    return show_post

def show_posts(db:Session ,limit: int, offset: int)-> list[ShowPosts]:
    posts_list = []
    try:
        posts = get_posts(db, limit, offset)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal Server error")
    
    for user,post in posts:
        user_post = ShowPosts(
            id = post.id,
            name = user.name,
            username = user.username,
            caption = post.caption,
            created_at = post.created_at,
            updated_at = post.updated_at
        )
        posts_list.append(user_post)
    return posts_list

def post_delete(db: Session, post_id: int, current_user: User)-> None:
    try:
        post = get_post_by_id(post_id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    if post is None:
        raise HTTPException(status_code = 404, detail = "Post doesn't exist")
    
    if post.user_id != current_user.id:
        raise HTTPException(status_code = 403, detail = "you don't have the permission to delete this post")
    try:
        delete_post(post, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "couldn't delete post")

def post_update(post_id: int, update_data: UpdatePost, db: Session, current_user: User)-> ShowPosts:
    update_data = update_data.model_dump(exclude_unset = True)
    if not update_data:
        raise HTTPException(status_code = 400, detail = "empty json")
    try:
        post = get_post_by_id(post_id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    if post is None:
        raise HTTPException(status_code = 404 , detail = "Error post not found")
    if post.user_id != current_user.id:
        raise HTTPException(status_code = 403 ,detail = "you don't have the permission to update this post")
    
    if update_data.get('caption') is None:
        raise HTTPException(status_code = 400, detail = "field is empty or null")
    
    update_query = (update(Post)
           .where(Post.id == post_id,
                  Post.user_id == current_user.id)
            .values(caption = update_data.get("caption")))
    try:
        post = update_post(post, update_query, db)
    except RuntimeError:
        raise HTTPException(status_code=404, detail="post update affected no rows")
    except IntegrityError:
        raise HTTPException(status_code = 422, detail = "Integrity error couldn't update post")
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "couldn't update post" )
    post = ShowPosts(
        id = post.id,
        name = current_user.name,
        username = current_user.username,
        caption = post.caption,
        created_at = post.created_at,
        updated_at = post.updated_at
    )
    return post

def show_post(post_id: int,db: Session)-> ShowPosts:
    try:
        result = get_post_with_user(post_id, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    if result is None:
        raise HTTPException(status_code = 404, detail = "post doesn't exist")
    
    user, post = result
    response = ShowPosts(
            id = post.id,
            name = user.name,
            username = user.username,
            caption = post.caption,
            created_at = post.created_at,
            updated_at = post.updated_at
        )
    return response

def show_user_post(username: str, db:Session , limit: int, offset: int)-> list[ShowPosts]:
    try:
        user = get_user(username, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    if user is None:
        raise HTTPException(status_code = 404, detail = "user doesn't exist")
    
    try:
        result = get_user_post(username, limit, offset, db)
    except SQLAlchemyError:
        raise HTTPException(status_code = 500, detail = "Internal server error")
    
    show_posts_list = [] 
    for post, user in result:
        response = ShowPosts(
            id = post.id,
            name = user.name,
            username = user.username,
            caption = post.caption,
            created_at = post.created_at,
            updated_at = post.updated_at
        )    
        show_posts_list.append(response)
    return show_posts_list