from fastapi import APIRouter

from app.auth import two_factor_service
from app.auth.dependencies import CurrentUser
from app.auth.schemas import (
    OTPSentResponse,
    OTPVerifiedResponse,
    OTPVerifyRequest,
    TwoFactorDisabledResponse,
    TwoFactorEnabledResponse,
    TwoFactorStatus,
)
from app.core.database import DbSession

router = APIRouter(prefix="/auth/2fa", tags=["Email OTP 2FA"])


@router.post("/email/send", response_model=OTPSentResponse)
#Why to inject get_current_user dep here because the google_oauth_callback already returns a JWT token and user object so the FastAPI could easily convert it into a user Schema (if available) because UserORM would lead to add network load to bring user from db?
def send_email_code(user: CurrentUser):
    """Step 1 of enabling email 2FA: email the user a 6-digit code."""
    sent = two_factor_service.send_email_code(user)
    return OTPSentResponse(
        message="Verification code sent to your email",
        email=user.email,
        expires_in="10 minutes",
        dev_note=None if sent else "If email fails, check console for code",
    )


@router.post("/email/verify", response_model=OTPVerifiedResponse)
def verify_email_code(data: OTPVerifyRequest, user: CurrentUser):
    """Step 2: check the code the user received."""
    two_factor_service.verify_email_code(user, data.code)
    return OTPVerifiedResponse(verified=True, message="Code verified successfully. You can now enable 2FA.")


@router.post("/email/enable", response_model=TwoFactorEnabledResponse)
def enable_email_2fa(user: CurrentUser, db: DbSession):
    """Step 3: turn on 2FA. Requires a verified code from steps 1 and 2."""
    two_factor_service.enable_email_2fa(db, user)
    return TwoFactorEnabledResponse(enabled=True, message="Email-based 2FA enabled successfully", email=user.email)


@router.get("/status", response_model=TwoFactorStatus)
def get_2fa_status(user: CurrentUser):
    return TwoFactorStatus(
        email=user.email,
        two_factor_enabled=user.two_factor_enabled,
        method="email_otp" if user.two_factor_enabled else None,
    )


@router.post("/disable", response_model=TwoFactorDisabledResponse)
def disable_2fa(user: CurrentUser, db: DbSession):
    two_factor_service.disable_2fa(db, user)
    return TwoFactorDisabledResponse(message="2FA disabled successfully", email=user.email)
