"""草稿测试"""
from __future__ import annotations

from tests.test_problems import _create_problem, _create_template


def test_save_and_load_draft(client, admin_headers, user_headers):
    p = _create_problem(client, admin_headers).json()
    _create_template(client, admin_headers, p["id"], language="cpp")

    # 保存草稿
    resp = client.put(
        f"/api/problems/{p['id']}/draft",
        json={"language": "cpp", "source_code": "void f(){ return; }"},
        headers=user_headers,
    )
    assert resp.status_code == 200

    # 读取草稿
    resp2 = client.get(
        f"/api/problems/{p['id']}/draft?language=cpp", headers=user_headers
    )
    assert resp2.status_code == 200
    assert resp2.json()["source_code"] == "void f(){ return; }"
    assert resp2.json()["found"] is True


def test_c_cpp_drafts_independent(client, admin_headers, user_headers):
    """C 和 C++ 草稿互不覆盖"""
    p = _create_problem(client, admin_headers).json()
    _create_template(client, admin_headers, p["id"], language="c")
    _create_template(client, admin_headers, p["id"], language="cpp")

    client.put(
        f"/api/problems/{p['id']}/draft",
        json={"language": "c", "source_code": "// C code"},
        headers=user_headers,
    )
    client.put(
        f"/api/problems/{p['id']}/draft",
        json={"language": "cpp", "source_code": "// C++ code"},
        headers=user_headers,
    )

    c_draft = client.get(
        f"/api/problems/{p['id']}/draft?language=c", headers=user_headers
    ).json()
    cpp_draft = client.get(
        f"/api/problems/{p['id']}/draft?language=cpp", headers=user_headers
    ).json()

    assert c_draft["source_code"] == "// C code"
    assert cpp_draft["source_code"] == "// C++ code"


def test_draft_update(client, admin_headers, user_headers):
    p = _create_problem(client, admin_headers).json()
    _create_template(client, admin_headers, p["id"], language="cpp")

    client.put(
        f"/api/problems/{p['id']}/draft",
        json={"language": "cpp", "source_code": "v1"},
        headers=user_headers,
    )
    client.put(
        f"/api/problems/{p['id']}/draft",
        json={"language": "cpp", "source_code": "v2-updated"},
        headers=user_headers,
    )
    draft = client.get(
        f"/api/problems/{p['id']}/draft?language=cpp", headers=user_headers
    ).json()
    assert draft["source_code"] == "v2-updated"
