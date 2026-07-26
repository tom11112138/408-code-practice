"""章节 schema"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ChapterCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    sort_order: int = Field(default=0, ge=0)
    enabled: bool = True


class ChapterUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=64)
    sort_order: int | None = Field(default=None, ge=0)
    enabled: bool | None = None


class ChapterResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    sort_order: int
    enabled: bool
    created_at: datetime
    updated_at: datetime
