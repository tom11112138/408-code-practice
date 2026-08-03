"""图片上传与裁剪测试"""
from __future__ import annotations

import io

from PIL import Image


def test_upload_valid_png(client, admin_headers, sample_png_bytes, tmp_path, monkeypatch):
    # 设置上传目录到临时路径
    from app.core import config
    source_dir = tmp_path / "uploads" / "source"
    cropped_dir = tmp_path / "uploads" / "cropped"
    source_dir.mkdir(parents=True)
    cropped_dir.mkdir(parents=True)
    monkeypatch.setattr(config.settings, "UPLOAD_SOURCE_DIR", source_dir)
    monkeypatch.setattr(config.settings, "UPLOAD_CROPPED_DIR", cropped_dir)
    monkeypatch.setattr(config.settings, "DATA_DIR", tmp_path)

    resp = client.post(
        "/api/admin/images/upload",
        files={"file": ("test.png", sample_png_bytes, "image/png")},
        headers=admin_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["width"] == 200
    assert data["height"] == 150
    assert data["path"].startswith("uploads/source/")


def test_upload_non_image_rejected(client, admin_headers, tmp_path, monkeypatch):
    from app.core import config
    source_dir = tmp_path / "uploads" / "source"
    source_dir.mkdir(parents=True)
    monkeypatch.setattr(config.settings, "UPLOAD_SOURCE_DIR", source_dir)
    monkeypatch.setattr(config.settings, "DATA_DIR", tmp_path)

    resp = client.post(
        "/api/admin/images/upload",
        files={"file": ("fake.txt", b"this is not an image", "text/plain")},
        headers=admin_headers,
    )
    assert resp.status_code == 400


def test_upload_oversized_rejected(client, admin_headers, tmp_path, monkeypatch):
    from app.core import config
    monkeypatch.setattr(config.settings, "MAX_UPLOAD_SIZE_MB", 1)
    source_dir = tmp_path / "uploads" / "source"
    source_dir.mkdir(parents=True)
    monkeypatch.setattr(config.settings, "UPLOAD_SOURCE_DIR", source_dir)
    monkeypatch.setattr(config.settings, "DATA_DIR", tmp_path)

    # 生成 2MB 的假数据
    big_bytes = b"\x89PNG\r\n\x1a\n" + b"x" * (2 * 1024 * 1024)
    resp = client.post(
        "/api/admin/images/upload",
        files={"file": ("big.png", big_bytes, "image/png")},
        headers=admin_headers,
    )
    assert resp.status_code == 400


def test_crop_success(client, admin_headers, sample_png_bytes, tmp_path, monkeypatch):
    from app.core import config
    source_dir = tmp_path / "uploads" / "source"
    cropped_dir = tmp_path / "uploads" / "cropped"
    source_dir.mkdir(parents=True)
    cropped_dir.mkdir(parents=True)
    monkeypatch.setattr(config.settings, "UPLOAD_SOURCE_DIR", source_dir)
    monkeypatch.setattr(config.settings, "UPLOAD_CROPPED_DIR", cropped_dir)
    monkeypatch.setattr(config.settings, "DATA_DIR", tmp_path)

    # 先上传
    resp = client.post(
        "/api/admin/images/upload",
        files={"file": ("test.png", sample_png_bytes, "image/png")},
        headers=admin_headers,
    )
    path = resp.json()["path"]

    # 裁剪
    resp2 = client.post(
        "/api/admin/problem-slices",
        json={
            "source_image_path": path,
            "original_width": 200,
            "original_height": 150,
            "x": 10,
            "y": 10,
            "width": 100,
            "height": 80,
        },
        headers=admin_headers,
    )
    assert resp2.status_code == 201
    data = resp2.json()
    assert data["cropped_image_path"].startswith("uploads/cropped/")
    assert data["width"] == 100
    assert data["height"] == 80


def test_crop_out_of_bounds_rejected(client, admin_headers, sample_png_bytes, tmp_path, monkeypatch):
    from app.core import config
    source_dir = tmp_path / "uploads" / "source"
    cropped_dir = tmp_path / "uploads" / "cropped"
    source_dir.mkdir(parents=True)
    cropped_dir.mkdir(parents=True)
    monkeypatch.setattr(config.settings, "UPLOAD_SOURCE_DIR", source_dir)
    monkeypatch.setattr(config.settings, "UPLOAD_CROPPED_DIR", cropped_dir)
    monkeypatch.setattr(config.settings, "DATA_DIR", tmp_path)

    resp = client.post(
        "/api/admin/images/upload",
        files={"file": ("test.png", sample_png_bytes, "image/png")},
        headers=admin_headers,
    )
    path = resp.json()["path"]

    # 越界裁剪
    resp2 = client.post(
        "/api/admin/problem-slices",
        json={
            "source_image_path": path,
            "original_width": 200,
            "original_height": 150,
            "x": 150,
            "y": 100,
            "width": 100,
            "height": 100,
        },
        headers=admin_headers,
    )
    # 坐标边界由 Pydantic 请求模型校验，因此返回 422。
    assert resp2.status_code == 422


def test_crop_invalid_coords_rejected(client, admin_headers, sample_png_bytes, tmp_path, monkeypatch):
    from app.core import config
    source_dir = tmp_path / "uploads" / "source"
    source_dir.mkdir(parents=True)
    monkeypatch.setattr(config.settings, "UPLOAD_SOURCE_DIR", source_dir)
    monkeypatch.setattr(config.settings, "DATA_DIR", tmp_path)

    resp = client.post(
        "/api/admin/images/upload",
        files={"file": ("test.png", sample_png_bytes, "image/png")},
        headers=admin_headers,
    )
    path = resp.json()["path"]

    # 宽高为 0
    resp2 = client.post(
        "/api/admin/problem-slices",
        json={
            "source_image_path": path,
            "original_width": 200,
            "original_height": 150,
            "x": 0,
            "y": 0,
            "width": 0,
            "height": 0,
        },
        headers=admin_headers,
    )
    assert resp2.status_code == 422  # Pydantic 校验失败
