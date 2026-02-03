from sqlalchemy.orm import Session
from models import UserORM

def is_user_exist(user_id:int, db: Session):
    user = db.query(UserORM).filter(UserORM.user_id == user_id).first()
    return user is not None

def get_user_by_id(user_id:int, db: Session):
    return db.query(UserORM).filter(UserORM.user_id == user_id).first()