import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from .config import get_settings
from .database import Base, engine, get_db
from .routers import auth, hobbies, notes, posts, profile, resume, uploads

settings = get_settings()


def wait_for_database(max_attempts: int = 30, delay_seconds: float = 1.0) -> None:
    last_error: Exception | None = None
    for _ in range(max_attempts):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return
        except OperationalError as exc:
            last_error = exc
            time.sleep(delay_seconds)
    raise RuntimeError("无法连接数据库") from last_error


@asynccontextmanager
async def lifespan(_: FastAPI):
    wait_for_database()
    Base.metadata.create_all(bind=engine)
    uploads.upload_root().mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(title="Personal Page API", version="1.0.0", lifespan=lifespan)

cors_origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(posts.public_router)
app.include_router(posts.admin_router)
app.include_router(resume.public_router)
app.include_router(resume.admin_router)
app.include_router(hobbies.public_router)
app.include_router(hobbies.admin_router)
app.include_router(notes.public_router)
app.include_router(notes.admin_router)
app.include_router(uploads.router)

uploads.upload_root().mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads.upload_root())), name="uploads")


@app.get("/api/health", tags=["system"])
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "error", "service": "personal-page-api", "database": "unavailable"},
        )
    return {"status": "ok", "service": "personal-page-api", "database": "ok"}


@app.get("/", tags=["system"])
def root():
    return {"name": "Personal Page API", "docs": "/docs", "health": "/api/health"}
