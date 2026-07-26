"""判题临时目录管理"""
from __future__ import annotations

import os
import shutil
import time
from pathlib import Path

from app.core.config import settings
from app.core.logging import logger


def judge_root() -> Path:
    return Path(settings.JUDGE_WORK_ROOT)


def make_workdir(submission_uuid: str) -> Path:
    """为单次提交创建唯一工作目录"""
    root = judge_root()
    root.mkdir(parents=True, exist_ok=True)
    workdir = root / submission_uuid
    workdir.mkdir(parents=True, exist_ok=False)
    (workdir / "output").mkdir(parents=True, exist_ok=True)
    return workdir


def cleanup_workdir(workdir: Path) -> None:
    """清理单个工作目录"""
    try:
        if workdir.exists():
            shutil.rmtree(workdir, ignore_errors=False)
            logger.info("cleaned workdir %s", workdir)
    except Exception as exc:
        logger.warning("failed to cleanup workdir %s: %s", workdir, exc)


def cleanup_stale_dirs(max_age_seconds: int = 3600) -> None:
    """清理超过 max_age_seconds 的残留判题目录，启动时调用"""
    root = judge_root()
    if not root.exists():
        return
    now = time.time()
    for entry in root.iterdir():
        if not entry.is_dir():
            continue
        try:
            mtime = entry.stat().st_mtime
        except OSError:
            continue
        if now - mtime > max_age_seconds:
            try:
                shutil.rmtree(entry, ignore_errors=False)
                logger.info("startup cleanup stale dir %s", entry)
            except Exception as exc:
                logger.warning("startup cleanup failed for %s: %s", entry, exc)


def safe_path(base: Path, *parts: str) -> Path:
    """防止路径穿越：确保结果路径仍在 base 之下"""
    base = base.resolve()
    target = (base.joinpath(*parts)).resolve()
    if not str(target).startswith(str(base)):
        raise ValueError("path traversal detected")
    return target
