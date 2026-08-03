"""API 路由聚合"""
from __future__ import annotations

from fastapi import APIRouter

from app.api import (
    auth,
    chapters,
    drafts,
    health,
    images,
    problems,
    slices,
    submissions,
    templates,
    test_cases,
    wrong_problems,
)

api_router = APIRouter()
api_router.include_router(health.router, prefix="/api", tags=["health"])
api_router.include_router(auth.router, prefix="/api/auth", tags=["auth"])
api_router.include_router(chapters.router, prefix="/api", tags=["chapters"])
api_router.include_router(problems.router, prefix="/api", tags=["problems"])
api_router.include_router(drafts.router, prefix="/api", tags=["drafts"])
api_router.include_router(submissions.router, prefix="/api", tags=["submissions"])
api_router.include_router(wrong_problems.router, prefix="/api", tags=["wrong-problems"])
api_router.include_router(templates.public_router, prefix="/api", tags=["templates"])

admin_router = APIRouter()
admin_router.include_router(chapters.admin_router, prefix="/api/admin", tags=["admin-chapters"])
admin_router.include_router(problems.admin_router, prefix="/api/admin", tags=["admin-problems"])
admin_router.include_router(images.router, prefix="/api/admin", tags=["admin-images"])
admin_router.include_router(slices.router, prefix="/api/admin", tags=["admin-slices"])
admin_router.include_router(templates.router, prefix="/api/admin", tags=["admin-templates"])
admin_router.include_router(test_cases.router, prefix="/api/admin", tags=["admin-test-cases"])

__all__ = ["admin_router", "api_router"]
