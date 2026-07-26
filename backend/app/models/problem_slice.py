"""ProblemSlice 模型（题目图片切片）"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ProblemSlice(Base):
    __tablename__ = "problem_slices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_image_path: Mapped[str] = mapped_column(Text, nullable=False)
    cropped_image_path: Mapped[str] = mapped_column(Text, nullable=False)
    original_width: Mapped[int] = mapped_column(Integer, nullable=False)
    original_height: Mapped[int] = mapped_column(Integer, nullable=False)
    x: Mapped[int] = mapped_column(Integer, nullable=False)
    y: Mapped[int] = mapped_column(Integer, nullable=False)
    width: Mapped[int] = mapped_column(Integer, nullable=False)
    height: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<ProblemSlice id={self.id} x={self.x} y={self.y} w={self.width} h={self.height}>"
