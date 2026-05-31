import os
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from .database import engine, Base
from .routers import auth, upload, ai, user

Base.metadata.create_all(bind=engine)

app = FastAPI(title='Shadow AI 后端', description='中文论文AI率优化平台 API')
security = HTTPBearer()

ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

app.include_router(auth.router)
app.include_router(upload.router)
app.include_router(ai.router)
app.include_router(user.router)

@app.get('/')
def root():
    return {'message': 'Shadow AI 后端运行中'}
