"""Fake 判题器：用于业务测试与 CI 环境（无 Docker）"""
from __future__ import annotations

import asyncio
import re

from app.judge.runner import (
    CaseResult,
    JudgeInput,
    JudgeOutput,
    JudgeResult,
    JudgeRunner,
    aggregate_status,
)


class FakeJudgeRunner(JudgeRunner):
    """不调用 Docker 的假判题器。

    通过对用户代码与判题代码做简单启发式判断返回结果，
    仅用于业务测试链路，不能替代真实判题。
    """

    async def available(self) -> bool:
        return True

    async def run(self, data: JudgeInput) -> JudgeOutput:
        await asyncio.sleep(0.05)

        user = data.user_code
        cases_to_run = [
            tc for tc in data.test_cases if (tc.is_public if data.run_public_only else True)
        ]

        # 启发式：检测编译错误（明显的语法问题）
        compile_output = ""
        compile_ok = True
        if "}}}" in user.replace(" ", ""):
            compile_output = "fake: unmatched braces"
            compile_ok = False

        case_results: list[CaseResult] = []
        if not compile_ok:
            status = "COMPILATION_ERROR"
        else:
            # 启发式：含 reverse 字样认为正确；含 wrong 字样判 WA；sleep 判 TLE
            for tc in cases_to_run:
                if "while(1)" in user or "while (1)" in user:
                    case_status = "TIME_LIMIT_EXCEEDED"
                elif "wrong" in user.lower():
                    case_status = "WRONG_ANSWER"
                elif "segv" in user.lower() or "abort" in user.lower():
                    case_status = "RUNTIME_ERROR"
                else:
                    case_status = "ACCEPTED"
                case_results.append(
                    CaseResult(
                        case_id=tc.case_id,
                        name=tc.name,
                        is_public=tc.is_public,
                        category=tc.category,
                        status=case_status,  # type: ignore[arg-type]
                        execution_time_ms=1,
                        exit_code=0 if case_status == "ACCEPTED" else 1,
                        output="",
                        error_message="",
                    )
                )
            status = aggregate_status(compile_ok, case_results)

        passed = sum(1 for c in case_results if c.status == "ACCEPTED")
        result = JudgeResult(
            status=status,  # type: ignore[arg-type]
            compile_output=compile_output,
            runtime_output="",
            execution_time_ms=sum(c.execution_time_ms for c in case_results),
            passed_count=passed,
            total_count=len(case_results),
            case_results=case_results,
        )
        return JudgeOutput(ok=True, result=result)
