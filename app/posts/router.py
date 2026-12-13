from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.auth.dependencies import CurrentUser, require_roles
from app.core.database import DbSession
from app.posts import service
from app.posts.schemas import PostCreate, PostResponse, PostUpdate
from app.users.models import UserORM

router = APIRouter(prefix="/posts", tags=["posts"])

AuthorOrAdmin = Annotated[UserORM, Depends(require_roles("author", "admin"))]


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=PostResponse)
def create_post(data: PostCreate, db: DbSession, user: AuthorOrAdmin):
    return service.create_post(db, data, user)


@router.get("/", response_model=list[PostResponse])
def list_posts(
    db: DbSession,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return service.list_posts(db, limit, offset)


@router.get("/author/{author_id}", response_model=list[PostResponse])
def list_author_posts(
    db: DbSession,
    author_id: int,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    return service.list_posts_by_author(db, author_id, limit, offset)

@router.get("/{post_id}", response_model=PostResponse)
def get_post(post_id: int, db: DbSession, user: CurrentUser):
    return service.get_post(db, post_id)


@router.put("/{post_id}", response_model=PostResponse)
def replace_post(post_id: int, data: PostCreate, db: DbSession, user: AuthorOrAdmin):
    return service.replace_post(db, post_id, data, user)


@router.patch("/{post_id}", response_model=PostResponse)
def update_post(post_id: int, data: PostUpdate, db: DbSession, user: AuthorOrAdmin):
    return service.update_post(db, post_id, data, user)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: DbSession, user: AuthorOrAdmin) -> None:
    service.delete_post(db, post_id, user)
