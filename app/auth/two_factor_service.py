import hashlib
import logging
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.auth.exceptions import OTPExpired, OTPInvalid, OTPNotFound, OTPNotVerified, OTPTooManyAttempts
from app.core.email import send_email
from app.users.models import UserORM

logger = logging.getLogger(__name__)

OTP_TTL = timedelta(minutes=10)
MAX_ATTEMPTS = 5


@dataclass
class PendingCode:
    code_hash: str
    expires_at: datetime
    attempts: int = 0
    verified: bool = False


# Dev-only in-memory store (replace with DB/Redis in production)
_pending_codes: dict[int, PendingCode] = {}


def _hash_code(code: str) -> str:
    return hashlib.sha256(code.encode("utf-8")).hexdigest()


def generate_otp_code() -> str:
    # secrets, not random: random's output can be predicted, which is fatal for a login code
    return f"{secrets.randbelow(1_000_000):06d}"


def send_email_code(user: UserORM) -> bool:
    code = generate_otp_code()
    _pending_codes[user.user_id] = PendingCode(
        code_hash=_hash_code(code),
        expires_at=datetime.now(timezone.utc) + OTP_TTL,
    )
    sent = send_email(user.email, "Your 2FA Verification Code", _otp_email_html(code))
    if not sent:
        logger.warning("[DEV MODE] OTP code for %s: %s", user.email, code)
    return sent


def verify_email_code(user: UserORM, code: str) -> None:
    pending = _pending_codes.get(user.user_id)
    if pending is None:
        raise OTPNotFound()

    if datetime.now(timezone.utc) > pending.expires_at:
        del _pending_codes[user.user_id]
        raise OTPExpired()

    if pending.attempts >= MAX_ATTEMPTS:
        del _pending_codes[user.user_id]
        raise OTPTooManyAttempts()

    if pending.code_hash != _hash_code(code):
        pending.attempts += 1
        raise OTPInvalid(f"Invalid verification code. {MAX_ATTEMPTS - pending.attempts} attempts remaining.")

    pending.verified = True


def enable_email_2fa(db: Session, user: UserORM) -> None:
    pending = _pending_codes.get(user.user_id)
    if pending is None or not pending.verified:
        raise OTPNotVerified()

    user.two_factor_enabled = True
    user.two_factor_verified_at = datetime.now(timezone.utc)
    db.commit()
    del _pending_codes[user.user_id]


def disable_2fa(db: Session, user: UserORM) -> None:
    user.two_factor_enabled = False
    user.two_factor_verified_at = None
    db.commit()
    _pending_codes.pop(user.user_id, None)


def _otp_email_html(code: str) -> str:
    return f"""
    <html>
        <body style="font-family: Arial, sans-serif; padding: 20px;">
            <h2 style="color: #667eea;">Your Verification Code</h2>
            <p>Hello,</p>
            <p>Your two-factor authentication code is:</p>
            <h1 style="background: #f0f0f0; padding: 20px; text-align: center; letter-spacing: 5px;">
                {code}
            </h1>
            <p>This code will expire in 10 minutes.</p>
            <p style="color: #666; font-size: 12px;">
                If you didn't request this code, please ignore this email.
            </p>
        </body>
    </html>
    """
