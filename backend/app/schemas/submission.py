"""DeepSeek 静态评审提交 schema。"""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SubmissionRunRequest(BaseModel):
    language: str = Field(pattern=r"^(c|cpp)$")
    source_code: str = Field(min_length=1)


class AIReviewResponse(BaseModel):
    verdict: Literal["PASS", "NEEDS_IMPROVEMENT", "FAIL"]
    score: int = Field(ge=0, le=100)
    syntax_valid: bool
    requirements_met: bool
    logic_correct: bool
    time_complexity: str
    time_optimal: bool
    space_complexity: str
    space_optimal: bool
    summary: str
    issues: list[str] = Field(default_factory=list)
    suggestions: list[str] = Field(default_factory=list)
    edge_cases: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0, le=1)


class SubmissionBriefResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    problem_id: int
    problem_title: str | None = None
    language: str
    status: str
    review_score: int | None = None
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
    review_score: int | None = None
    review: AIReviewResponse | None = None
    ai_model: str = ""
    ai_error: str = ""
    created_at: datetime
