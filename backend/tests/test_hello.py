"""连通性接口的契约测试：响应体信封结构一旦改动，前端解包就会全线崩，所以钉住它。"""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_hello_returns_fixed_text(client: TestClient) -> None:
    body = client.get("/api/v1/hello").json()
    assert body == {"code": 0, "message": "ok", "data": {"text": "welcome to MedAlong"}}


def test_whoami_without_wx_headers(client: TestClient) -> None:
    """直连模式没有云托管注入的身份头，应正常返回而不是报错。"""
    data = client.get("/api/v1/hello/whoami").json()["data"]
    assert data == {"from_wx_cloud": False, "openid": None, "source": None}


def test_whoami_masks_openid(client: TestClient) -> None:
    """openid 属敏感标识，接口只回前 6 位。"""
    response = client.get(
        "/api/v1/hello/whoami",
        headers={"X-WX-OPENID": "oABC123456789", "X-WX-SOURCE": "wxcloud"},
    )
    data = response.json()["data"]
    assert data["from_wx_cloud"] is True
    assert data["openid"] == "oABC12***"
    assert "123456789" not in response.text
