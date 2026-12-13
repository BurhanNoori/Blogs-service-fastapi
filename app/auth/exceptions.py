from app.core.exceptions import AppError, AuthenticationError, NotFoundError, PermissionDeniedError, TooManyAttemptsError


class InvalidCredentials(AuthenticationError):
    detail = "Invalid username or password"


class InvalidToken(AuthenticationError):
    detail = "Invalid authentication credentials or token has expired"


class InsufficientRole(PermissionDeniedError):
    detail = "Your role is not allowed to do this"


class OAuthError(AppError):
    detail = "OAuth login failed"


class OTPNotFound(NotFoundError):
    detail = "No verification code found. Please request a new code."


class OTPExpired(AppError):
    detail = "Verification code has expired. Please request a new code."


class OTPTooManyAttempts(TooManyAttemptsError):
    detail = "Too many failed attempts. Please request a new code."


class OTPInvalid(AppError):
    detail = "Invalid verification code"


class OTPNotVerified(AppError):
    detail = "Please verify your email with OTP code first. Call /auth/2fa/email/send then /auth/2fa/email/verify"
