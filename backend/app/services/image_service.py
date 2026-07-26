"""图片上传与裁剪服务"""
from __future__ import annotations

import io
import uuid
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from app.core.config import settings
from app.core.logging import logger

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
EXT_MAP = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}


class ImageServiceError(Exception):
    pass


def _ensure_dirs() -> None:
    settings.UPLOAD_SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    settings.UPLOAD_CROPPED_DIR.mkdir(parents=True, exist_ok=True)


def verify_and_save_upload(file_bytes: bytes, declared_filename: str) -> tuple[str, int, int]:
    """校验真实图片格式并保存，返回 (相对路径, 宽, 高)"""
    _ensure_dirs()
    if len(file_bytes) > settings.max_upload_size_bytes:
        raise ImageServiceError(
            f"文件过大，最大允许 {settings.MAX_UPLOAD_SIZE_MB}MB"
        )

    try:
        img = Image.open(io.BytesIO(file_bytes))
        img.verify()
    except UnidentifiedImageError as exc:
        raise ImageServiceError("不是有效的图片文件") from exc
    except Exception as exc:
        raise ImageServiceError(f"图片校验失败: {exc}") from exc

    # 重新打开以获取真实信息
    img = Image.open(io.BytesIO(file_bytes))
    fmt = (img.format or "").upper()
    if fmt not in ALLOWED_FORMATS:
        raise ImageServiceError(f"不支持的图片格式: {fmt}")

    ext = EXT_MAP[fmt]
    # 使用 UUID 文件名，忽略用户原始文件名
    safe_name = f"{uuid.uuid4().hex}.{ext}"
    dest = settings.UPLOAD_SOURCE_DIR / safe_name

    # 防止路径穿越：dest 必须在上传目录内
    try:
        dest.resolve().relative_to(settings.UPLOAD_SOURCE_DIR.resolve())
    except ValueError as exc:
        raise ImageServiceError("非法文件路径") from exc

    # 转换为 RGB 并重新保存（消除潜在恶意内容）
    if img.mode in ("RGBA", "P", "LA"):
        save_img = img.convert("RGB")
    else:
        save_img = img
    save_img.save(dest, format=fmt if fmt != "JPEG" else "JPEG", quality=95)

    width, height = save_img.size
    rel_path = f"uploads/source/{safe_name}"
    logger.info("image uploaded rel=%s size=%dx%d", rel_path, width, height)
    return rel_path, width, height


def get_source_abs_path(rel_path: str) -> Path:
    """根据相对路径返回绝对路径，防止穿越"""
    base = settings.DATA_DIR.resolve()
    target = (base / rel_path).resolve()
    try:
        target.relative_to(base)
    except ValueError as exc:
        raise ImageServiceError("非法文件路径") from exc
    return target


def crop_image(
    source_rel_path: str,
    x: int,
    y: int,
    width: int,
    height: int,
    original_width: int,
    original_height: int,
) -> tuple[str, int, int]:
    """使用 Pillow 真实裁剪，返回 (裁剪图相对路径, 原图宽, 原图高)"""
    _ensure_dirs()

    # 校验坐标范围
    if x < 0 or y < 0 or width <= 0 or height <= 0:
        raise ImageServiceError("裁剪坐标非法：x/y 不能为负，宽高必须大于 0")
    if x + width > original_width or y + height > original_height:
        raise ImageServiceError("裁剪区域超出原图范围")

    src_abs = get_source_abs_path(source_rel_path)
    if not src_abs.exists():
        raise ImageServiceError(f"源图片不存在: {source_rel_path}")

    try:
        with Image.open(src_abs) as img:
            verified_w, verified_h = img.size
            if verified_w != original_width or verified_h != original_height:
                raise ImageServiceError("原图尺寸与记录不符")
            cropped = img.crop((x, y, x + width, y + height))
            ext = src_abs.suffix.lstrip(".") or "png"
            if ext.lower() == "jpeg":
                ext = "jpg"
            safe_name = f"{uuid.uuid4().hex}.{ext}"
            dest = settings.UPLOAD_CROPPED_DIR / safe_name
            # 转 RGB 保存
            if cropped.mode in ("RGBA", "P", "LA"):
                cropped = cropped.convert("RGB")
            cropped.save(dest, format="PNG" if ext == "png" else ("JPEG" if ext == "jpg" else "WEBP"))
    except ImageServiceError:
        raise
    except Exception as exc:
        raise ImageServiceError(f"裁剪失败: {exc}") from exc

    rel_cropped = f"uploads/cropped/{safe_name}"
    logger.info("image cropped src=%s out=%s", source_rel_path, rel_cropped)
    return rel_cropped, original_width, original_height
