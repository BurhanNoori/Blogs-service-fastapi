from fastapi import Depends, HTTPException, status
from models import UserORM
from .auth import get_current_user


def require_roles(*roles: str):
    def _require(user: UserORM = Depends(get_current_user)):
        if user.role is None or user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
        return user

    return _require
