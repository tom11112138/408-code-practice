"""错题 schema"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class WrongProblemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    problem_id: int
    title: str
    chapter_id: int | None = None
    chapter_name: str | None = None
    difficulty: str
    attempt_count: int
    wrong_attempt_count: int
    accepted: bool
    last_status: str | None = None
    last_submission_id: int | None = None
    updated_at: datetime
