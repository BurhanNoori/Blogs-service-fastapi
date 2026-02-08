from sqlalchemy.orm import Session
from models import UserORM, OAuthAccountORM

def is_user_exist(user_id:int, db: Session):
    user = db.query(UserORM).filter(UserORM.user_id == user_id).first()
    return user is not None

def get_user_by_id(user_id:int, db: Session):
    return db.query(UserORM).filter(UserORM.user_id == user_id).first()

def get_user_by_email(email: str, db: Session):
    return db.query(UserORM).filter(UserORM.email == email).first()


def add_user(user: UserORM, db: Session):
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_oauth_account(provider: str, provider_account_id: str, db: Session):
    return db.query(OAuthAccountORM).filter(
        OAuthAccountORM.provider == provider,
        OAuthAccountORM.provider_account_id == provider_account_id,
    ).first()

def add_oauth_account(oauth_account: OAuthAccountORM, db: Session):
    db.add(oauth_account)
    db.commit()
    db.refresh(oauth_account)
    return oauth_account
