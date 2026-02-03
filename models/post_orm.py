from sqlalchemy import Column, String, Integer, DateTime, Text, Boolean, ForeignKey, func
from sqlalchemy.orm import relationship
from .base import Base

class PostORM(Base):
    __tablename__ = "posts"
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    author_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    author = relationship("UserORM", back_populates="posts")
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    is_deleted = Column(Boolean, nullable=False, default=False)
