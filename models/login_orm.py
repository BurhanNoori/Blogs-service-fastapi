from sqlalchemy import Column, String, Integer
from sqlalchemy.orm import relationship
from .base import Base

class UserORM(Base):
    __tablename__ = "users"
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String, nullable=False, unique=True)
    email = Column(String, nullable=False, unique=True)
    hashed_password = Column(String, nullable=False)
    role = Column(String, nullable=False, default="user")
    posts = relationship("PostORM", back_populates="author", cascade="all, delete-orphan")
