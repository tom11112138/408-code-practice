"""图片上传路由"""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.core.deps import get_admin_user
from app.models.user import User
from app.services.image_service import ImageServiceError, verify_and_save_upload

router = APIRouter()


@router.post("/images/upload")
async def upload_image(
    _admin: Annotated[User, Depends(get_admin_user)],
    file: UploadFile = File(...),
):
    """上传试卷图片，返回相对路径与尺寸"""
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="文件名为空")
    file_bytes = await file.read()
    try:
        rel_path, width, height = verify_and_save_upload(file_bytes, file.filename)
    except ImageServiceError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return {
        "path": rel_path,
        "width": width,
        "height": height,
        "url": f"/{rel_path}",
    }
