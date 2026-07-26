"""题目 schema"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.problem import Difficulty
from app.schemas.problem_template import ProblemTemplateResponse


class ProblemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = ""
    image_path: str | None = None
    source_year: int | None = Field(default=None, ge=1900, le=2100)
    source_number: int | None = Field(default=None, ge=1)
    chapter_id: int | None = None
    difficulty: Difficulty = Difficulty.medium
    time_limit_ms: int = Field(default=1000, ge=100, le=30000)
    memory_limit_mb: int = Field(default=256, ge=16, le=1024)
    enabled: bool = True


class ProblemUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    image_path: str | None = None
    source_year: int | None = Field(default=None, ge=1900, le=2100)
    source_number: int | None = Field(default=None, ge=1)
    chapter_id: int | None = None
    difficulty: Difficulty | None = None
    time_limit_ms: int | None = Field(default=None, ge=100, le=30000)
    memory_limit_mb: int | None = Field(default=None, ge=16, le=1024)
    enabled: bool | None = None


class ProblemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    image_path: str | None = None
    source_year: int | None = None
    source_number: int | None = None
    chapter_id: int | None = None
    chapter_name: str | None = None
    difficulty: str
    time_limit_ms: int
    memory_limit_mb: int
    enabled: bool
    created_at: datetime
    updated_at: datetime
    templates: list[ProblemTemplateResponse] = []


class ProblemListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    source_year: int | None = None
    source_number: int | None = None
    chapter_id: int | None = None
    chapter_name: str | None = None
    difficulty: str
    enabled: bool
    accepted: bool | None = None
    attempted: bool | None = None
    wrong_attempt_count: int | None = None


class ProblemListResponse(BaseModel):
    items: list[ProblemListItem]
    total: int
    page: int
    page_size: int
