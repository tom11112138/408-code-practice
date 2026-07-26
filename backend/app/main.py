"""FastAPI 主应用"""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select

from app.api import admin_router, api_router
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.core.logging import logger, setup_logging
from app.judge.workdir import cleanup_stale_dirs
from app.models import Chapter  # noqa: F401  ensure models imported
from app.models import (  # noqa: F401
    Draft,
    Problem,
    ProblemSlice,
    ProblemTemplate,
    Submission,
    SubmissionCaseResult,
    TestCase,
    User,
    UserProblemStatus,
)

# 初始化默认章节
DEFAULT_CHAPTERS = [
    "线性表",
    "栈和队列",
    "串",
    "树与二叉树",
    "图",
    "查找",
    "排序",
]


def _seed_default_chapters() -> None:
    with SessionLocal() as db:
        existing = db.scalar(select(Chapter).limit(1))
        if existing is not None:
            return
        for idx, name in enumerate(DEFAULT_CHAPTERS):
            db.add(Chapter(name=name, sort_order=idx, enabled=True))
        db.commit()
        logger.info("seeded default chapters: %s", DEFAULT_CHAPTERS)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    setup_logging()
    settings.ensure_directories()
    Base.metadata.create_all(bind=engine)
    cleanup_stale_dirs()
    _seed_default_chapters()
    logger.info("app startup complete env=%s", settings.APP_ENV)
    yield
    logger.info("app shutdown")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception):
    logger.exception("unhandled exception")
    return JSONResponse(
        status_code=500,
        content={"detail": "服务器内部错误"},
    )


app.include_router(api_router)
app.include_router(admin_router)

# 挂载上传静态文件（仅上传目录公开）
uploads_dir = settings.DATA_DIR / "uploads"
uploads_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads_dir)), name="uploads")


@app.get("/")
def root():
    return {"name": settings.APP_NAME, "version": "1.0.0", "docs": "/api/docs"}
