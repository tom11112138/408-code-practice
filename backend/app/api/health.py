"""健康检查"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db_dependency
from app.core.deps import get_current_user
from app.core.config import settings

router = APIRouter()


@router.get("/health")
async def health_check(db: Session = Depends(get_db_dependency)):
    db_ok = False
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False
    return {
        "status": "ok" if db_ok else "degraded",
        "database": "ok" if db_ok else "error",
        "ai_review": "configured" if bool(settings.DEEPSEEK_API_KEY) else "missing_api_key",
        "ai_model": settings.DEEPSEEK_MODEL,
    }


@router.get("/health/authed")
async def health_check_authed(_user=Depends(get_current_user)):
    """需要登录的健康检查端点，用于验证鉴权链路"""
    return {"status": "ok"}
