"""判题管理器：并发控制与 runner 选择"""
from __future__ import annotations

import asyncio
import os

from app.core.config import settings
from app.core.logging import logger
from app.judge.docker_runner import DockerJudgeRunner
from app.judge.fake_runner import FakeJudgeRunner
from app.judge.runner import JudgeInput, JudgeOutput, JudgeRunner


class JudgeManager:
    """全局判题管理，单例"""

    def __init__(self) -> None:
        # 通过环境变量选择 runner：JUDGE_RUNNER=fake|docker
        runner_kind = os.getenv("JUDGE_RUNNER", "docker").lower()
        if runner_kind == "fake":
            self._runner: JudgeRunner = FakeJudgeRunner()
        else:
            self._runner = DockerJudgeRunner()
        self._semaphore = asyncio.Semaphore(settings.JUDGE_MAX_CONCURRENCY)
        logger.info("JudgeManager initialized runner=%s", runner_kind)

    def set_runner(self, runner: JudgeRunner) -> None:
        """替换 runner（用于测试）"""
        self._runner = runner
        logger.info("JudgeManager runner replaced to %s", runner.__class__.__name__)

    async def available(self) -> bool:
        try:
            return await asyncio.wait_for(self._runner.available(), timeout=10)
        except Exception:
            return False

    async def run(self, data: JudgeInput) -> JudgeOutput:
        """以全局信号量控制并发，最多同时执行 JUDGE_MAX_CONCURRENCY 个"""
        async with self._semaphore:
            logger.info(
                "judge start uuid=%s lang=%s cases=%d public_only=%s",
                data.submission_uuid,
                data.language,
                len(data.test_cases),
                data.run_public_only,
            )
            output = await asyncio.wait_for(
                self._runner.run(data),
                timeout=settings.JUDGE_TOTAL_TIMEOUT_SECONDS,
            )
            logger.info(
                "judge done uuid=%s status=%s passed=%d/%d",
                data.submission_uuid,
                output.result.status,
                output.result.passed_count,
                output.result.total_count,
            )
            return output


# 全局单例
judge_manager = JudgeManager()
