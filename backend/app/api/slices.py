"""图片切片路由"""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db_dependency
from app.core.deps import get_admin_user
from app.models.problem_slice import ProblemSlice
from app.models.user import User
from app.schemas.problem_slice import ProblemSliceCreate, ProblemSliceResponse
from app.services.image_service import ImageServiceError, crop_image

router = APIRouter()


@router.post("/problem-slices", response_model=ProblemSliceResponse, status_code=status.HTTP_201_CREATED)
def create_slice(
    payload: ProblemSliceCreate,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    try:
        cropped_rel, _, _ = crop_image(
            source_rel_path=payload.source_image_path,
            x=payload.x,
            y=payload.y,
            width=payload.width,
            height=payload.height,
            original_width=payload.original_width,
            original_height=payload.original_height,
        )
    except ImageServiceError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    sl = ProblemSlice(
        source_image_path=payload.source_image_path,
        cropped_image_path=cropped_rel,
        original_width=payload.original_width,
        original_height=payload.original_height,
        x=payload.x,
        y=payload.y,
        width=payload.width,
        height=payload.height,
    )
    db.add(sl)
    db.commit()
    db.refresh(sl)
    return sl


@router.get("/problem-slices", response_model=list[ProblemSliceResponse])
def list_slices(
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    return list(db.scalars(select(ProblemSlice).order_by(ProblemSlice.id.desc())))


@router.get("/problem-slices/{slice_id}", response_model=ProblemSliceResponse)
def get_slice(
    slice_id: int,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    sl = db.get(ProblemSlice, slice_id)
    if not sl:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="切片不存在")
    return sl


@router.delete("/problem-slices/{slice_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_slice(
    slice_id: int,
    db: Annotated[Session, Depends(get_db_dependency)],
    _admin: Annotated[User, Depends(get_admin_user)],
):
    sl = db.get(ProblemSlice, slice_id)
    if not sl:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="切片不存在")
    db.delete(sl)
    db.commit()
