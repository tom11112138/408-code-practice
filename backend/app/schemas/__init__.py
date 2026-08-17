"""Pydantic schemas 汇总"""
from __future__ import annotations

from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    TokenResponse,
    UserCreate,
    UserResponse,
)
from app.schemas.chapter import ChapterCreate, ChapterResponse, ChapterUpdate
from app.schemas.common import ApiResponse, MessageResponse, PaginatedResponse
from app.schemas.problem import (
    ProblemCreate,
    ProblemListResponse,
    ProblemListItem,
    ProblemResponse,
    ProblemUpdate,
)
from app.schemas.problem_slice import (
    ProblemSliceCreate,
    ProblemSliceResponse,
)
from app.schemas.problem_template import (
    ProblemTemplateCreate,
    ProblemTemplateResponse,
    ProblemTemplateUpdate,
    PublicTemplateResponse,
)
from app.schemas.submission import (
    AIReviewResponse,
    SubmissionBriefResponse,
    SubmissionDetailResponse,
    SubmissionRunRequest,
)
from app.schemas.wrong_problem import WrongProblemResponse

__all__ = [
    "ApiResponse",
    "AIReviewResponse",
    "ChangePasswordRequest",
    "ChapterCreate",
    "ChapterResponse",
    "ChapterUpdate",
    "LoginRequest",
    "MessageResponse",
    "PaginatedResponse",
    "ProblemCreate",
    "ProblemListResponse",
    "ProblemListItem",
    "ProblemResponse",
    "ProblemSliceCreate",
    "ProblemSliceResponse",
    "ProblemTemplateCreate",
    "ProblemTemplateResponse",
    "ProblemTemplateUpdate",
    "ProblemUpdate",
    "PublicTemplateResponse",
    "SubmissionBriefResponse",
    "SubmissionDetailResponse",
    "SubmissionRunRequest",
    "TokenResponse",
    "UserCreate",
    "UserResponse",
    "WrongProblemResponse",
]
