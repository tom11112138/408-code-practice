"""题目模板 schema"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.problem_template import CompilerStandard, Language


class ProblemTemplateCreate(BaseModel):
    language: Language
    public_header_code: str = ""
    internal_header_code: str = ""
    function_declaration: str = ""
    starter_code: str = ""
    reference_solution: str = ""
    optimal_time_complexity: str = ""
    optimal_space_complexity: str = ""
    evaluation_criteria: str = ""
    compiler_standard: CompilerStandard | None = None
    enabled: bool = True


class ProblemTemplateUpdate(BaseModel):
    public_header_code: str | None = None
    internal_header_code: str | None = None
    function_declaration: str | None = None
    starter_code: str | None = None
    reference_solution: str | None = None
    optimal_time_complexity: str | None = None
    optimal_space_complexity: str | None = None
    evaluation_criteria: str | None = None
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
    reference_solution: str
    optimal_time_complexity: str
    optimal_space_complexity: str
    evaluation_criteria: str
    compiler_standard: str
    enabled: bool
    created_at: datetime
    updated_at: datetime


class PublicTemplateResponse(BaseModel):
    """普通用户可见字段（不包含标准答案与内部评审规则）"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    problem_id: int
    language: str
    public_header_code: str
    function_declaration: str
    starter_code: str
    compiler_standard: str
