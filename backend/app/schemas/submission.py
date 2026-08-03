"""提交与判题 schema"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.submission import CaseStatus, SubmissionStatus


class SubmissionRunRequest(BaseModel):
    """运行公开测试"""

    language: str = Field(pattern=r"^(c|cpp)$")
    source_code: str = Field(min_length=1)


class SubmitRequest(BaseModel):
    language: str = Field(pattern=r"^(c|cpp)$")
    source_code: str = Field(min_length=1)


class CaseResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    test_case_id: int
    case_id: int | None = None
    name: str | None = None
    category: str | None = None
    test_case_name: str | None = None
    test_case_category: str | None = None
    is_public: bool | None = None
    status: str
    execution_time_ms: int
    exit_code: int
    output: str
    error_message: str


class SubmissionBriefResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    problem_id: int
    problem_title: str | None = None
    language: str
    status: str
    passed_count: int
    total_count: int
    execution_time_ms: int
    is_run_only: bool = False
    created_at: datetime


class SubmissionDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    problem_id: int
    problem_title: str | None = None
    problem_template_id: int
    language: str
    source_code: str
    status: str
    compile_output: str
    runtime_output: str
    execution_time_ms: int
    passed_count: int
    total_count: int
    is_run_only: bool = False
    created_at: datetime
    case_results: list[CaseResultResponse] = Field(default_factory=list)


class SubmissionSummaryResponse(BaseModel):
    """单测试点摘要"""

    test_case_id: int
    name: str
    category: str
    is_public: bool
    status: str
    execution_time_ms: int
    passed: bool
