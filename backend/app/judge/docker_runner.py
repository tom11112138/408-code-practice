"""Docker 判题器：在受限容器中编译与运行用户代码"""
from __future__ import annotations

import asyncio
import math
import subprocess
import time
from pathlib import Path

from app.core.config import settings
from app.core.logging import logger
from app.judge.runner import (
    CaseResult,
    JudgeInput,
    JudgeOutput,
    JudgeResult,
    JudgeRunner,
    aggregate_status,
)
from app.judge.workdir import cleanup_workdir, make_workdir

# 输出截断辅助
_OUTPUT_LIMIT = settings.judge_output_limit_bytes


def _truncate(text: str) -> str:
    if len(text) > _OUTPUT_LIMIT:
        return text[:_OUTPUT_LIMIT] + "\n...[output truncated]"
    return text


def _build_source_files(data: JudgeInput, workdir: Path) -> list[Path]:
    """按 C/C++ 规范写文件"""
    files: list[Path] = []
    if data.language == "cpp":
        header = workdir / "problem.hpp"
        user = workdir / "user.cpp"
        judge = workdir / "judge.cpp"
        header.write_text(
            data.public_header_code + "\n" + data.internal_header_code,
            encoding="utf-8",
        )
        user_src = '#include "problem.hpp"\n\n#line 1 "user_code.cpp"\n\n' + data.user_code + "\n"
        user.write_text(user_src, encoding="utf-8")
        judge.write_text(data.judge_code, encoding="utf-8")
        files = [header, user, judge]
    else:
        header = workdir / "problem.h"
        user = workdir / "user.c"
        judge = workdir / "judge.c"
        header.write_text(
            data.public_header_code + "\n" + data.internal_header_code,
            encoding="utf-8",
        )
        user_src = '#include "problem.h"\n\n#line 1 "user_code.c"\n\n' + data.user_code + "\n"
        user.write_text(user_src, encoding="utf-8")
        judge.write_text(data.judge_code, encoding="utf-8")
        files = [header, user, judge]
    return files


def _common_docker_args(memory_mb: int, cpus: str) -> list[str]:
    return [
        "--rm",
        "--network",
        "none",
        "--cpus",
        cpus,
        "--memory",
        f"{memory_mb}m",
        "--memory-swap",
        f"{memory_mb}m",
        "--pids-limit",
        "32",
        "--read-only",
        "--security-opt",
        "no-new-privileges",
        "--cap-drop",
        "ALL",
        "--tmpfs",
        "/tmp:rw,noexec,nosuid,size=64m",
    ]


def _work_mount(workdir_path: str, submission_uuid: str) -> list[str]:
    """返回判题容器的共享工作目录参数。

    Compose 部署使用命名卷，避免 Docker 守护进程错误解析后端容器内的
    bind-mount 路径；直接在宿主机运行后端时保留 bind mount 回退。
    """
    if settings.JUDGE_VOLUME:
        return [
            "--mount",
            f"type=volume,source={settings.JUDGE_VOLUME},target=/judge-work",
            "-w",
            f"/judge-work/{submission_uuid}",
        ]
    return ["-v", f"{workdir_path}:/work:rw", "-w", "/work"]


def _compile_command(data: JudgeInput, workdir_path: str) -> list[str]:
    std = data.compiler_standard or ("c11" if data.language == "c" else "cpp17")
    if data.language == "cpp":
        compiler = "g++"
        sources = ["user.cpp", "judge.cpp"]
    else:
        compiler = "gcc"
        sources = ["user.c", "judge.c"]
    return [
        "docker",
        "run",
        *_common_docker_args(settings.JUDGE_COMPILE_MEMORY_MB, "0.75"),
        *_work_mount(workdir_path, data.submission_uuid),
        settings.JUDGE_IMAGE,
        compiler,
        *sources,
        f"-std={std}",
        "-O2",
        "-Wall",
        "-Wextra",
        "-pedantic",
        "-o",
        "submission",
    ]


def _run_command(data: JudgeInput, workdir_path: str, case_id: int) -> list[str]:
    memory_mb = data.memory_limit_mb or settings.JUDGE_RUN_MEMORY_MB
    return [
        "docker",
        "run",
        *_common_docker_args(memory_mb, "0.5"),
        *_work_mount(workdir_path, data.submission_uuid),
        settings.JUDGE_IMAGE,
        "./submission",
        str(case_id),
    ]


def _run_sync(cmd: list[str], timeout: float) -> tuple[bool, str, str, int, int]:
    """同步执行子进程，返回成功标志、输出、退出码和实际耗时。"""
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            cmd,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        elapsed_ms = max(0, round((time.perf_counter() - started) * 1000))
        return True, proc.stdout, proc.stderr, proc.returncode, elapsed_ms
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode("utf-8", errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        err = (e.stderr or b"").decode("utf-8", errors="replace") if isinstance(e.stderr, bytes) else (e.stderr or "")
        elapsed_ms = max(0, round((time.perf_counter() - started) * 1000))
        return False, out, err, -1, elapsed_ms
    except FileNotFoundError as e:
        elapsed_ms = max(0, round((time.perf_counter() - started) * 1000))
        return False, "", str(e), -1, elapsed_ms


class DockerJudgeRunner(JudgeRunner):
    """真实 Docker 判题器"""

    async def available(self) -> bool:
        """检查 docker 命令与判题镜像是否可用"""
        try:
            proc = await asyncio.to_thread(
                subprocess.run,
                ["docker", "images", "-q", settings.JUDGE_IMAGE],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if proc.returncode != 0:
                return False
            return bool(proc.stdout.strip())
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False

    async def run(self, data: JudgeInput) -> JudgeOutput:
        workdir = make_workdir(data.submission_uuid)
        try:
            _build_source_files(data, workdir)
            workdir_path = str(workdir.resolve())

            # 编译
            compile_cmd = _compile_command(data, workdir_path)
            logger.info("judge compile start uuid=%s", data.submission_uuid)
            ok, out, err, code, _compile_ms = await asyncio.to_thread(
                _run_sync, compile_cmd, settings.JUDGE_COMPILE_TIMEOUT_SECONDS
            )

            if not ok:
                # 编译超时视作系统错误
                return JudgeOutput(
                    ok=True,
                    result=JudgeResult(
                        status="SYSTEM_ERROR",
                        compile_output=_truncate(out + err),
                        runtime_output="",
                        execution_time_ms=0,
                        passed_count=0,
                        total_count=0,
                        case_results=[],
                    ),
                )

            if code != 0 or not (workdir / "submission").exists():
                combined = _truncate((out + "\n" + err).strip())
                # 隐藏真实路径
                combined = combined.replace(workdir_path, "/work")
                return JudgeOutput(
                    ok=True,
                    result=JudgeResult(
                        status="COMPILATION_ERROR",
                        compile_output=combined,
                        runtime_output="",
                        execution_time_ms=0,
                        passed_count=0,
                        total_count=0,
                        case_results=[],
                    ),
                )

            # 运行测试点
            cases_to_run = [
                tc for tc in data.test_cases if (tc.is_public if data.run_public_only else True)
            ]
            case_results: list[CaseResult] = []
            total_time_ms = 0
            configured_timeout = (
                math.ceil(max(data.time_limit_ms, 1) / 100) / 10
                if data.time_limit_ms
                else settings.JUDGE_CASE_TIMEOUT_SECONDS
            )
            case_timeout = max(0.1, configured_timeout)

            for tc in cases_to_run:
                run_cmd = _run_command(data, workdir_path, tc.case_id)
                run_ok, r_out, r_err, r_code, exec_ms = await asyncio.to_thread(
                    _run_sync, run_cmd, case_timeout
                )

                if not run_ok:
                    case_status = "TIME_LIMIT_EXCEEDED"
                    exit_code = -1
                    exec_ms = round(case_timeout * 1000)
                elif r_code == 0:
                    case_status = "ACCEPTED"
                    exit_code = r_code
                elif r_code in (1,):
                    case_status = "WRONG_ANSWER"
                    exit_code = r_code
                elif r_code in (137, -9):
                    case_status = "MEMORY_LIMIT_EXCEEDED"
                    exit_code = r_code
                elif r_code == 100:
                    case_status = "SYSTEM_ERROR"
                    exit_code = r_code
                else:
                    case_status = "RUNTIME_ERROR"
                    exit_code = r_code

                total_time_ms += exec_ms
                case_results.append(
                    CaseResult(
                        case_id=tc.case_id,
                        name=tc.name,
                        is_public=tc.is_public,
                        category=tc.category,
                        status=case_status,  # type: ignore[arg-type]
                        execution_time_ms=exec_ms,
                        exit_code=exit_code,
                        output=_truncate(r_out),
                        error_message=_truncate(r_err).replace(workdir_path, "/work"),
                    )
                )

            final_status = aggregate_status(True, case_results)
            passed = sum(1 for c in case_results if c.status == "ACCEPTED")

            return JudgeOutput(
                ok=True,
                result=JudgeResult(
                    status=final_status,
                    compile_output="",
                    runtime_output="",
                    execution_time_ms=total_time_ms,
                    passed_count=passed,
                    total_count=len(case_results),
                    case_results=case_results,
                ),
            )
        except Exception as exc:
            logger.exception("judge failed uuid=%s", data.submission_uuid)
            return JudgeOutput(
                ok=False,
                result=JudgeResult(
                    status="SYSTEM_ERROR",
                    compile_output="",
                    runtime_output="",
                    execution_time_ms=0,
                    passed_count=0,
                    total_count=0,
                    case_results=[],
                ),
                error=str(exc),
            )
        finally:
            cleanup_workdir(workdir)
