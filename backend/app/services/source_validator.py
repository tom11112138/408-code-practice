"""AI 评审前的用户答案长度校验。"""
from __future__ import annotations

from app.core.config import settings


class SourceValidationError(ValueError):
    pass


def validate_source(source_code: str) -> None:
    if not source_code or not source_code.strip():
        raise SourceValidationError("代码不能为空")
    if len(source_code.encode("utf-8")) > settings.max_source_code_size_bytes:
        raise SourceValidationError(
            f"代码长度超出限制（最大 {settings.MAX_SOURCE_CODE_SIZE_KB}KB）"
        )
