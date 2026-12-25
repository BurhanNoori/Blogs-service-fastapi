from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class UserORM(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    email: Mapped[str] = mapped_column(unique=True)
    hashed_password: Mapped[str | None]  # None for users who only sign in with Google
    role: Mapped[str] = mapped_column(default="user")

    # 2FA fields
    two_factor_enabled: Mapped[bool] = mapped_column(default=False)
    totp_secret: Mapped[str | None]
    two_factor_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    recovery_codes: Mapped[str | None] = mapped_column(Text)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    oauth_accounts: Mapped[list["OAuthAccountORM"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class OAuthAccountORM(Base):
    """A login identity at an outside provider (Google, ...) linked to one of our users."""

    __tablename__ = "oauth_accounts"
    __table_args__ = (UniqueConstraint("provider", "provider_account_id", name="uq_oauth_provider_account"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), index=True)
    provider: Mapped[str] = mapped_column(Enum("google", "facebook", "x", name="oauth_provider"))
    provider_account_id: Mapped[str]
    email: Mapped[str | None]
    access_token: Mapped[str | None]
    refresh_token: Mapped[str | None]
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user: Mapped[UserORM] = relationship(back_populates="oauth_accounts")
