"""题目模板 schema"""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.models.problem_template import CompilerStandard, Language


class ProblemTemplateCreate(BaseModel):
    language: Language
    public_header_code: str = ""
    internal_header_code: str = ""
    function_declaration: str = ""
    starter_code: str = ""
    judge_code: str = ""
    compiler_standard: CompilerStandard | None = None
    enabled: bool = True


class ProblemTemplateUpdate(BaseModel):
    public_header_code: str | None = None
    internal_header_code: str | None = None
    function_declaration: str | None = None
    starter_code: str | None = None
    judge_code: str | None = None
    compiler_standard: CompilerStandard | None = None
    enabled: bool | None = None


class ProblemTemplateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    problem_id: int
    language: str
    public_header_code: str
    internal_header_code: str
    function_declaration: str
    starter_code: str
    judge_code: str
    compiler_standard: str
    enabled: bool
    created_at: datetime
    updated_at: datetime


class PublicTemplateResponse(BaseModel):
    """普通用户可见字段（不含 judge_code / internal_header_code）"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    problem_id: int
    language: str
    public_header_code: str
    function_declaration: str
    starter_code: str
    compiler_standard: str
