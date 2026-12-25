import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.security import create_access_token, hash_password
from app.main import app
from app.users.models import UserORM


@pytest.fixture
def db_session():
    """A fresh in-memory database for each test, so tests never touch blog.db."""
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine, autoflush=False)()
    yield session
    session.close()
    engine.dispose()


@pytest.fixture
def client(db_session):
    app.dependency_overrides[get_db] = lambda: db_session
    yield TestClient(app)  # not used as a context manager, so the startup create_all on blog.db is skipped
    app.dependency_overrides.clear()


@pytest.fixture
def make_user(db_session):
    def _make_user(username: str, role: str = "user", password: str = "secret123") -> UserORM:
        user = UserORM(username=username, email=f"{username}@example.com", hashed_password=hash_password(password), role=role)
        db_session.add(user)
        db_session.commit()
        return user

    return _make_user


@pytest.fixture
def auth_headers():
    def _auth_headers(user: UserORM) -> dict[str, str]:
        return {"Authorization": f"Bearer {create_access_token(user.user_id)}"}

    return _auth_headers
