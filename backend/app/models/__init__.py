"""所有 ORM 模型汇总"""
from __future__ import annotations

from app.models.chapter import Chapter
from app.models.draft import Draft
from app.models.problem import Problem
from app.models.problem_slice import ProblemSlice
from app.models.problem_template import ProblemTemplate
from app.models.submission import Submission, SubmissionCaseResult
from app.models.test_case import TestCase
from app.models.user import User, UserRole
from app.models.user_problem_status import UserProblemStatus

__all__ = [
    "Chapter",
    "Draft",
    "Problem",
    "ProblemSlice",
    "ProblemTemplate",
    "Submission",
    "SubmissionCaseResult",
    "TestCase",
    "User",
    "UserRole",
    "UserProblemStatus",
]
