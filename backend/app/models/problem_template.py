"""ProblemTemplate 模型（C/C++ 模板）"""
from __future__ import annotations

import enum
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.problem import Problem
    from app.models.test_case import TestCase


class Language(str, enum.Enum):
    c = "c"
    cpp = "cpp"


class CompilerStandard(str, enum.Enum):
    c11 = "c11"
    cpp17 = "cpp17"


class ProblemTemplate(Base):
    __tablename__ = "problem_templates"
    __table_args__ = (UniqueConstraint("problem_id", "language", name="uq_problem_language"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    problem_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("problems.id", ondelete="CASCADE"), nullable=False
    )
    language: Mapped[Language] = mapped_column(
        Enum(Language, native_enum=False, length=8), nullable=False
    )
    public_header_code: Mapped[str] = mapped_column(Text, default="", nullable=False)
    internal_header_code: Mapped[str] = mapped_column(Text, default="", nullable=False)
    function_declaration: Mapped[str] = mapped_column(Text, default="", nullable=False)
    starter_code: Mapped[str] = mapped_column(Text, default="", nullable=False)
    reference_solution: Mapped[str] = mapped_column(Text, default="", nullable=False)
    optimal_time_complexity: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    optimal_space_complexity: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    evaluation_criteria: Mapped[str] = mapped_column(Text, default="", nullable=False)
    # 以下字段仅为兼容旧数据库，AI 评审流程不再使用。
    judge_code: Mapped[str] = mapped_column(Text, default="", nullable=False)
    compiler_standard: Mapped[CompilerStandard] = mapped_column(
        Enum(CompilerStandard, native_enum=False, length=16),
        default=CompilerStandard.cpp17,
        nullable=False,
    )
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    problem: Mapped["Problem"] = relationship(back_populates="templates")
    test_cases: Mapped[list["TestCase"]] = relationship(
        back_populates="template", lazy="selectin", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<ProblemTemplate id={self.id} problem_id={self.problem_id} lang={self.language}>"
