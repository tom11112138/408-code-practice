"""应用配置"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    APP_ENV: str = "production"
    APP_NAME: str = "408 Code Practice"

    SECRET_KEY: str = "change-me-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    ALGORITHM: str = "HS256"

    DATABASE_URL: str = "sqlite:////app/data/database/408.db"

    ALLOW_REGISTRATION: bool = False

    MAX_UPLOAD_SIZE_MB: int = 10
    MAX_SOURCE_CODE_SIZE_KB: int = 64

    JUDGE_IMAGE: str = "408-judge:latest"
    JUDGE_VOLUME: str = "408-judge-work"
    JUDGE_WORK_ROOT: str = "/tmp/408-judge"
    JUDGE_MAX_CONCURRENCY: int = 1
    JUDGE_COMPILE_TIMEOUT_SECONDS: int = 10
    JUDGE_CASE_TIMEOUT_SECONDS: int = 2
    JUDGE_TOTAL_TIMEOUT_SECONDS: int = 20
    JUDGE_COMPILE_MEMORY_MB: int = 384
    JUDGE_RUN_MEMORY_MB: int = 256
    JUDGE_OUTPUT_LIMIT_KB: int = 256

    LOG_LEVEL: str = "INFO"
    LOG_DIR: Path = Path("/app/logs")

    # 数据目录（容器内）
    DATA_DIR: Path = Path("/app/data")
    DATABASE_DIR: Path = Path("/app/data/database")
    UPLOAD_SOURCE_DIR: Path = Path("/app/data/uploads/source")
    UPLOAD_CROPPED_DIR: Path = Path("/app/data/uploads/cropped")

    @property
    def max_upload_size_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    @property
    def max_source_code_size_bytes(self) -> int:
        return self.MAX_SOURCE_CODE_SIZE_KB * 1024

    @property
    def judge_output_limit_bytes(self) -> int:
        return self.JUDGE_OUTPUT_LIMIT_KB * 1024

    def ensure_directories(self) -> None:
        """确保运行时目录存在"""
        for d in (
            self.DATA_DIR,
            self.DATABASE_DIR,
            self.UPLOAD_SOURCE_DIR,
            self.UPLOAD_CROPPED_DIR,
            Path(self.JUDGE_WORK_ROOT),
        ):
            d.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
