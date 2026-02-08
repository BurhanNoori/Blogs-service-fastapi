from sqlalchemy import Column, DateTime, String, Text, Integer, Boolean
from sqlalchemy.orm import relationship
from .base import Base

class UserORM(Base):
    __tablename__ = "users"
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, nullable=False, unique=True)
    email = Column(String, nullable=False, unique=True)
    hashed_password = Column(String, nullable=True)
    role = Column(String, nullable=False, default="user")
    posts = relationship("PostORM", back_populates="author", cascade="all, delete-orphan")
    oauth_accounts = relationship("OAuthAccountORM", back_populates="user", cascade="all, delete-orphan")

    # 2FA fields
    two_factor_enabled = Column(Boolean, default=False, nullable=False)
    totp_secret = Column(String, nullable=True)
    two_factor_verified_at = Column(DateTime(timezone=True), nullable=True)
    recovery_codes = Column(Text, nullable=True)
    last_login_at = Column(DateTime(timezone=True), nullable=True)
