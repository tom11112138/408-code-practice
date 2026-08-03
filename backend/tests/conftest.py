"""pytest 配置与 fixtures"""
from __future__ import annotations

import io
import os
import tempfile
from pathlib import Path
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# 在导入 app 之前设置测试环境变量
os.environ.setdefault("JUDGE_RUNNER", "fake")
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-tests-only")
os.environ.setdefault("ALLOW_REGISTRATION", "true")
os.environ.setdefault("APP_ENV", "test")
_TEST_ROOT = Path(tempfile.mkdtemp(prefix="408-code-practice-tests-"))
os.environ.setdefault("DATA_DIR", str(_TEST_ROOT / "data"))
os.environ.setdefault("DATABASE_DIR", str(_TEST_ROOT / "data" / "database"))
os.environ.setdefault("UPLOAD_SOURCE_DIR", str(_TEST_ROOT / "data" / "uploads" / "source"))
os.environ.setdefault("UPLOAD_CROPPED_DIR", str(_TEST_ROOT / "data" / "uploads" / "cropped"))
os.environ.setdefault("JUDGE_WORK_ROOT", str(_TEST_ROOT / "judge"))
os.environ.setdefault("LOG_DIR", str(_TEST_ROOT / "logs"))

from app.core.database import Base, get_db_dependency  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.judge.fake_runner import FakeJudgeRunner  # noqa: E402
from app.judge.manager import judge_manager  # noqa: E402
from app.main import app  # noqa: E402
from app.models.chapter import Chapter  # noqa: E402
from app.models.user import User, UserRole  # noqa: E402


@pytest.fixture(scope="function")
def db_session() -> Generator:
    """每个测试使用独立的内存 SQLite"""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)

    # 替换 app 的数据库依赖
    def _override():
        session = TestSession()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db_dependency] = _override
    # 确保使用 FakeJudgeRunner
    judge_manager.set_runner(FakeJudgeRunner())

    session = TestSession()
    # 初始化默认章节
    for idx, name in enumerate(["线性表", "栈和队列", "串", "树与二叉树", "图", "查找", "排序"]):
        session.add(Chapter(name=name, sort_order=idx, enabled=True))
    session.commit()

    yield session

    session.close()
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session) -> Generator:
    """FastAPI TestClient"""
    with TestClient(app) as c:
        yield c


@pytest.fixture
def admin_user(db_session) -> User:
    user = User(
        username="admin",
        password_hash=hash_password("admin123"),
        role=UserRole.admin,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def normal_user(db_session) -> User:
    user = User(
        username="testuser",
        password_hash=hash_password("user123456"),
        role=UserRole.user,
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def admin_token(client, admin_user) -> str:
    resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert resp.status_code == 200
    return resp.json()["access_token"]


@pytest.fixture
def user_token(client, normal_user) -> str:
    resp = client.post("/api/auth/login", json={"username": "testuser", "password": "user123456"})
    assert resp.status_code == 200
    return resp.json()["access_token"]


@pytest.fixture
def admin_headers(admin_token) -> dict:
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def user_headers(user_token) -> dict:
    return {"Authorization": f"Bearer {user_token}"}


@pytest.fixture
def sample_png_bytes() -> bytes:
    """生成一张测试用 PNG 图片"""
    buf = io.BytesIO()
    img = Image.new("RGB", (200, 150), color=(255, 128, 64))
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def temp_upload_dir(tmp_path, monkeypatch) -> Path:
    """临时上传目录"""
    from app.core import config

    source_dir = tmp_path / "uploads" / "source"
    cropped_dir = tmp_path / "uploads" / "cropped"
    source_dir.mkdir(parents=True)
    cropped_dir.mkdir(parents=True)
    monkeypatch.setattr(config.settings, "UPLOAD_SOURCE_DIR", source_dir)
    monkeypatch.setattr(config.settings, "UPLOAD_CROPPED_DIR", cropped_dir)
    monkeypatch.setattr(config.settings, "DATA_DIR", tmp_path)
    return tmp_path
