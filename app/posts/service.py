from sqlalchemy import select
from sqlalchemy.orm import Session

from app.posts.exceptions import NotPostAuthor, PostNotFound
from app.posts.models import PostORM
from app.posts.schemas import PostCreate, PostUpdate
from app.users.models import UserORM


def _get_active_post(db: Session, post_id: int) -> PostORM:
    post = db.scalar(select(PostORM).where(PostORM.id == post_id, PostORM.is_deleted.is_(False)))
    if post is None:
        raise PostNotFound()
    return post


def _ensure_can_modify(post: PostORM, user: UserORM) -> None:
    if post.author_id != user.user_id and user.role != "admin":
        raise NotPostAuthor()


def create_post(db: Session, data: PostCreate, author: UserORM) -> PostORM:
    post = PostORM(**data.model_dump(), author_id=author.user_id)
    db.add(post)
    db.commit()
    db.refresh(post)  # load the values the database generated: id, created_at, updated_at
    return post


def list_posts(db: Session, limit: int, offset: int) -> list[PostORM]:
    query = (
        select(PostORM)
        .where(PostORM.is_deleted.is_(False))
        .order_by(PostORM.id)
        .offset(offset)
        .limit(limit)
    )
    return list(db.scalars(query))


def list_posts_by_author(db: Session, user_id: int, limit: int, offset: int) -> list[PostORM]:
    query = (
        select(PostORM)
        .where(PostORM.is_deleted.is_(False))
        .where(PostORM.author_id == user_id)
        .order_by(PostORM.id)
        .offset(offset)
        .limit(limit)
    )
    return list(db.scalars(query))


def get_post(db: Session, post_id: int) -> PostORM:
    return _get_active_post(db, post_id)


def replace_post(db: Session, post_id: int, data: PostCreate, user: UserORM) -> PostORM:
    post = _get_active_post(db, post_id)
    _ensure_can_modify(post, user)
    post.title = data.title
    post.content = data.content
    db.commit()  # no db.add(): the session already tracks objects it loaded
    db.refresh(post)
    return post


def update_post(db: Session, post_id: int, data: PostUpdate, user: UserORM) -> PostORM:
    post = _get_active_post(db, post_id)
    _ensure_can_modify(post, user)
    # exclude_unset: skip fields the client didn't send.
    # exclude_none: title/content can't be NULL in the table, so null means "no change".
    for field, value in data.model_dump(exclude_unset=True, exclude_none=True).items():
        setattr(post, field, value)
    db.commit()
    db.refresh(post)
    return post


def delete_post(db: Session, post_id: int, user: UserORM) -> None:
    post = _get_active_post(db, post_id)
    _ensure_can_modify(post, user)
    post.is_deleted = True
    db.commit()
