from fastapi import APIRouter

from app.auth import service
from app.auth.schemas import LoginRequest, TokenResponse
from app.core.database import DbSession
from app.core.security import create_access_token

router = APIRouter(prefix="/login", tags=["login"])


@router.post("/", response_model=TokenResponse)
def login(credentials: LoginRequest, db: DbSession):
    user = service.authenticate_user(db, credentials.username, credentials.password)
    return TokenResponse(access_token=create_access_token(user.user_id))
