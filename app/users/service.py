from sqlalchemy import select
from sqlalchemy.orm import Session

from app.users.models import OAuthAccountORM, UserORM


def get_user_by_id(db: Session, user_id: int) -> UserORM | None:
    return db.get(UserORM, user_id)


def get_user_by_username(db: Session, username: str) -> UserORM | None:
    return db.scalar(select(UserORM).where(UserORM.username == username))


def get_user_by_email(db: Session, email: str) -> UserORM | None:
    return db.scalar(select(UserORM).where(UserORM.email == email))


def get_oauth_account(db: Session, provider: str, provider_account_id: str) -> OAuthAccountORM | None:
    return db.scalar(
        select(OAuthAccountORM).where(
            OAuthAccountORM.provider == provider,
            OAuthAccountORM.provider_account_id == provider_account_id,
        )
    )
