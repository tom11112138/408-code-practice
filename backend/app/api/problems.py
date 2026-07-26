"""题目路由"""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.database import get_db_dependency
from app.core.deps import get_admin_user, get_current_user
from app.models.chapter import Chapter
from app.models.problem import Difficulty, Problem
from app.models.problem_template import ProblemTemplate
from app.models.user import User, UserRole
from app.models.user_problem_status import UserProblemStatus
from app.schemas.problem import (
    ProblemCreate,
    ProblemListItem,
    ProblemListResponse,
    ProblemResponse,
    ProblemUpdate,
)

router = APIRouter()
admin_router = APIRouter()


def _to_response(p: Problem, chapter: Chapter | None = None) -> ProblemResponse:
    return ProblemResponse(
        id=p.id,
        title=p.title,
        description=p.description,
        image_path=p.image_path,
        source_year=p.source_year,
        source_number=p.source_number,
        chapter_id=p.chapter_id,
        chapter_name=chapter.name if chapter else None,
        difficulty=p.difficulty.value if hasattr(p.difficulty, "value") else p.difficulty,
        time_limit_ms=p.time_limit_ms,
        memory_limit_mb=p.memory_limit_mb,
        enabled=p.enabled,
        created_at=p.created_at,
        updated_at=p.updated_at,
        templates=[],
    )


@router.get("/problems", response_model=ProblemListResponse)
def list_problems(
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
    chapter_id: int | None = None,
    difficulty: str | None = None,
    enabled: bool | None = None,
    keyword: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    # 普通用户只看 enabled 题目
    base = select(Problem, Chapter).outerjoin(Chapter, Problem.chapter_id == Chapter.id)
    base = base.where(Problem.enabled.is_(True)) if enabled is None else base.where(
        Problem.enabled.is_(enabled)
    )
    if current_user.role != UserRole.admin and enabled is None:
        base = base.where(Problem.enabled.is_(True))

    if chapter_id is not None:
        base = base.where(Problem.chapter_id == chapter_id)
    if difficulty:
        try:
            diff = Difficulty(difficulty)
            base = base.where(Problem.difficulty == diff)
        except ValueError:
            pass
    if keyword:
        kw = f"%{keyword}%"
        base = base.where(or_(Problem.title.ilike(kw), Problem.description.ilike(kw)))

    total_stmt = select(func.count()).select_from(base.subquery())
    total = int(db.scalar(total_stmt) or 0)

    rows = db.execute(
        base.order_by(Problem.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    items: list[ProblemListItem] = []
    for p, ch in rows:
        status_obj = db.scalar(
            select(UserProblemStatus).where(
                UserProblemStatus.user_id == current_user.id,
                UserProblemStatus.problem_id == p.id,
            )
        )
        items.append(
            ProblemListItem(
                id=p.id,
                title=p.title,
                source_year=p.source_year,
                source_number=p.source_number,
                chapter_id=p.chapter_id,
                chapter_name=ch.name if ch else None,
                difficulty=p.difficulty.value if hasattr(p.difficulty, "value") else p.difficulty,
                enabled=p.enabled,
                accepted=status_obj.accepted if status_obj else None,
                attempted=(status_obj.attempt_count > 0) if status_obj else None,
                wrong_attempt_count=status_obj.wrong_attempt_count if status_obj else None,
            )
        )

    return ProblemListResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/problems/{problem_id}", response_model=ProblemResponse)
def get_problem(
    problem_id: int,
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    row = db.execute(
        select(Problem, Chapter).outerjoin(Chapter, Problem.chapter_id == Chapter.id).where(
            Problem.id == problem_id
        )
    ).first()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="题目不存在")
    p, ch = row
    if not p.enabled and current_user.role != UserRole.admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="题目不存在")
    resp = _to_response(p, ch)
    # 普通用户不能看到模板详情中的 judge_code 等
    resp.templates = []
    return resp


@admin_router.post("/problems", response_model=ProblemResponse, status_code=status.HTTP_201_CREATED)
def create_problem(
    payload: ProblemCreate,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    p = Problem(
        title=payload.title,
        description=payload.description,
        image_path=payload.image_path,
        source_year=payload.source_year,
        source_number=payload.source_number,
        chapter_id=payload.chapter_id,
        difficulty=payload.difficulty,
        time_limit_ms=payload.time_limit_ms,
        memory_limit_mb=payload.memory_limit_mb,
        enabled=payload.enabled,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return _to_response(p)


@admin_router.put("/problems/{problem_id}", response_model=ProblemResponse)
def update_problem(
    problem_id: int,
    payload: ProblemUpdate,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    p = db.get(Problem, problem_id)
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="题目不存在")
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(p, k, v)
    db.add(p)
    db.commit()
    db.refresh(p)
    return _to_response(p)


@admin_router.delete("/problems/{problem_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_problem(
    problem_id: int,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    p = db.get(Problem, problem_id)
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="题目不存在")
    db.delete(p)
    db.commit()
