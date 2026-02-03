from models import Blog, PostORM, BlogUpdate, UserORM
from sqlalchemy.orm import Session
from datetime import datetime, timezone


def create_post(blog: Blog, db: Session, user: UserORM):
    try:
        sql_post = PostORM(title=blog.title, content=blog.content, author_id=user.user_id)
        # persist to SQL DB
        db.add(sql_post)
        db.commit()
        db.refresh(sql_post)

        return sql_post

    except Exception:
        db.rollback()
        raise

'''
Get a post by ID from SQL database
first() returns post object or None if not found
'''
def get_post_by_id(post_id: int, db:Session):
    return db.query(PostORM).filter(
        PostORM.id == post_id,
        PostORM.is_deleted.is_(False),
    ).first()


'''
Get multiple posts with pagination from SQL database
all() returns list of post objects
'''
def get_posts(limit: int, offset: int, db:Session):
    return db.query(PostORM).filter(
        PostORM.is_deleted.is_(False),
    ).offset(offset).limit(limit).all()


'''
Put Service
'''
def put_post(id: int, data: Blog, db: Session):
    post = db.query(PostORM).filter(
        PostORM.id == id,
        PostORM.is_deleted.is_(False),
    ).first()

    if post is None:
        return None

    post.title = data.title
    post.content = data.content
    post.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(post)

    return post


'''
Patch Service
'''

def patch_post(id: int, data: BlogUpdate, db:Session):
    post = db.query(PostORM).filter(
        PostORM.id == id,
        PostORM.is_deleted.is_(False),
    ).first()

    if post is None:
        return None

    update_data = data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(post, field, value)

    if update_data:
        post.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(post)

    return post


'''
Safe delete Service
Hard Delete: Delete post from posts where id = ""
So in soft delete we don't delete posts permanently, we just mark them as deleted
'''

def safe_delete_post(id: int, db:Session):
    post = db.query(PostORM).filter(
        PostORM.id == id,
        PostORM.is_deleted.is_(False),
    ).first()

    if post is not None:
        post.is_deleted = True
        post.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(post)

    return post
