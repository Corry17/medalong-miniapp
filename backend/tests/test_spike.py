"""尖刺 echo 接口的测试。随 app/api/v1/spike.py 一起删除。"""

from __future__ import annotations

import json

from fastapi.testclient import TestClient


def test_echo_roundtrip_and_heartbeat(client: TestClient) -> None:
    with client.websocket_connect("/api/v1/spike/ws/echo") as ws:
        greeting = json.loads(ws.receive_text())
        assert greeting["type"] == "hello"

        # 心跳：网关空闲 60s 会断连，客户端每 10s 发一次
        ws.send_text("ping")
        assert ws.receive_text() == "pong"

        ws.send_text(
            json.dumps({"type": "chunk", "seq": 42, "client_ms": 1000, "filler": "x" * 16})
        )
        echo = json.loads(ws.receive_text())
        assert echo["type"] == "echo"
        assert echo["seq"] == 42
        assert echo["client_ms"] == 1000
        assert echo["bytes"] > 16

        ws.send_bytes(b"\x00" * 3200)
        assert json.loads(ws.receive_text())["bytes"] == 3200


def test_stats_records_connection(client: TestClient) -> None:
    with client.websocket_connect("/api/v1/spike/ws/echo") as ws:
        ws.receive_text()

    data = client.get("/api/v1/spike/stats").json()["data"]
    assert data["total"] >= 1
    assert data["records"][-1]["closed_at"] is not None
