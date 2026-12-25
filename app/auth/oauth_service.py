import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx
from sqlalchemy.orm import Session

from app.auth.exceptions import OAuthError
from app.auth.schemas import GoogleLoginStart, OAuthLoginResponse
from app.core.config import settings
from app.core.security import create_access_token
from app.users.models import OAuthAccountORM, UserORM
from app.users.schemas import UserPublic
from app.users.service import get_oauth_account, get_user_by_email

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_TOKENINFO_URL = "https://oauth2.googleapis.com/tokeninfo"

# Dev-only in-memory store (replace with DB/Redis in production)
_oauth_state_store: set[str] = set()


@dataclass
class GoogleIdentity:
    sub: str
    email: str
    email_verified: bool
    access_token: str | None
    refresh_token: str | None
    expires_at: datetime | None


def start_google_login() -> GoogleLoginStart:
    state = secrets.token_urlsafe(32) # what is this used for?What is CSRF protection??
    _oauth_state_store.add(state) # what it is used for? Why we need to store it? What is the attack vector if we don't use it?

    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "consent",
        "state": state,
    }
    return GoogleLoginStart(
        auth_url=f"{GOOGLE_AUTH_URL}?{urlencode(params)}",
        state=state,
        message="Open auth_url in a browser, authorize, then copy the code from the redirected URL.",
    )


def login_with_google(db: Session, code: str, state: str | None) -> OAuthLoginResponse:
    if state is None or state not in _oauth_state_store:
        raise OAuthError("Invalid OAuth state")
    _oauth_state_store.discard(state)

    identity = _fetch_google_identity(code)
    user = _link_or_create_user(db, identity)
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()  # one commit for the whole login: user, linked account and last_login_at

    return OAuthLoginResponse(
        access_token=create_access_token(user.user_id),
        user=UserPublic.model_validate(user),
        requires_2fa=user.two_factor_enabled,
    )


def _fetch_google_identity(code: str) -> GoogleIdentity:
    """Exchange the one-time code for tokens, then verify the ID token to learn who the user is."""
    with httpx.Client(timeout=10) as client: # what is httpx? Is it used to make multiple REST calls asynchronously?
        token_resp = client.post(
            GOOGLE_TOKEN_URL,
            data={
                "code": code,
                "client_id": settings.google_client_id,
                "client_secret": settings.google_client_secret,
                "redirect_uri": settings.google_redirect_uri,
                "grant_type": "authorization_code",
            },
        )
        if token_resp.status_code != 200:
            raise OAuthError("Failed to obtain access token")

        token_data = token_resp.json()
        access_token = token_data.get("access_token") # What is this for?
        id_token = token_data.get("id_token") # What is this for?
        refresh_token = token_data.get("refresh_token") # What is this for?
        expires_in = token_data.get("expires_in")
        if not id_token:
            raise OAuthError("Missing id_token from Google")

        tokeninfo_resp = client.get(GOOGLE_TOKENINFO_URL, params={"id_token": id_token})
        if tokeninfo_resp.status_code != 200:
            raise OAuthError("Invalid id_token")

    tokeninfo = tokeninfo_resp.json()
    if tokeninfo.get("aud") != settings.google_client_id:
        raise OAuthError("Invalid token audience")
    if not tokeninfo.get("sub"):
        raise OAuthError("Missing Google user id")
    if not tokeninfo.get("email"):
        raise OAuthError("Google account missing email")

    return GoogleIdentity(
        sub=tokeninfo["sub"],
        email=tokeninfo["email"],
        email_verified=tokeninfo.get("email_verified") in ("true", True),
        access_token=access_token,
        refresh_token=refresh_token,
        expires_at=datetime.now(timezone.utc) + timedelta(seconds=int(expires_in)) if expires_in else None,
    )


def _link_or_create_user(db: Session, identity: GoogleIdentity) -> UserORM:
    account = get_oauth_account(db, "google", identity.sub)
    if account is not None:  # returning Google user: refresh the stored tokens
        account.access_token = identity.access_token
        if identity.refresh_token:
            account.refresh_token = identity.refresh_token
        if identity.expires_at:
            account.expires_at = identity.expires_at
        return account.user

    user = get_user_by_email(db, identity.email)
    if user is not None and not identity.email_verified:
        # Linking on an unverified email would let anyone claim this account
        raise OAuthError("Google email is not verified, so it can't be linked to the existing account")
    if user is None:
        user = UserORM(username=identity.email, email=identity.email, role="user")
        db.add(user)

    user.oauth_accounts.append(
        OAuthAccountORM(
            provider="google",
            provider_account_id=identity.sub,
            email=identity.email,
            access_token=identity.access_token,
            refresh_token=identity.refresh_token,
            expires_at=identity.expires_at,
        )
    )
    return user
