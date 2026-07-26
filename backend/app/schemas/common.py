"""通用响应 schema"""
from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class MessageResponse(BaseModel):
    message: str


class ApiResponse(BaseModel, Generic[T]):
    code: int = Field(default=0, description="0 表示成功")
    message: str = Field(default="ok")
    data: T | None = None


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
