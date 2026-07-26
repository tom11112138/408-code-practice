"""认证相关测试"""
from __future__ import annotations


def test_admin_login_success(client, admin_user):
    resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["access_token"]
    assert data["role"] == "admin"
    assert data["username"] == "admin"


def test_login_wrong_password(client, admin_user):
    resp = client.post(
        "/api/auth/login", json={"username": "admin", "password": "wrongpassword"}
    )
    assert resp.status_code == 401
    # 登录错误不应泄露账号是否存在
    assert "用户名或密码错误" in resp.json()["detail"]


def test_login_nonexistent_user(client):
    resp = client.post(
        "/api/auth/login", json={"username": "ghost", "password": "whatever"}
    )
    assert resp.status_code == 401


def test_normal_user_cannot_access_admin(client, user_headers):
    resp = client.post(
        "/api/admin/chapters",
        json={"name": "新章节", "sort_order": 0, "enabled": True},
        headers=user_headers,
    )
    assert resp.status_code == 403


def test_unauthenticated_cannot_submit(client, db_session):
    resp = client.post(
        "/api/problems/1/submit",
        json={"language": "cpp", "source_code": "void f(){}"},
    )
    assert resp.status_code == 401


def test_get_me(client, user_headers, normal_user):
    resp = client.get("/api/auth/me", headers=user_headers)
    assert resp.status_code == 200
    assert resp.json()["username"] == "testuser"


def test_register(client, db_session):
    resp = client.post(
        "/api/auth/register",
        json={"username": "newbie", "password": "password123"},
    )
    assert resp.status_code == 201
    assert resp.json()["username"] == "newbie"


def test_change_password(client, user_headers, db_session):
    resp = client.post(
        "/api/auth/change-password",
        json={"old_password": "user123456", "new_password": "newpassword789"},
        headers=user_headers,
    )
    assert resp.status_code == 200
    # 用新密码登录
    resp2 = client.post(
        "/api/auth/login",
        json={"username": "testuser", "password": "newpassword789"},
    )
    assert resp2.status_code == 200
