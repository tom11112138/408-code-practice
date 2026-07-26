"""错题路由"""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db_dependency
from app.core.deps import get_current_user
from app.models.chapter import Chapter
from app.models.problem import Problem
from app.models.submission import Submission, SubmissionStatus
from app.models.user import User
from app.models.user_problem_status import UserProblemStatus
from app.schemas.wrong_problem import WrongProblemResponse

router = APIRouter()


@router.get("/wrong-problems", response_model=list[WrongProblemResponse])
def list_wrong_problems(
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
    resolved: bool | None = None,
    chapter_id: int | None = None,
    limit: int = Query(100, ge=1, le=500),
):
    stmt = (
        select(UserProblemStatus, Problem, Chapter)
        .join(Problem, UserProblemStatus.problem_id == Problem.id)
        .outerjoin(Chapter, Problem.chapter_id == Chapter.id)
        .where(UserProblemStatus.user_id == current_user.id)
    )
    # 错题定义：曾经做错过（wrong_attempt_count > 0）
    stmt = stmt.where(UserProblemStatus.wrong_attempt_count > 0)
    if resolved is True:
        stmt = stmt.where(UserProblemStatus.accepted.is_(True))
    elif resolved is False:
        stmt = stmt.where(UserProblemStatus.accepted.is_(False))
    if chapter_id is not None:
        stmt = stmt.where(Problem.chapter_id == chapter_id)

    rows = db.execute(stmt.order_by(UserProblemStatus.updated_at.desc()).limit(limit)).all()

    results: list[WrongProblemResponse] = []
    for ups, p, ch in rows:
        last_status = None
        if ups.last_submission_id:
            sub = db.get(Submission, ups.last_submission_id)
            if sub:
                last_status = sub.status.value if hasattr(sub.status, "value") else sub.status
        results.append(
            WrongProblemResponse(
                problem_id=p.id,
                title=p.title,
                chapter_id=p.chapter_id,
                chapter_name=ch.name if ch else None,
                difficulty=p.difficulty.value if hasattr(p.difficulty, "value") else p.difficulty,
                attempt_count=ups.attempt_count,
                wrong_attempt_count=ups.wrong_attempt_count,
                accepted=ups.accepted,
                last_status=last_status,
                last_submission_id=ups.last_submission_id,
                updated_at=ups.updated_at,
            )
        )
    return results
