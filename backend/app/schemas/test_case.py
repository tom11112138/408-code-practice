"""测试点 schema"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.test_case import TestCategory


class TestCaseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=128)
    case_id: int = Field(ge=1)
    is_public: bool = False
    category: TestCategory = TestCategory.normal
    score: int = Field(default=10, ge=0, le=1000)
    sort_order: int = Field(default=0, ge=0)
    enabled: bool = True


class TestCaseUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=128)
    case_id: int | None = Field(default=None, ge=1)
    is_public: bool | None = None
    category: TestCategory | None = None
    score: int | None = Field(default=None, ge=0, le=1000)
    sort_order: int | None = Field(default=None, ge=0)
    enabled: bool | None = None


class TestCaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    problem_template_id: int
    name: str
    case_id: int
    is_public: bool
    category: str
    score: int
    sort_order: int
    enabled: bool
    created_at: datetime
