from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from models import Blog, PostResponse, BlogUpdate, UserORM
from services import (
    create_post as svc_create_post,
    get_posts as svc_get_posts,
    get_post_by_id as svc_get_post_by_id,
    put_post as svc_put_post,
    patch_post as svc_patch_post,
    safe_delete_post as svc_safe_delete_post
)
from databases import get_db
from typing import List
from core import get_current_user, require_roles

router = APIRouter(prefix="/posts", tags=["posts"])

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=PostResponse)
def create_post_endpoint(
    blog: Blog,
    db: Session = Depends(get_db),
    user: UserORM = Depends(require_roles("author", "admin")),
):
    
    try:
        created = svc_create_post(blog, db, user)
        return created
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@router.get("/", status_code=status.HTTP_200_OK, response_model=List[PostResponse])
def read_all_posts(
    limit: int = 10,
    offset: int = 0,
    db: Session = Depends(get_db),
    user: UserORM = Depends(get_current_user),
):
    
    posts = svc_get_posts(limit, offset, db)

    if posts is None or len(posts) == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No posts found")
    else:
        return posts


@router.get("/{post_id}", status_code=status.HTTP_200_OK, response_model=PostResponse)
def read_post_with_id(post_id: int, db: Session = Depends(get_db), user: UserORM = Depends(get_current_user)):
       
    post = svc_get_post_by_id(post_id, db)

    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    else :
        return post


@router.put("/{post_id}", status_code=status.HTTP_200_OK, response_model=PostResponse)
def put_post(
    post_id: int,
    blog: Blog,
    db: Session = Depends(get_db),
    user: UserORM = Depends(require_roles("author", "admin")),
):
    updated_post = svc_put_post(post_id, blog, db)

    if updated_post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    else:
        return updated_post


@router.patch("/{post_id}", status_code=status.HTTP_200_CREATED, response_model=PostResponse)
def patch_post(
    post_id: int,
    blog: BlogUpdate,
    db: Session = Depends(get_db),
    user: UserORM = Depends(require_roles("author", "admin")),
):
    updated_post = svc_patch_post(post_id, blog, db)

    if updated_post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    else:
        return updated_post
    

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    user: UserORM = Depends(require_roles("author", "admin")),
):

    deleted_post = svc_safe_delete_post(post_id, db)

    if deleted_post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
