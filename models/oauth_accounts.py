from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum as SAEnum, UniqueConstraint, func
from sqlalchemy.orm import relationship
from .base import Base



class OAuthAccountORM(Base):

    __tablename__ = "oauth_accounts"
    __table_args__ = (
        UniqueConstraint("provider", "provider_account_id", name="uq_oauth_provider_account"),
    )

    id                  = Column(Integer, primary_key=True, index=True)
    user_id             = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    provider            = Column(SAEnum("google", "facebook", "x", name="oauth_provider"), nullable=False)
    provider_account_id = Column(String, nullable=False)
    email               = Column(String, nullable=True)
    access_token        = Column(String, nullable=True)
    refresh_token       = Column(String, nullable=True)
    expires_at          = Column(DateTime(timezone=True), nullable=True)
    created_at          = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at          = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    user                = relationship("UserORM", back_populates="oauth_accounts")
