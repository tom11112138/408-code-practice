"""判题测试（使用 FakeJudgeRunner，不依赖 Docker）"""
from __future__ import annotations

from tests.test_problems import _create_problem, _create_template


def _setup_problem_with_template(client, headers, language="cpp"):
    p = _create_problem(client, headers).json()
    tpl = _create_template(client, headers, p["id"], language=language).json()
    # 添加测试点
    for case_id in range(1, 4):
        client.post(
            f"/api/admin/templates/{tpl['id']}/test-cases",
            json={
                "name": f"测试点{case_id}",
                "case_id": case_id,
                "is_public": case_id == 1,
                "category": "normal",
                "score": 10,
                "sort_order": case_id,
                "enabled": True,
            },
            headers=headers,
        )
    return p, tpl


def test_run_only_executes_public_cases(client, admin_headers, user_headers):
    """运行（run）只执行公开测试点"""
    p, tpl = _setup_problem_with_template(client, admin_headers)
    resp = client.post(
        f"/api/problems/{p['id']}/run",
        json={"language": "cpp", "source_code": "void f() {}"},
        headers=user_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    # 只执行 1 个公开测试点
    assert data["total_count"] == 1
    assert data["is_run_only"] is True


def test_submit_executes_all_cases(client, admin_headers, user_headers):
    """提交（submit）执行全部测试点"""
    p, tpl = _setup_problem_with_template(client, admin_headers)
    resp = client.post(
        f"/api/problems/{p['id']}/submit",
        json={"language": "cpp", "source_code": "void f() {}"},
        headers=user_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_count"] == 3
    assert data["is_run_only"] is False


def test_hidden_test_info_not_exposed(client, admin_headers, user_headers):
    """隐藏测试点信息不暴露 judge_code"""
    p, tpl = _setup_problem_with_template(client, admin_headers)
    resp = client.post(
        f"/api/problems/{p['id']}/submit",
        json={"language": "cpp", "source_code": "void f() {}"},
        headers=user_headers,
    )
    data = resp.json()
    # 普通用户提交结果不应包含 judge_code
    assert "judge_code" not in str(data)


def test_oversized_code_rejected(client, admin_headers, user_headers):
    """超长代码被拒绝"""
    p, tpl = _setup_problem_with_template(client, admin_headers)
    big_code = "x" * (65 * 1024)  # 65KB
    resp = client.post(
        f"/api/problems/{p['id']}/submit",
        json={"language": "cpp", "source_code": big_code},
        headers=user_headers,
    )
    assert resp.status_code == 400


def test_empty_code_rejected(client, admin_headers, user_headers):
    p, tpl = _setup_problem_with_template(client, admin_headers)
    resp = client.post(
        f"/api/problems/{p['id']}/submit",
        json={"language": "cpp", "source_code": ""},
        headers=user_headers,
    )
    # Pydantic min_length=1 校验
    assert resp.status_code == 422


def test_code_with_main_rejected(client, admin_headers, user_headers):
    """包含 main 的代码被拒绝"""
    p, tpl = _setup_problem_with_template(client, admin_headers)
    resp = client.post(
        f"/api/problems/{p['id']}/submit",
        json={"language": "cpp", "source_code": "int main() { return 0; }"},
        headers=user_headers,
    )
    assert resp.status_code == 400


def test_submission_history(client, admin_headers, user_headers):
    p, tpl = _setup_problem_with_template(client, admin_headers)
    for _ in range(3):
        client.post(
            f"/api/problems/{p['id']}/submit",
            json={"language": "cpp", "source_code": "void f() {}"},
            headers=user_headers,
        )
    resp = client.get(f"/api/problems/{p['id']}/submissions", headers=user_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 3


def test_submission_detail(client, admin_headers, user_headers):
    p, tpl = _setup_problem_with_template(client, admin_headers)
    sub = client.post(
        f"/api/problems/{p['id']}/submit",
        json={"language": "cpp", "source_code": "void f() {}"},
        headers=user_headers,
    ).json()
    resp = client.get(f"/api/submissions/{sub['id']}", headers=user_headers)
    assert resp.status_code == 200
    assert resp.json()["source_code"] == "void f() {}"


def test_wrong_problems_tracking(client, admin_headers, user_headers):
    """错题状态跟踪"""
    from app.judge.runner import CaseResult, JudgeOutput, JudgeResult
    from app.judge.fake_runner import FakeJudgeRunner

    # 构造一个返回 WA 的 runner
    class WARunner(FakeJudgeRunner):
        async def run(self, data):
            from app.judge.runner import aggregate_status
            cases = [
                CaseResult(
                    case_id=tc.case_id, name=tc.name, is_public=tc.is_public,
                    category=tc.category, status="WRONG_ANSWER",
                    execution_time_ms=1, exit_code=1, output="", error_message="",
                )
                for tc in data.test_cases
            ]
            return JudgeOutput(
                ok=True,
                result=JudgeResult(
                    status="WRONG_ANSWER",
                    compile_output="", runtime_output="",
                    execution_time_ms=0, passed_count=0,
                    total_count=len(cases), case_results=cases,
                ),
            )

    from app.judge.manager import judge_manager
    judge_manager.set_runner(WARunner())

    p, tpl = _setup_problem_with_template(client, admin_headers)
    client.post(
        f"/api/problems/{p['id']}/submit",
        json={"language": "cpp", "source_code": "void f() {}"},
        headers=user_headers,
    )

    resp = client.get("/api/wrong-problems", headers=user_headers)
    assert resp.status_code == 200
    items = resp.json()
    assert any(item["problem_id"] == p["id"] for item in items)
