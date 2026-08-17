"""DeepSeek 静态评审流程测试（不访问外部 API）。"""
from __future__ import annotations

import json

import pytest

from app.core.config import settings
from app.services import ai_reviewer as reviewer_module
from app.services.ai_reviewer import (
    AIReviewError,
    AIReviewResult,
    DeepSeekReviewer,
    ai_reviewer,
)
from tests.test_problems import _create_problem, _create_template


def _setup_problem(client, headers):
    problem = _create_problem(client, headers).json()
    template = _create_template(client, headers, problem["id"]).json()
    return problem, template


def _review(verdict="PASS", score=95):
    return AIReviewResult(
        verdict=verdict,
        score=score,
        syntax_valid=verdict != "FAIL",
        requirements_met=verdict != "FAIL",
        logic_correct=verdict != "FAIL",
        time_complexity="O(n)",
        time_optimal=verdict == "PASS",
        space_complexity="O(1)",
        space_optimal=True,
        summary="静态评审完成",
        issues=[] if verdict == "PASS" else ["复杂度或逻辑需要改进"],
        suggestions=[] if verdict == "PASS" else ["参考最优思路调整"],
        edge_cases=[],
        confidence=0.9,
    )


@pytest.mark.asyncio
async def test_deepseek_client_uses_json_output(monkeypatch):
    captured = {}

    class FakeResponse:
        def raise_for_status(self):
            return None

        def json(self):
            return {
                "choices": [{"message": {"content": json.dumps(_review().model_dump())}}]
            }

    class FakeClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_args):
            return None

        async def post(self, url, headers, json):
            captured.update({"url": url, "headers": headers, "payload": json})
            return FakeResponse()

    monkeypatch.setattr(settings, "DEEPSEEK_API_KEY", "test-key")
    monkeypatch.setattr(reviewer_module.httpx, "AsyncClient", lambda **_kwargs: FakeClient())
    result = await DeepSeekReviewer().review(
        title="题目",
        description="描述",
        language="cpp",
        public_header_code="",
        function_declaration="void f();",
        reference_solution="void f() {}",
        optimal_time_complexity="O(1)",
        optimal_space_complexity="O(1)",
        evaluation_criteria="",
        source_code="void f() {}",
    )
    assert result.verdict == "PASS"
    assert captured["url"].endswith("/chat/completions")
    assert captured["payload"]["response_format"] == {"type": "json_object"}
    assert captured["payload"]["model"] == settings.DEEPSEEK_MODEL


def test_submit_returns_structured_ai_review(client, admin_headers, user_headers, monkeypatch):
    problem, _ = _setup_problem(client, admin_headers)

    async def fake_review(**_kwargs):
        return _review()

    monkeypatch.setattr(ai_reviewer, "review", fake_review)
    response = client.post(
        f"/api/problems/{problem['id']}/submit",
        json={"language": "cpp", "source_code": "void f() {}"},
        headers=user_headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "AI_ACCEPTED"
    assert body["review_score"] == 95
    assert body["review"]["time_complexity"] == "O(n)"
    assert "case_results" not in body


def test_non_optimal_answer_needs_improvement(client, admin_headers, user_headers, monkeypatch):
    problem, _ = _setup_problem(client, admin_headers)

    async def fake_review(**_kwargs):
        return _review("NEEDS_IMPROVEMENT", 70)

    monkeypatch.setattr(ai_reviewer, "review", fake_review)
    response = client.post(
        f"/api/problems/{problem['id']}/submit",
        json={"language": "cpp", "source_code": "void f() {}"},
        headers=user_headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == "AI_NEEDS_IMPROVEMENT"


def test_ai_failure_is_recorded(client, admin_headers, user_headers, monkeypatch):
    problem, _ = _setup_problem(client, admin_headers)

    async def fake_review(**_kwargs):
        raise AIReviewError("测试服务不可用")

    monkeypatch.setattr(ai_reviewer, "review", fake_review)
    response = client.post(
        f"/api/problems/{problem['id']}/submit",
        json={"language": "cpp", "source_code": "void f() {}"},
        headers=user_headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == "AI_ERROR"
    assert "测试服务不可用" in response.json()["ai_error"]


def test_missing_reference_solution_rejected(client, admin_headers, user_headers):
    problem = _create_problem(client, admin_headers).json()
    _create_template(client, admin_headers, problem["id"], reference_solution="")
    response = client.post(
        f"/api/problems/{problem['id']}/submit",
        json={"language": "cpp", "source_code": "void f() {}"},
        headers=user_headers,
    )
    assert response.status_code == 400
    assert "标准答案" in response.json()["detail"]


def test_oversized_code_rejected(client, admin_headers, user_headers):
    problem, _ = _setup_problem(client, admin_headers)
    response = client.post(
        f"/api/problems/{problem['id']}/submit",
        json={"language": "cpp", "source_code": "x" * (65 * 1024)},
        headers=user_headers,
    )
    assert response.status_code == 400


def test_submission_history_and_detail(client, admin_headers, user_headers, monkeypatch):
    problem, _ = _setup_problem(client, admin_headers)

    async def fake_review(**_kwargs):
        return _review()

    monkeypatch.setattr(ai_reviewer, "review", fake_review)
    submission = client.post(
        f"/api/problems/{problem['id']}/submit",
        json={"language": "cpp", "source_code": "void f() {}"},
        headers=user_headers,
    ).json()
    history = client.get(f"/api/problems/{problem['id']}/submissions", headers=user_headers)
    detail = client.get(f"/api/submissions/{submission['id']}", headers=user_headers)
    assert history.status_code == 200
    assert history.json()[0]["review_score"] == 95
    assert detail.status_code == 200
    assert detail.json()["review"]["verdict"] == "PASS"
