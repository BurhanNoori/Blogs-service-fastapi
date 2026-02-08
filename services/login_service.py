from sqlalchemy.orm import Session
from models import UserORM, LoginRequest
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def authenticate_user(user: LoginRequest, db: Session):
    user_orm = db.query(UserORM).filter(UserORM.username == user.username).first()
    if not user_orm:
        return None

    if not user_orm.hashed_password:
        return None

    if not pwd_context.verify(user.password, user_orm.hashed_password):
        return None

    return user_orm
