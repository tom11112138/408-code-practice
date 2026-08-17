"""算法答案提交与 DeepSeek 静态评审路由。"""
from __future__ import annotations

import json
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db_dependency
from app.core.deps import get_current_user
from app.core.logging import logger
from app.models.problem import Problem
from app.models.problem_template import ProblemTemplate
from app.models.submission import Submission, SubmissionStatus
from app.models.user import User, UserRole
from app.models.user_problem_status import UserProblemStatus
from app.schemas.submission import (
    AIReviewResponse,
    SubmissionBriefResponse,
    SubmissionDetailResponse,
    SubmissionRunRequest,
)
from app.services.ai_reviewer import AIReviewError, AIReviewResult, ai_reviewer
from app.services.source_validator import SourceValidationError, validate_source

router = APIRouter()


def _load_review_context(
    db: Session, problem_id: int, language: str
) -> tuple[Problem, ProblemTemplate]:
    problem = db.get(Problem, problem_id)
    if not problem or not problem.enabled:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="题目不存在")
    template = db.scalar(
        select(ProblemTemplate).where(
            ProblemTemplate.problem_id == problem_id,
            ProblemTemplate.language == language,
            ProblemTemplate.enabled.is_(True),
        )
    )
    if not template:
        raise HTTPException(status_code=404, detail=f"题目未启用 {language} 模板")
    if not template.reference_solution.strip():
        raise HTTPException(status_code=400, detail="管理员尚未配置该语言的标准答案")
    if not template.optimal_time_complexity.strip() or not template.optimal_space_complexity.strip():
        raise HTTPException(status_code=400, detail="管理员尚未配置最优时间和空间复杂度")
    return problem, template


def _update_problem_progress(
    db: Session, user: User, problem: Problem, submission: Submission, accepted: bool
) -> None:
    progress = db.scalar(
        select(UserProblemStatus).where(
            UserProblemStatus.user_id == user.id,
            UserProblemStatus.problem_id == problem.id,
        )
    )
    if progress is None:
        progress = UserProblemStatus(
            user_id=user.id,
            problem_id=problem.id,
            attempt_count=0,
            wrong_attempt_count=0,
            accepted=False,
        )
        db.add(progress)
        db.flush()
    progress.attempt_count += 1
    if accepted:
        progress.accepted = True
    else:
        progress.wrong_attempt_count += 1
        progress.accepted = False
    progress.last_submission_id = submission.id


def _review_status(review: AIReviewResult) -> SubmissionStatus:
    return {
        "PASS": SubmissionStatus.AI_ACCEPTED,
        "NEEDS_IMPROVEMENT": SubmissionStatus.AI_NEEDS_IMPROVEMENT,
        "FAIL": SubmissionStatus.AI_REJECTED,
    }[review.verdict]


@router.post("/problems/{problem_id}/submit", response_model=SubmissionDetailResponse)
async def submit_problem(
    problem_id: int,
    payload: SubmissionRunRequest,
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """提交答案并由 DeepSeek 对照标准答案进行静态评审。"""
    problem, template = _load_review_context(db, problem_id, payload.language)
    try:
        validate_source(payload.source_code)
    except SourceValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    submission = Submission(
        user_id=current_user.id,
        problem_id=problem.id,
        problem_template_id=template.id,
        language=payload.language,
        source_code=payload.source_code,
        status=SubmissionStatus.AI_REVIEWING,
        is_run_only="N",
        ai_model=settings.DEEPSEEK_MODEL,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    try:
        review = await ai_reviewer.review(
            title=problem.title,
            description=problem.description,
            language=payload.language,
            public_header_code=template.public_header_code,
            function_declaration=template.function_declaration,
            reference_solution=template.reference_solution,
            optimal_time_complexity=template.optimal_time_complexity,
            optimal_space_complexity=template.optimal_space_complexity,
            evaluation_criteria=template.evaluation_criteria,
            source_code=payload.source_code,
        )
        submission.status = _review_status(review)
        submission.review_score = review.score
        submission.review_json = review.model_dump_json()
        submission.ai_error = ""
        _update_problem_progress(
            db,
            current_user,
            problem,
            submission,
            accepted=submission.status == SubmissionStatus.AI_ACCEPTED,
        )
    except AIReviewError as exc:
        logger.error("AI review failed for submission %s: %s", submission.id, exc)
        submission.status = SubmissionStatus.AI_ERROR
        submission.ai_error = str(exc)

    db.add(submission)
    db.commit()
    db.refresh(submission)
    return _to_detail(db, submission)


def _parse_review(submission: Submission) -> AIReviewResponse | None:
    if not submission.review_json:
        return None
    try:
        return AIReviewResponse.model_validate(json.loads(submission.review_json))
    except (ValueError, TypeError):
        logger.warning("invalid stored review JSON for submission %s", submission.id)
        return None


def _to_detail(db: Session, submission: Submission) -> SubmissionDetailResponse:
    problem = db.get(Problem, submission.problem_id)
    return SubmissionDetailResponse(
        id=submission.id,
        user_id=submission.user_id,
        problem_id=submission.problem_id,
        problem_title=problem.title if problem else None,
        problem_template_id=submission.problem_template_id,
        language=submission.language,
        source_code=submission.source_code,
        status=submission.status.value if hasattr(submission.status, "value") else submission.status,
        review_score=submission.review_score,
        review=_parse_review(submission),
        ai_model=submission.ai_model,
        ai_error=submission.ai_error,
        created_at=submission.created_at,
    )


@router.get("/submissions/{sub_id}", response_model=SubmissionDetailResponse)
def get_submission(
    sub_id: int,
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    submission = db.get(Submission, sub_id)
    if not submission:
        raise HTTPException(status_code=404, detail="提交不存在")
    if submission.user_id != current_user.id and current_user.role != UserRole.admin:
        raise HTTPException(status_code=403, detail="无权访问")
    return _to_detail(db, submission)


def _to_brief(submission: Submission, problem: Problem) -> SubmissionBriefResponse:
    return SubmissionBriefResponse(
        id=submission.id,
        problem_id=submission.problem_id,
        problem_title=problem.title,
        language=submission.language,
        status=submission.status.value if hasattr(submission.status, "value") else submission.status,
        review_score=submission.review_score,
        created_at=submission.created_at,
    )


@router.get("/problems/{problem_id}/submissions", response_model=list[SubmissionBriefResponse])
def list_problem_submissions(
    problem_id: int,
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
    limit: int = Query(20, ge=1, le=100),
):
    problem = db.get(Problem, problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="题目不存在")
    submissions = db.scalars(
        select(Submission)
        .where(Submission.user_id == current_user.id, Submission.problem_id == problem_id)
        .order_by(Submission.id.desc())
        .limit(limit)
    ).all()
    return [_to_brief(item, problem) for item in submissions]


@router.get("/submissions", response_model=list[SubmissionBriefResponse])
def list_submissions(
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
    problem_id: int | None = None,
    status_filter: str | None = None,
    limit: int = Query(50, ge=1, le=200),
):
    statement = select(Submission, Problem).join(Problem, Submission.problem_id == Problem.id)
    if current_user.role != UserRole.admin:
        statement = statement.where(Submission.user_id == current_user.id)
    if problem_id is not None:
        statement = statement.where(Submission.problem_id == problem_id)
    if status_filter:
        try:
            statement = statement.where(Submission.status == SubmissionStatus(status_filter))
        except ValueError:
            pass
    rows = db.execute(statement.order_by(Submission.id.desc()).limit(limit)).all()
    return [_to_brief(submission, problem) for submission, problem in rows]
