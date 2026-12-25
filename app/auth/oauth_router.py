from fastapi import APIRouter, HTTPException, status

from app.auth import oauth_service
from app.auth.schemas import GoogleLoginStart, OAuthLoginResponse
from app.core.database import DbSession

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/google/login", response_model=GoogleLoginStart)
def google_login_start():
    """
    When this endpoint is called, it will redirect the user to Google's OAuth consent screen.
    and return the auth_url to the client that's it.
    It's role is finished after that.
    Returns the Google OAuth consent URL.
    For Postman: open the auth_url in a browser and copy the code from the redirect.
    """
    return oauth_service.start_google_login()


@router.get("/google/callback", response_model=OAuthLoginResponse)
def google_login_callback(code: str, db: DbSession, state: str | None = None):
    """
    This endpoint will be called by the google autherization server after the user authentication
    and it will get a code in response.
    The purpose of this code is to fetch the user details from google resource server.

    Google redirects here with ?code=...&state=...
    Exchange code for tokens, verify ID token, then link/create user.
    """
    return oauth_service.login_with_google(db, code, state)


@router.get("/facebook/login")
def facebook_login_start():
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="Facebook login is not implemented yet")


@router.get("/x/login")
def x_login_start():
    raise HTTPException(status_code=status.HTTP_501_NOT_IMPLEMENTED, detail="X login is not implemented yet")
