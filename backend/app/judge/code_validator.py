"""用户代码基础校验（仅减少误操作，安全依赖 Docker 隔离）"""
from __future__ import annotations

import re

from app.core.config import settings

# 禁用模式（仅用于减少误操作，非安全措施）
FORBIDDEN_PATTERNS = [
    re.compile(r"\bint\s+main\s*\("),
    re.compile(r"\bmain\s*\("),
    re.compile(r"^\s*#\s*include\b", re.MULTILINE),
    re.compile(r"^\s*#\s*pragma\b", re.MULTILINE),
    re.compile(r"^\s*#\s*define\b", re.MULTILINE),
    re.compile(r"^\s*#\s*undef\b", re.MULTILINE),
]


class CodeValidationError(Exception):
    pass


def validate_user_code(source_code: str) -> None:
    """校验用户代码长度与基础禁用模式"""
    if not source_code or not source_code.strip():
        raise CodeValidationError("代码不能为空")

    max_bytes = settings.max_source_code_size_bytes
    if len(source_code.encode("utf-8")) > max_bytes:
        raise CodeValidationError(
            f"代码长度超出限制（最大 {settings.MAX_SOURCE_CODE_SIZE_KB}KB）"
        )

    for pattern in FORBIDDEN_PATTERNS:
        if pattern.search(source_code):
            raise CodeValidationError(
                "代码中包含不允许的内容（main 函数 / 预处理指令等），请只提交函数实现"
            )
