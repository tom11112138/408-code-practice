"""图片切片 schema"""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ProblemSliceCreate(BaseModel):
    source_image_path: str = Field(min_length=1, max_length=512)
    original_width: int = Field(ge=1)
    original_height: int = Field(ge=1)
    x: int = Field(ge=0)
    y: int = Field(ge=0)
    width: int = Field(ge=1)
    height: int = Field(ge=1)

    @model_validator(mode="after")
    def check_bounds(self) -> "ProblemSliceCreate":
        if self.x + self.width > self.original_width:
            raise ValueError("x + width 超出原图宽度")
        if self.y + self.height > self.original_height:
            raise ValueError("y + height 超出原图高度")
        return self


class ProblemSliceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_image_path: str
    cropped_image_path: str
    original_width: int
    original_height: int
    x: int
    y: int
    width: int
    height: int
    created_at: datetime
