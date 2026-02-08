from fastapi import FastAPI
from routers import post_router, login_router, social_login_router

app = FastAPI()

app.include_router(post_router)
app.include_router(login_router)
app.include_router(social_login_router)
