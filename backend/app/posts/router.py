from fastapi import APIRouter, Depends, Query
from app.dependencies import get_current_user
from app.database.connection import get_db
from sqlalchemy.orm  import Session
from app.database.models import User
from app.schemas.posts import (CreatePosts,
                               ShowPosts,
                               UpdatePost)
from app.posts.service import (create_post,
                               show_posts,
                               show_post,
                               show_user_post,
                               post_delete,
                               post_update)

router = APIRouter()

@router.post("/posts", response_model=ShowPosts)
def create_posts_router(posts: CreatePosts, 
                 db: Session = Depends(get_db),
                 current_user: User = Depends(get_current_user)):
    return create_post(db, posts, current_user)

@router.get("/posts", response_model=list[ShowPosts])
def show_feed_router(db: Session = Depends(get_db), 
              limit: int = Query(default = 10, ge = 1, le = 100),
              offset: int = Query(default = 0, ge = 0) ):
    return show_posts(db, limit, offset)

@router.get("/posts/{post_id}", response_model=ShowPosts)
def show_post_router(post_id: int, db: Session = Depends(get_db)):
    return show_post(post_id, db)

@router.get("/users/{username}/posts", response_model = list[ShowPosts] )
def show_user_posts_router(username: str, 
                    db: Session = Depends(get_db), 
                    limit: int = Query(default = 10, ge = 1, le = 100), 
                    offset: int = Query(default = 0, ge = 0)):
    return show_user_post(username, db, limit, offset)

@router.delete("/posts/{post_id}", status_code = 204, response_model=None)
def post_deletes_router(post_id: int ,
                 db: Session = Depends(get_db),
                 current_user: User = Depends(get_current_user)):
    post_delete(db, post_id, current_user)

@router.patch("/posts/{post_id}", response_model=ShowPosts)
def post_updates_router(post_id: int,
                 update_post: UpdatePost,
                 db: Session = Depends(get_db), 
                 current_user: User = Depends(get_current_user)):
    return post_update(post_id, update_post, db, current_user)
