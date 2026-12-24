import os
from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from jose import jwt
from pydantic import BaseModel

app = FastAPI(title="Personal Page API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

class LoginRequest(BaseModel):
    username: str
    password: str

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "personal-page-api"}

@app.get("/api/profile")
def profile():
    return {"name": "你的昵称", "tagline": "记录生活，探索兴趣，持续创造。", "bio": "这里将展示你的个人介绍、日常记录和作品。"}

@app.post("/api/auth/login")
def login(payload: LoginRequest):
    if payload.username != os.getenv("ADMIN_USERNAME", "admin") or payload.password != os.getenv("ADMIN_PASSWORD", "change-me"):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    token = jwt.encode({"sub": payload.username, "exp": datetime.now(timezone.utc) + timedelta(hours=8)}, os.getenv("JWT_SECRET", "dev-secret"), algorithm="HS256")
    return {"access_token": token, "token_type": "bearer"}
