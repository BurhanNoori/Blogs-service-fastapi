from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from databases import get_db
from models import LoginRequest, LoginResponse
from services import authenticate_user
from utils import create_jwt_token

router = APIRouter(prefix="/login", tags=["login"])

@router.post("/", status_code=status.HTTP_200_OK, response_model=LoginResponse)
def login_endpoint(user: LoginRequest, db: Session = Depends(get_db)):
    db_user = authenticate_user(user, db)
    if not db_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    token = create_jwt_token(db_user.user_id)
    return LoginResponse(access_token=token, token_type="bearer")
