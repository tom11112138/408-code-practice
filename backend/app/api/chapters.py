"""章节路由"""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db_dependency
from app.core.deps import get_admin_user
from app.models.chapter import Chapter
from app.models.problem import Problem
from app.models.user import User
from app.schemas.chapter import ChapterCreate, ChapterResponse, ChapterUpdate

router = APIRouter()
admin_router = APIRouter()


@router.get("/chapters", response_model=list[ChapterResponse])
def list_chapters(
    db: Annotated[Session, Depends(get_db_dependency)],
    include_disabled: bool = False,
):
    stmt = select(Chapter).order_by(Chapter.sort_order, Chapter.id)
    if not include_disabled:
        stmt = stmt.where(Chapter.enabled.is_(True))
    return list(db.scalars(stmt))


@admin_router.post("/chapters", response_model=ChapterResponse, status_code=status.HTTP_201_CREATED)
def create_chapter(
    payload: ChapterCreate,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    chapter = Chapter(name=payload.name, sort_order=payload.sort_order, enabled=payload.enabled)
    db.add(chapter)
    db.commit()
    db.refresh(chapter)
    return chapter


@admin_router.put("/chapters/{chapter_id}", response_model=ChapterResponse)
def update_chapter(
    chapter_id: int,
    payload: ChapterUpdate,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    chapter = db.get(Chapter, chapter_id)
    if not chapter:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="章节不存在")
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(chapter, k, v)
    db.add(chapter)
    db.commit()
    db.refresh(chapter)
    return chapter


@admin_router.delete("/chapters/{chapter_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_chapter(
    chapter_id: int,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    chapter = db.get(Chapter, chapter_id)
    if not chapter:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="章节不存在")
    count = db.scalar(
        select(Problem).where(Problem.chapter_id == chapter_id).limit(1)
    )
    if count is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该章节下仍有题目，请先迁移或删除题目",
        )
    db.delete(chapter)
    db.commit()
