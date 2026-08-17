"""题库与标准答案配置测试。"""
from __future__ import annotations

from sqlalchemy import select


def _create_problem(client, headers, **overrides):
    payload = {
        "title": "测试题目",
        "description": "测试描述",
        "difficulty": "easy",
        "enabled": True,
    }
    payload.update(overrides)
    return client.post("/api/admin/problems", json=payload, headers=headers)


def _create_template(
    client,
    headers,
    problem_id,
    language="cpp",
    reference_solution="void f() {}",
):
    return client.post(
        f"/api/admin/problems/{problem_id}/templates",
        json={
            "language": language,
            "public_header_code": "void f();",
            "function_declaration": "void f();",
            "starter_code": "void f() {\n    // todo\n}",
            "reference_solution": reference_solution,
            "optimal_time_complexity": "O(1)",
            "optimal_space_complexity": "O(1)",
            "evaluation_criteria": "必须实现 f",
            "enabled": True,
        },
        headers=headers,
    )


def test_create_chapter(client, admin_headers):
    response = client.post(
        "/api/admin/chapters",
        json={"name": "测试章节", "sort_order": 99, "enabled": True},
        headers=admin_headers,
    )
    assert response.status_code == 201


def test_create_problem_and_standard_answer(client, admin_headers):
    problem = _create_problem(client, admin_headers)
    assert problem.status_code == 201
    template = _create_template(client, admin_headers, problem.json()["id"])
    assert template.status_code == 201
    assert template.json()["reference_solution"] == "void f() {}"


def test_duplicate_template_rejected(client, admin_headers):
    problem = _create_problem(client, admin_headers).json()
    assert _create_template(client, admin_headers, problem["id"]).status_code == 201
    assert _create_template(client, admin_headers, problem["id"]).status_code == 409


def test_delete_template(client, admin_headers):
    problem = _create_problem(client, admin_headers).json()
    template = _create_template(client, admin_headers, problem["id"]).json()
    assert client.delete(f"/api/admin/templates/{template['id']}", headers=admin_headers).status_code == 204


def test_public_template_hides_reference_solution(client, admin_headers, user_headers):
    problem = _create_problem(client, admin_headers).json()
    _create_template(client, admin_headers, problem["id"])
    response = client.get(
        f"/api/problems/{problem['id']}/template?language=cpp", headers=user_headers
    )
    assert response.status_code == 200
    assert "reference_solution" not in response.json()
    assert "evaluation_criteria" not in response.json()


def test_list_problems(client, admin_headers, user_headers):
    _create_problem(client, admin_headers, title="题目A")
    _create_problem(client, admin_headers, title="题目B")
    response = client.get("/api/problems", headers=user_headers)
    assert response.status_code == 200
    assert response.json()["total"] >= 2


def test_chapter_with_problem_cannot_be_deleted(client, admin_headers, db_session):
    from app.models.chapter import Chapter

    chapter_id = list(db_session.scalars(select(Chapter)))[0].id
    _create_problem(client, admin_headers, chapter_id=chapter_id)
    response = client.delete(f"/api/admin/chapters/{chapter_id}", headers=admin_headers)
    assert response.status_code == 400
