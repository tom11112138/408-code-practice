"""Submission 与 SubmissionCaseResult 模型"""
from __future__ import annotations

import enum
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.test_case import TestCase


class SubmissionStatus(str, enum.Enum):
    PENDING = "PENDING"
    COMPILING = "COMPILING"
    RUNNING = "RUNNING"
    ACCEPTED = "ACCEPTED"
    WRONG_ANSWER = "WRONG_ANSWER"
    COMPILATION_ERROR = "COMPILATION_ERROR"
    RUNTIME_ERROR = "RUNTIME_ERROR"
    TIME_LIMIT_EXCEEDED = "TIME_LIMIT_EXCEEDED"
    MEMORY_LIMIT_EXCEEDED = "MEMORY_LIMIT_EXCEEDED"
    OUTPUT_LIMIT_EXCEEDED = "OUTPUT_LIMIT_EXCEEDED"
    SYSTEM_ERROR = "SYSTEM_ERROR"
    AI_REVIEWING = "AI_REVIEWING"
    AI_ACCEPTED = "AI_ACCEPTED"
    AI_NEEDS_IMPROVEMENT = "AI_NEEDS_IMPROVEMENT"
    AI_REJECTED = "AI_REJECTED"
    AI_ERROR = "AI_ERROR"


class CaseStatus(str, enum.Enum):
    ACCEPTED = "ACCEPTED"
    WRONG_ANSWER = "WRONG_ANSWER"
    RUNTIME_ERROR = "RUNTIME_ERROR"
    TIME_LIMIT_EXCEEDED = "TIME_LIMIT_EXCEEDED"
    MEMORY_LIMIT_EXCEEDED = "MEMORY_LIMIT_EXCEEDED"
    SYSTEM_ERROR = "SYSTEM_ERROR"


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    problem_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("problems.id", ondelete="CASCADE"), nullable=False, index=True
    )
    problem_template_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("problem_templates.id", ondelete="CASCADE"), nullable=False
    )
    language: Mapped[str] = mapped_column(String(8), nullable=False)
    source_code: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[SubmissionStatus] = mapped_column(
        Enum(SubmissionStatus, native_enum=False, length=32),
        default=SubmissionStatus.PENDING,
        nullable=False,
    )
    compile_output: Mapped[str] = mapped_column(Text, default="", nullable=False)
    runtime_output: Mapped[str] = mapped_column(Text, default="", nullable=False)
    execution_time_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    passed_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_run_only: Mapped[bool] = mapped_column(
        String(1), default="N", nullable=False
    )  # 'Y'/'N' 用 String 节省空间
    review_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    review_json: Mapped[str] = mapped_column(Text, default="", nullable=False)
    ai_model: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    ai_error: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    case_results: Mapped[list["SubmissionCaseResult"]] = relationship(
        back_populates="submission", lazy="selectin", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Submission id={self.id} status={self.status}>"


class SubmissionCaseResult(Base):
    __tablename__ = "submission_case_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    submission_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    test_case_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("test_cases.id", ondelete="CASCADE"), nullable=False
    )
    status: Mapped[CaseStatus] = mapped_column(
        Enum(CaseStatus, native_enum=False, length=32),
        default=CaseStatus.SYSTEM_ERROR,
        nullable=False,
    )
    execution_time_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    exit_code: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    output: Mapped[str] = mapped_column(Text, default="", nullable=False)
    error_message: Mapped[str] = mapped_column(Text, default="", nullable=False)

    submission: Mapped["Submission"] = relationship(back_populates="case_results")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<SubmissionCaseResult id={self.id} status={self.status}>"
