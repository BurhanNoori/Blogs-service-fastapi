from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI

from app import models  # noqa: F401  registers every ORM model before create_all
from app.auth.oauth_router import router as oauth_router
from app.auth.router import router as login_router
from app.auth.two_factor_router import router as two_factor_router
from app.core.config import settings
from app.core.database import Base, engine
from app.core.exceptions import register_exception_handlers
from app.posts.router import router as posts_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create any missing tables on startup (does not alter existing ones)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Blog API", lifespan=lifespan)
register_exception_handlers(app)

app.include_router(login_router)
app.include_router(oauth_router)
app.include_router(two_factor_router)
app.include_router(posts_router)


@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "smtp_configured": settings.smtp_email != "your-email@gmail.com",
    }

