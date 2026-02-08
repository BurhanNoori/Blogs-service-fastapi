from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import httpx
import secrets
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Optional
from sqlalchemy.orm import Session, object_session

from core.config import GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REDIRECT_URI, SMTP_EMAIL
from databases.sql import get_db
from models import UserORM, OAuthAccountORM
from services import add_user, get_user_by_email, get_oauth_account, add_oauth_account
from utils.jwt_utility import create_jwt_token
from utils import generate_otp_code, send_email_otp
from core import get_current_user


router = APIRouter(prefix="/auth", tags=["auth"])

# Dev-only in-memory stores (replace with DB/Redis in production)
_oauth_state_store = set()
_email_otp_store = {}


class EmailOTPVerifyRequest(BaseModel):
    code: str


def _hash_code(code: str) -> str:
    return hashlib.sha256(code.encode("utf-8")).hexdigest()



@router.get("/google/login", status_code=status.HTTP_302_FOUND)
async def google_oauth_start():
    """
    When this endpoint is called, it will redirect the user to Google's OAuth consent screen.
    and return the auth_url to the client that's it.
    It's role is finished after that.
    Returns the Google OAuth consent URL.
    For Postman: open the auth_url in a browser and copy the code from the redirect.
    """
    state = secrets.token_urlsafe(32) # what is this used for?What is CSRF protection??
    _oauth_state_store.add(state) # what it is used for? Why we need to store it? What is the attack vector if we don't use it?

    google_auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={GOOGLE_CLIENT_ID}"
        f"&redirect_uri={GOOGLE_REDIRECT_URI}"
        f"&response_type=code"
        f"&scope=openid%20email%20profile"
        f"&access_type=offline"
        f"&prompt=consent"
        f"&state={state}"
    )

    return JSONResponse({
        "auth_url": google_auth_url,
        "state": state,
        "message": "Open auth_url in a browser, authorize, then copy the code from the redirected URL."
    })


@router.get("/google/callback", status_code=status.HTTP_200_OK)
async def google_oauth_callback(code: str, state: Optional[str] = None, db: Session = Depends(get_db)):
    """
    This endpoint will be called by the google autherization server after the user authentication
    and it will get a code in response.
    The purpose of this code is to fetch the user details from google resource server.
    

    Google redirects here with ?code=...&state=...
    Exchange code for tokens, verify ID token, then link/create user.
    """
    if state is None or state not in _oauth_state_store:
        raise HTTPException(status_code=400, detail="Invalid OAuth state")
    _oauth_state_store.discard(state)

    # Below we are exchanging the code for tokens(user info such as access token, id token, refresh token etc)
    try:
        async with httpx.AsyncClient() as client: # what is httpx? Is it used to make multiple REST calls asynchronously?
            token_resp = await client.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "code": code,
                    "client_id": GOOGLE_CLIENT_ID,
                    "client_secret": GOOGLE_CLIENT_SECRET,
                    "redirect_uri": GOOGLE_REDIRECT_URI,
                    "grant_type": "authorization_code",
                },
            )

            if token_resp.status_code != 200:
                raise HTTPException(status_code=400, detail="Failed to obtain access token")

            token_data = token_resp.json()
            access_token = token_data.get("access_token") # What is this for?
            id_token = token_data.get("id_token") # What is this for?
            refresh_token = token_data.get("refresh_token") # What is this for?
            expires_in = token_data.get("expires_in")

            if not id_token:
                raise HTTPException(status_code=400, detail="Missing id_token from Google")

            #Verify ID token and extract user identity
            tokeninfo_resp = await client.get(
                "https://oauth2.googleapis.com/tokeninfo",
                params={"id_token": id_token},
            )
            if tokeninfo_resp.status_code != 200:
                raise HTTPException(status_code=400, detail="Invalid id_token")

            tokeninfo = tokeninfo_resp.json()
            if tokeninfo.get("aud") != GOOGLE_CLIENT_ID:
                raise HTTPException(status_code=400, detail="Invalid token audience")

            google_sub = tokeninfo.get("sub")
            email = tokeninfo.get("email")
            email_verified = tokeninfo.get("email_verified") in ("true", True)
            name = tokeninfo.get("name") or tokeninfo.get("given_name") or (email.split("@")[0] if email else "google_user")

            if not email:
                raise HTTPException(status_code=400, detail="Google account missing email")

            if not google_sub:
                raise HTTPException(status_code=400, detail="Missing Google user id")

            oauth_account = get_oauth_account("google", google_sub, db)
            if oauth_account:
                user = oauth_account.user
                oauth_account.access_token = access_token
                if refresh_token:
                    oauth_account.refresh_token = refresh_token
                if expires_in:
                    oauth_account.expires_at = datetime.now(timezone.utc) + timedelta(seconds=int(expires_in))
                db.commit()
            else:
                user = None
                if email and email_verified:
                    user = get_user_by_email(email, db)

                if not user:
                    user = UserORM(username=email, email=email, role="user")
                    user = add_user(user, db)

                expires_at = datetime.now(timezone.utc) + timedelta(seconds=int(expires_in)) if expires_in else None
                oauth_account = OAuthAccountORM(
                    user_id=user.user_id,
                    provider="google",
                    provider_account_id=google_sub,
                    email=email,
                    access_token=access_token,
                    refresh_token=refresh_token,
                    expires_at=expires_at,
                )
                add_oauth_account(oauth_account, db)

            user.last_login_at = datetime.now(timezone.utc)
            db.commit()

            jwt_token = create_jwt_token(user.user_id)

            return {
                "access_token": jwt_token,
                "token_type": "bearer",
                "user": {
                    "user_id": user.user_id,
                    "email": user.email,
                    "username": user.username,
                },
                "requires_2fa": user.two_factor_enabled,
            }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ========== EMAIL OTP 2FA ENDPOINTS ==========

@router.post("/2fa/email/send", tags=["Email OTP 2FA"])
#Why to inject get_current_user dep here because the google_oauth_callback already returns a JWT token and user object so the FastAPI could easily convert it into a user Schema (if available) because UserORM would lead to add network load to bring user from db?
async def send_email_2fa_code(current_user: UserORM = Depends(get_current_user)):
    """
    Send 6-digit OTP code to user's email
    This is Step 1 of enabling Email-based 2FA
    """
    code = generate_otp_code()
    _email_otp_store[current_user.user_id] = {
        "code_hash": _hash_code(code),
        "expires": datetime.now(timezone.utc) + timedelta(minutes=10),
        "attempts": 0,
        "verified": False,
    }

    email_sent = send_email_otp(current_user.email, code)

    return {
        "message": "Verification code sent to your email",
        "email": current_user.email,
        "expires_in": "10 minutes",
        "dev_note": f"If email fails, check console for code" if not email_sent else None
    }


@router.post("/2fa/email/verify", tags=["Email OTP 2FA"])
async def verify_email_2fa_code(
    verify_data: EmailOTPVerifyRequest,
    current_user: UserORM = Depends(get_current_user),
):
    """
    Verify the OTP code sent to email
    """
    stored_data = _email_otp_store.get(current_user.user_id)
    if not stored_data:
        raise HTTPException(status_code=404, detail="No verification code found. Please request a new code.")

    if datetime.now(timezone.utc) > stored_data["expires"]:
        del _email_otp_store[current_user.user_id]
        raise HTTPException(status_code=400, detail="Verification code has expired. Please request a new code.")

    if stored_data["attempts"] >= 5:
        del _email_otp_store[current_user.user_id]
        raise HTTPException(status_code=429, detail="Too many failed attempts. Please request a new code.")

    if stored_data["code_hash"] != _hash_code(verify_data.code):
        stored_data["attempts"] += 1
        remaining = 5 - stored_data["attempts"]
        raise HTTPException(
            status_code=400,
            detail=f"Invalid verification code. {remaining} attempts remaining."
        )

    stored_data["verified"] = True

    return {
        "verified": True,
        "message": "Code verified successfully. You can now enable 2FA."
    }


@router.post("/2fa/email/enable", tags=["Email OTP 2FA"])
async def enable_email_2fa(current_user: UserORM = Depends(get_current_user)):
    """
    Enable Email-based 2FA after verifying the code
    User must call /auth/2fa/email/send and /auth/2fa/email/verify first
    """
    stored_data = _email_otp_store.get(current_user.user_id)
    if not stored_data or not stored_data.get("verified"):
        raise HTTPException(
            status_code=400,
            detail="Please verify your email with OTP code first. Call /auth/2fa/email/send then /auth/2fa/email/verify"
        )

    db = object_session(current_user)
    if db is None:
        raise HTTPException(status_code=500, detail="Database session unavailable")

    current_user.two_factor_enabled = True
    current_user.two_factor_verified_at = datetime.now(timezone.utc)
    db.commit()

    del _email_otp_store[current_user.user_id]

    return {
        "enabled": True,
        "message": "Email-based 2FA enabled successfully",
        "email": current_user.email
    }


@router.get("/2fa/status", tags=["Email OTP 2FA"])
async def get_2fa_status(current_user: UserORM = Depends(get_current_user)):
    """Check if 2FA is enabled for the current user"""
    return {
        "email": current_user.email,
        "two_factor_enabled": current_user.two_factor_enabled,
        "method": "email_otp" if current_user.two_factor_enabled else None
    }


@router.post("/2fa/disable", tags=["Email OTP 2FA"])
async def disable_2fa(current_user: UserORM = Depends(get_current_user)):
    """Disable 2FA for the authenticated user"""
    db = object_session(current_user)
    if db is None:
        raise HTTPException(status_code=500, detail="Database session unavailable")

    current_user.two_factor_enabled = False
    current_user.two_factor_verified_at = None
    db.commit()

    _email_otp_store.pop(current_user.user_id, None)

    return {
        "message": "2FA disabled successfully",
        "email": current_user.email
    }


@router.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "smtp_configured": SMTP_EMAIL != "your-email@gmail.com"
    }


@router.get("/facebook/login", status_code=status.HTTP_302_FOUND)
def facebook_oauth_start():
    # Logic to initiate Facebook OAuth flow
    pass


@router.get("/x/login", status_code=status.HTTP_302_FOUND)
def x_oauth_start():
    # Logic to initiate X OAuth flow
    pass
