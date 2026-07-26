"""TestCase 模型"""
from __future__ import annotations

import enum
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.problem_template import ProblemTemplate


class TestCategory(str, enum.Enum):
    normal = "normal"
    empty = "empty"
    single = "single"
    duplicate = "duplicate"
    boundary = "boundary"
    large = "large"
    special = "special"


class TestCase(Base):
    __tablename__ = "test_cases"
    __table_args__ = (
        UniqueConstraint("problem_template_id", "case_id", name="uq_template_case"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    problem_template_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("problem_templates.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    case_id: Mapped[int] = mapped_column(Integer, nullable=False)
    is_public: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    category: Mapped[TestCategory] = mapped_column(
        Enum(TestCategory, native_enum=False, length=16),
        default=TestCategory.normal,
        nullable=False,
    )
    score: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    template: Mapped["ProblemTemplate"] = relationship(back_populates="test_cases")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<TestCase id={self.id} case_id={self.case_id} name={self.name!r}>"
