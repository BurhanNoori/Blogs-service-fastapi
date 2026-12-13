from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.auth.exceptions import InsufficientRole, InvalidToken
from app.core.database import DbSession
from app.core.security import decode_access_token
from app.users.models import UserORM
from app.users.service import get_user_by_id

# Reads "Authorization: Bearer <token>". In /docs, the Authorize button lets you paste a token.
bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)],
    db: DbSession,
) -> UserORM:
    payload = decode_access_token(credentials.credentials)
    if payload is None:
        raise InvalidToken()

    try:
        user_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        raise InvalidToken()

    user = get_user_by_id(db, user_id)
    if user is None:
        raise InvalidToken("User not found")
    return user


CurrentUser = Annotated[UserORM, Depends(get_current_user)]


def require_roles(*roles: str):
    """Dependency factory: require_roles("author", "admin") lets only those roles through."""

    def _require(user: CurrentUser) -> UserORM:
        if user.role not in roles:
            raise InsufficientRole()
        return user

    return _require
