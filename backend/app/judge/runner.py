"""判题器接口与数据结构"""
from __future__ import annotations

import abc
from dataclasses import dataclass, field
from typing import Literal

# 复用模型中的状态枚举字符串值，避免循环导入，这里直接使用字符串
SubmissionStatus = Literal[
    "PENDING",
    "COMPILING",
    "RUNNING",
    "ACCEPTED",
    "WRONG_ANSWER",
    "COMPILATION_ERROR",
    "RUNTIME_ERROR",
    "TIME_LIMIT_EXCEEDED",
    "MEMORY_LIMIT_EXCEEDED",
    "OUTPUT_LIMIT_EXCEEDED",
    "SYSTEM_ERROR",
]

CaseStatus = Literal[
    "ACCEPTED",
    "WRONG_ANSWER",
    "RUNTIME_ERROR",
    "TIME_LIMIT_EXCEEDED",
    "MEMORY_LIMIT_EXCEEDED",
    "SYSTEM_ERROR",
]


@dataclass
class TestCaseSpec:
    """单个测试点规格"""

    case_id: int
    name: str
    is_public: bool
    category: str
    score: int


@dataclass
class JudgeInput:
    """判题输入"""

    submission_uuid: str
    language: Literal["c", "cpp"]
    compiler_standard: str
    public_header_code: str
    internal_header_code: str
    user_code: str
    judge_code: str
    time_limit_ms: int
    memory_limit_mb: int
    test_cases: list[TestCaseSpec] = field(default_factory=list)
    run_public_only: bool = False


@dataclass
class CaseResult:
    """单测试点结果"""

    case_id: int
    name: str
    is_public: bool
    category: str
    status: CaseStatus
    execution_time_ms: int
    exit_code: int
    output: str
    error_message: str


@dataclass
class JudgeResult:
    """整体判题结果"""

    status: SubmissionStatus
    compile_output: str
    runtime_output: str
    execution_time_ms: int
    passed_count: int
    total_count: int
    case_results: list[CaseResult] = field(default_factory=list)


@dataclass
class JudgeOutput:
    """判题输出（包含结果与是否成功）"""

    ok: bool
    result: JudgeResult
    error: str = ""


class JudgeRunner(abc.ABC):
    """判题器接口，可替换为 Docker 或 Fake 实现"""

    @abc.abstractmethod
    async def run(self, data: JudgeInput) -> JudgeOutput:
        """执行判题"""
        raise NotImplementedError

    @abc.abstractmethod
    async def available(self) -> bool:
        """检查判题器是否可用"""
        raise NotImplementedError


def aggregate_status(
    compile_ok: bool,
    cases: list[CaseResult],
    system_error: bool = False,
) -> SubmissionStatus:
    """根据编译与测试点结果汇总最终状态"""
    if system_error:
        return "SYSTEM_ERROR"
    if not compile_ok:
        return "COMPILATION_ERROR"
    if not cases:
        return "SYSTEM_ERROR"
    has_tle = any(c.status == "TIME_LIMIT_EXCEEDED" for c in cases)
    has_mle = any(c.status == "MEMORY_LIMIT_EXCEEDED" for c in cases)
    has_re = any(c.status == "RUNTIME_ERROR" for c in cases)
    has_wa = any(c.status == "WRONG_ANSWER" for c in cases)
    has_sys = any(c.status == "SYSTEM_ERROR" for c in cases)
    if has_sys:
        return "SYSTEM_ERROR"
    if has_tle:
        return "TIME_LIMIT_EXCEEDED"
    if has_mle:
        return "MEMORY_LIMIT_EXCEEDED"
    if has_re:
        return "RUNTIME_ERROR"
    if has_wa:
        return "WRONG_ANSWER"
    return "ACCEPTED"
