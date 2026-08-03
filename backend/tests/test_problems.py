"""题库与模板测试"""
from __future__ import annotations

from sqlalchemy import select


def _create_problem(client, headers, **overrides):
    payload = {
        "title": "测试题目",
        "description": "测试描述",
        "difficulty": "easy",
        "time_limit_ms": 1000,
        "memory_limit_mb": 256,
        "enabled": True,
    }
    payload.update(overrides)
    return client.post("/api/admin/problems", json=payload, headers=headers)


def _create_template(client, headers, problem_id, language="cpp", judge_code=""):
    payload = {
        "language": language,
        "public_header_code": "#ifndef P_HPP\n#define P_HPP\nvoid f();\n#endif",
        "internal_header_code": "",
        "function_declaration": "void f();",
        "starter_code": "void f() {\n    // todo\n}",
        "judge_code": judge_code or "int main(){return 0;}",
        "enabled": True,
    }
    return client.post(
        f"/api/admin/problems/{problem_id}/templates", json=payload, headers=headers
    )


def test_create_chapter(client, admin_headers):
    resp = client.post(
        "/api/admin/chapters",
        json={"name": "测试章节", "sort_order": 99, "enabled": True},
        headers=admin_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["name"] == "测试章节"


def test_create_problem(client, admin_headers):
    resp = _create_problem(client, admin_headers)
    assert resp.status_code == 201
    assert resp.json()["title"] == "测试题目"


def test_create_c_template(client, admin_headers):
    p = _create_problem(client, admin_headers).json()
    resp = _create_template(client, admin_headers, p["id"], language="c")
    assert resp.status_code == 201
    assert resp.json()["language"] == "c"


def test_create_cpp_template(client, admin_headers):
    p = _create_problem(client, admin_headers).json()
    resp = _create_template(client, admin_headers, p["id"], language="cpp")
    assert resp.status_code == 201
    assert resp.json()["language"] == "cpp"


def test_duplicate_template_rejected(client, admin_headers):
    p = _create_problem(client, admin_headers).json()
    r1 = _create_template(client, admin_headers, p["id"], language="cpp")
    assert r1.status_code == 201
    r2 = _create_template(client, admin_headers, p["id"], language="cpp")
    assert r2.status_code == 409


def test_delete_template(client, admin_headers):
    p = _create_problem(client, admin_headers).json()
    tpl = _create_template(client, admin_headers, p["id"], language="cpp").json()
    resp = client.delete(f"/api/admin/templates/{tpl['id']}", headers=admin_headers)
    assert resp.status_code == 204


def test_public_template_no_judge_code(client, admin_headers, user_headers):
    """普通用户获取模板不应包含 judge_code / internal_header_code"""
    p = _create_problem(client, admin_headers).json()
    _create_template(
        client, admin_headers, p["id"], language="cpp",
        judge_code="int main(){return 0;}",
    )
    resp = client.get(
        f"/api/problems/{p['id']}/template?language=cpp", headers=user_headers
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "judge_code" not in body
    assert "internal_header_code" not in body
    assert "starter_code" in body


def test_list_problems(client, admin_headers, user_headers):
    _create_problem(client, admin_headers, title="题目A")
    _create_problem(client, admin_headers, title="题目B")
    resp = client.get("/api/problems", headers=user_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 2


def test_chapter_cascade(client, admin_headers, db_session):
    """有题目的章节不能直接删除"""
    from app.models.chapter import Chapter

    chapters = list(db_session.scalars(select(Chapter)))
    assert len(chapters) > 0
    ch_id = chapters[0].id
    _create_problem(client, admin_headers, chapter_id=ch_id)
    resp = client.delete(f"/api/admin/chapters/{ch_id}", headers=admin_headers)
    assert resp.status_code == 400
