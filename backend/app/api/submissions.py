"""提交与判题路由"""
from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db_dependency
from app.core.deps import get_current_user
from app.core.logging import logger
from app.judge.code_validator import CodeValidationError, validate_user_code
from app.judge.manager import judge_manager
from app.judge.runner import JudgeInput, TestCaseSpec
from app.models.problem import Problem
from app.models.problem_template import ProblemTemplate
from app.models.submission import (
    CaseStatus,
    Submission,
    SubmissionCaseResult,
    SubmissionStatus,
)
from app.models.test_case import TestCase
from app.models.user import User, UserRole
from app.models.user_problem_status import UserProblemStatus
from app.schemas.submission import (
    CaseResultResponse,
    SubmissionBriefResponse,
    SubmissionDetailResponse,
    SubmissionRunRequest,
)

router = APIRouter()


def _load_template_or_404(
    db: Session, problem_id: int, language: str
) -> tuple[Problem, ProblemTemplate]:
    p = db.get(Problem, problem_id)
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="题目不存在")
    if not p.enabled:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="题目不存在")
    tpl = db.scalar(
        select(ProblemTemplate).where(
            ProblemTemplate.problem_id == problem_id,
            ProblemTemplate.language == language,
            ProblemTemplate.enabled.is_(True),
        )
    )
    if not tpl:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"题目未启用 {language} 模板",
        )
    return p, tpl


def _build_judge_input(
    problem: Problem,
    tpl: ProblemTemplate,
    user_code: str,
    test_cases: list[TestCase],
    run_public_only: bool,
) -> JudgeInput:
    return JudgeInput(
        submission_uuid=uuid.uuid4().hex,
        language=tpl.language.value if hasattr(tpl.language, "value") else tpl.language,
        compiler_standard=tpl.compiler_standard.value
        if hasattr(tpl.compiler_standard, "value")
        else tpl.compiler_standard,
        public_header_code=tpl.public_header_code,
        internal_header_code=tpl.internal_header_code,
        user_code=user_code,
        judge_code=tpl.judge_code,
        time_limit_ms=problem.time_limit_ms,
        memory_limit_mb=problem.memory_limit_mb,
        test_cases=[
            TestCaseSpec(
                case_id=tc.case_id,
                name=tc.name,
                is_public=tc.is_public,
                category=tc.category.value if hasattr(tc.category, "value") else tc.category,
                score=tc.score,
            )
            for tc in test_cases
            if tc.enabled
        ],
        run_public_only=run_public_only,
    )


def _persist_submission(
    db: Session,
    user: User,
    problem: Problem,
    tpl: ProblemTemplate,
    payload: SubmissionRunRequest,
    output,
    run_only: bool,
) -> Submission:
    sub = Submission(
        user_id=user.id,
        problem_id=problem.id,
        problem_template_id=tpl.id,
        language=payload.language,
        source_code=payload.source_code,
        status=SubmissionStatus(output.result.status),
        compile_output=output.result.compile_output,
        runtime_output=output.result.runtime_output,
        execution_time_ms=output.result.execution_time_ms,
        passed_count=output.result.passed_count,
        total_count=output.result.total_count,
        is_run_only="Y" if run_only else "N",
    )
    db.add(sub)
    db.flush()

    for cr in output.result.case_results:
        tc = db.scalar(
            select(TestCase).where(
                TestCase.problem_template_id == tpl.id,
                TestCase.case_id == cr.case_id,
            )
        )
        result = SubmissionCaseResult(
            submission_id=sub.id,
            test_case_id=tc.id if tc else 0,
            status=CaseStatus(cr.status),
            execution_time_ms=cr.execution_time_ms,
            exit_code=cr.exit_code,
            output=cr.output,
            error_message=cr.error_message,
        )
        db.add(result)

    # 更新做题状态（仅正式提交）
    if not run_only:
        status_obj = db.scalar(
            select(UserProblemStatus).where(
                UserProblemStatus.user_id == user.id,
                UserProblemStatus.problem_id == problem.id,
            )
        )
        if status_obj is None:
            status_obj = UserProblemStatus(
                user_id=user.id,
                problem_id=problem.id,
                attempt_count=0,
                wrong_attempt_count=0,
                accepted=False,
            )
            db.add(status_obj)
            db.flush()
        status_obj.attempt_count += 1
        if output.result.status != SubmissionStatus.ACCEPTED.value:
            status_obj.wrong_attempt_count += 1
            status_obj.accepted = False
        else:
            status_obj.accepted = True
        status_obj.last_submission_id = sub.id

    db.commit()
    db.refresh(sub)
    return sub


async def _do_judge(
    db: Session,
    user: User,
    problem_id: int,
    payload: SubmissionRunRequest,
    run_only: bool,
) -> Submission:
    problem, tpl = _load_template_or_404(db, problem_id, payload.language)
    try:
        validate_user_code(payload.source_code)
    except CodeValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    test_cases = list(
        db.scalars(
            select(TestCase)
            .where(TestCase.problem_template_id == tpl.id)
            .order_by(TestCase.sort_order, TestCase.case_id)
        )
    )
    if not test_cases:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该题目尚未配置测试点",
        )

    judge_input = _build_judge_input(problem, tpl, payload.source_code, test_cases, run_only)
    output = await judge_manager.run(judge_input)
    if not output.ok:
        logger.error("judge system error: %s", output.error)
    sub = _persist_submission(db, user, problem, tpl, payload, output, run_only)
    return sub


@router.post("/problems/{problem_id}/run", response_model=SubmissionDetailResponse)
async def run_problem(
    problem_id: int,
    payload: SubmissionRunRequest,
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """运行公开测试"""
    sub = await _do_judge(db, current_user, problem_id, payload, run_only=True)
    return _to_detail(db, sub)


@router.post("/problems/{problem_id}/submit", response_model=SubmissionDetailResponse)
async def submit_problem(
    problem_id: int,
    payload: SubmissionRunRequest,
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    """正式提交，执行全部测试"""
    sub = await _do_judge(db, current_user, problem_id, payload, run_only=False)
    return _to_detail(db, sub)


def _to_detail(db: Session, sub: Submission) -> SubmissionDetailResponse:
    problem = db.get(Problem, sub.problem_id)
    case_results: list[CaseResultResponse] = []
    for cr in sub.case_results:
        tc = db.get(TestCase, cr.test_case_id)
        case_results.append(
            CaseResultResponse(
                id=cr.id,
                test_case_id=cr.test_case_id,
                case_id=tc.case_id if tc else None,
                name=tc.name if tc else None,
                category=tc.category.value if tc and hasattr(tc.category, "value") else (
                    tc.category if tc else None
                ),
                test_case_name=tc.name if tc else None,
                test_case_category=tc.category.value if tc and hasattr(tc.category, "value") else (
                    tc.category if tc else None
                ),
                is_public=tc.is_public if tc else None,
                status=cr.status.value if hasattr(cr.status, "value") else cr.status,
                execution_time_ms=cr.execution_time_ms,
                exit_code=cr.exit_code,
                output=cr.output,
                error_message=cr.error_message,
            )
        )
    return SubmissionDetailResponse(
        id=sub.id,
        user_id=sub.user_id,
        problem_id=sub.problem_id,
        problem_title=problem.title if problem else None,
        problem_template_id=sub.problem_template_id,
        language=sub.language,
        source_code=sub.source_code,
        status=sub.status.value if hasattr(sub.status, "value") else sub.status,
        compile_output=sub.compile_output,
        runtime_output=sub.runtime_output,
        execution_time_ms=sub.execution_time_ms,
        passed_count=sub.passed_count,
        total_count=sub.total_count,
        is_run_only=sub.is_run_only == "Y",
        created_at=sub.created_at,
        case_results=case_results,
    )


@router.get("/submissions/{sub_id}", response_model=SubmissionDetailResponse)
def get_submission(
    sub_id: int,
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    sub = db.get(Submission, sub_id)
    if not sub:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="提交不存在")
    if sub.user_id != current_user.id and current_user.role != UserRole.admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问")
    return _to_detail(db, sub)


@router.get("/problems/{problem_id}/submissions", response_model=list[SubmissionBriefResponse])
def list_problem_submissions(
    problem_id: int,
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
    limit: int = Query(20, ge=1, le=100),
):
    problem = db.get(Problem, problem_id)
    if not problem:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="题目不存在")
    rows = db.scalars(
        select(Submission)
        .where(
            Submission.user_id == current_user.id,
            Submission.problem_id == problem_id,
        )
        .order_by(Submission.id.desc())
        .limit(limit)
    ).all()
    return [
        SubmissionBriefResponse(
            id=s.id,
            problem_id=s.problem_id,
            problem_title=problem.title,
            language=s.language,
            status=s.status.value if hasattr(s.status, "value") else s.status,
            passed_count=s.passed_count,
            total_count=s.total_count,
            execution_time_ms=s.execution_time_ms,
            is_run_only=s.is_run_only == "Y",
            created_at=s.created_at,
        )
        for s in rows
    ]


@router.get("/submissions", response_model=list[SubmissionBriefResponse])
def list_submissions(
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
    problem_id: int | None = None,
    status_filter: str | None = None,
    limit: int = Query(50, ge=1, le=200),
):
    stmt = select(Submission, Problem).join(Problem, Submission.problem_id == Problem.id)
    if current_user.role != UserRole.admin:
        stmt = stmt.where(Submission.user_id == current_user.id)
    if problem_id is not None:
        stmt = stmt.where(Submission.problem_id == problem_id)
    if status_filter:
        try:
            ss = SubmissionStatus(status_filter)
            stmt = stmt.where(Submission.status == ss)
        except ValueError:
            pass
    rows = db.execute(stmt.order_by(Submission.id.desc()).limit(limit)).all()
    return [
        SubmissionBriefResponse(
            id=s.id,
            problem_id=s.problem_id,
            problem_title=p.title,
            language=s.language,
            status=s.status.value if hasattr(s.status, "value") else s.status,
            passed_count=s.passed_count,
            total_count=s.total_count,
            execution_time_ms=s.execution_time_ms,
            is_run_only=s.is_run_only == "Y",
            created_at=s.created_at,
        )
        for s, p in rows
    ]
