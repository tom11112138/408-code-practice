"""草稿路由"""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db_dependency
from app.core.deps import get_current_user
from app.models.draft import Draft
from app.models.problem import Problem
from app.models.user import User
from app.schemas.submission import SubmissionRunRequest

router = APIRouter()


@router.get("/problems/{problem_id}/draft")
def get_draft(
    problem_id: int,
    language: str,
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    if language not in ("c", "cpp"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="语言仅支持 c / cpp")
    p = db.get(Problem, problem_id)
    if not p or not p.enabled:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="题目不存在")
    draft = db.scalar(
        select(Draft).where(
            Draft.user_id == current_user.id,
            Draft.problem_id == problem_id,
            Draft.language == language,
        )
    )
    return {"source_code": draft.source_code if draft else "", "found": draft is not None}


@router.put("/problems/{problem_id}/draft")
def save_draft(
    problem_id: int,
    payload: SubmissionRunRequest,
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    p = db.get(Problem, problem_id)
    if not p or not p.enabled:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="题目不存在")
    draft = db.scalar(
        select(Draft).where(
            Draft.user_id == current_user.id,
            Draft.problem_id == problem_id,
            Draft.language == payload.language,
        )
    )
    if draft:
        draft.source_code = payload.source_code
    else:
        draft = Draft(
            user_id=current_user.id,
            problem_id=problem_id,
            language=payload.language,
            source_code=payload.source_code,
        )
    db.add(draft)
    db.commit()
    return {"message": "草稿已保存"}
