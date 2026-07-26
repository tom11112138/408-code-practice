"""测试点路由"""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db_dependency
from app.core.deps import get_admin_user
from app.models.problem_template import ProblemTemplate
from app.models.test_case import TestCase
from app.models.user import User
from app.schemas.test_case import TestCaseCreate, TestCaseResponse, TestCaseUpdate

router = APIRouter()


@router.get("/templates/{template_id}/test-cases", response_model=list[TestCaseResponse])
def list_test_cases(
    template_id: int,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    tpl = db.get(ProblemTemplate, template_id)
    if not tpl:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="模板不存在")
    return list(
        db.scalars(
            select(TestCase)
            .where(TestCase.problem_template_id == template_id)
            .order_by(TestCase.sort_order, TestCase.case_id)
        )
    )


@router.post("/templates/{template_id}/test-cases", response_model=TestCaseResponse, status_code=status.HTTP_201_CREATED)
def create_test_case(
    template_id: int,
    payload: TestCaseCreate,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    tpl = db.get(ProblemTemplate, template_id)
    if not tpl:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="模板不存在")
    existing = db.scalar(
        select(TestCase).where(
            TestCase.problem_template_id == template_id,
            TestCase.case_id == payload.case_id,
        )
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"case_id={payload.case_id} 已存在",
        )
    tc = TestCase(
        problem_template_id=template_id,
        name=payload.name,
        case_id=payload.case_id,
        is_public=payload.is_public,
        category=payload.category,
        score=payload.score,
        sort_order=payload.sort_order,
        enabled=payload.enabled,
    )
    db.add(tc)
    db.commit()
    db.refresh(tc)
    return tc


@router.put("/test-cases/{test_case_id}", response_model=TestCaseResponse)
def update_test_case(
    test_case_id: int,
    payload: TestCaseUpdate,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    tc = db.get(TestCase, test_case_id)
    if not tc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="测试点不存在")
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(tc, k, v)
    db.add(tc)
    db.commit()
    db.refresh(tc)
    return tc


@router.delete("/test-cases/{test_case_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_test_case(
    test_case_id: int,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    tc = db.get(TestCase, test_case_id)
    if not tc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="测试点不存在")
    db.delete(tc)
    db.commit()
