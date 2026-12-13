"""Imports every ORM model in one place.

SQLAlchemy resolves string relationships like relationship("PostORM") and
creates tables only for models that have been imported. Importing this module
guarantees all of them are. (A migration tool like Alembic imports it too.)
"""
from app.posts.models import PostORM
from app.users.models import OAuthAccountORM, UserORM

__all__ = ["OAuthAccountORM", "PostORM", "UserORM"]
