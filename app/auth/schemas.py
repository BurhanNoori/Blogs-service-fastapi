from pydantic import BaseModel, Field

from app.users.schemas import UserPublic


class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=72)  # bcrypt only uses the first 72 bytes


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class GoogleLoginStart(BaseModel):
    auth_url: str
    state: str
    message: str


class OAuthLoginResponse(TokenResponse):
    user: UserPublic
    requires_2fa: bool


class OTPVerifyRequest(BaseModel):
    code: str = Field(pattern=r"^\d{6}$")


class OTPSentResponse(BaseModel):
    message: str
    email: str
    expires_in: str
    dev_note: str | None = None


class OTPVerifiedResponse(BaseModel):
    verified: bool
    message: str


class TwoFactorEnabledResponse(BaseModel):
    enabled: bool
    message: str
    email: str


class TwoFactorDisabledResponse(BaseModel):
    message: str
    email: str


class TwoFactorStatus(BaseModel):
    email: str
    two_factor_enabled: bool
    method: str | None
