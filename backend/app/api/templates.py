"""题目模板路由"""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db_dependency
from app.core.deps import get_admin_user, get_current_user
from app.models.problem import Problem
from app.models.problem_template import Language, ProblemTemplate
from app.models.user import User
from app.schemas.problem_template import (
    ProblemTemplateCreate,
    ProblemTemplateResponse,
    ProblemTemplateUpdate,
    PublicTemplateResponse,
)

router = APIRouter()
public_router = APIRouter()


@router.get("/problems/{problem_id}/templates", response_model=list[ProblemTemplateResponse])
def list_templates(
    problem_id: int,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    p = db.get(Problem, problem_id)
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="题目不存在")
    return list(
        db.scalars(
            select(ProblemTemplate)
            .where(ProblemTemplate.problem_id == problem_id)
            .order_by(ProblemTemplate.id)
        )
    )


@router.post("/problems/{problem_id}/templates", response_model=ProblemTemplateResponse, status_code=status.HTTP_201_CREATED)
def create_template(
    problem_id: int,
    payload: ProblemTemplateCreate,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    p = db.get(Problem, problem_id)
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="题目不存在")
    existing = db.scalar(
        select(ProblemTemplate).where(
            ProblemTemplate.problem_id == problem_id,
            ProblemTemplate.language == payload.language,
        )
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"该题目已存在 {payload.language.value} 模板",
        )
    std = payload.compiler_standard or (
        "cpp17" if payload.language == Language.cpp else "c11"
    )
    tpl = ProblemTemplate(
        problem_id=problem_id,
        language=payload.language,
        public_header_code=payload.public_header_code,
        internal_header_code=payload.internal_header_code,
        function_declaration=payload.function_declaration,
        starter_code=payload.starter_code,
        reference_solution=payload.reference_solution,
        optimal_time_complexity=payload.optimal_time_complexity,
        optimal_space_complexity=payload.optimal_space_complexity,
        evaluation_criteria=payload.evaluation_criteria,
        judge_code="",
        compiler_standard=std,
        enabled=payload.enabled,
    )
    db.add(tpl)
    db.commit()
    db.refresh(tpl)
    return tpl


@router.put("/templates/{template_id}", response_model=ProblemTemplateResponse)
def update_template(
    template_id: int,
    payload: ProblemTemplateUpdate,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    tpl = db.get(ProblemTemplate, template_id)
    if not tpl:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="模板不存在")
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(tpl, k, v)
    db.add(tpl)
    db.commit()
    db.refresh(tpl)
    return tpl


@router.delete("/templates/{template_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_template(
    template_id: int,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    tpl = db.get(ProblemTemplate, template_id)
    if not tpl:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="模板不存在")
    db.delete(tpl)
    db.commit()


# 普通用户只读安全字段
@public_router.get("/problems/{problem_id}/template", response_model=PublicTemplateResponse)
def get_public_template(
    problem_id: int,
    language: str,
    db: Annotated[Session, Depends(get_db_dependency)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    if language not in ("c", "cpp"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="语言仅支持 c / cpp")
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
            detail=f"该题目未配置 {language} 模板或已禁用",
        )
    # 仅返回编辑器所需字段，不含标准答案和内部评审规则。
    return PublicTemplateResponse(
        id=tpl.id,
        problem_id=tpl.problem_id,
        language=tpl.language.value if hasattr(tpl.language, "value") else tpl.language,
        public_header_code=tpl.public_header_code,
        function_declaration=tpl.function_declaration,
        starter_code=tpl.starter_code,
        compiler_standard=tpl.compiler_standard.value
        if hasattr(tpl.compiler_standard, "value")
        else tpl.compiler_standard,
    )
