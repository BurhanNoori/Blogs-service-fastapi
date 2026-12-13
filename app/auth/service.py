from sqlalchemy.orm import Session

from app.auth.exceptions import InvalidCredentials
from app.core.security import verify_password
from app.users.models import UserORM
from app.users.service import get_user_by_username


def authenticate_user(db: Session, username: str, password: str) -> UserORM:
    user = get_user_by_username(db, username)
    # Same error for "no such user" and "wrong password", so attackers can't probe usernames
    if user is None or not user.hashed_password or not verify_password(password, user.hashed_password):
        raise InvalidCredentials()
    return user
