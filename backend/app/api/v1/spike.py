"""长连接尖刺验证接口 —— 一次性代码，验证结论落到 docs/spike-websocket.md 后请整个删掉。

要回答的问题：部署平台（微信云托管）的 WebSocket 网关，能不能扛住一次 90 分钟、
带真实音频码率的诊中会话。这里只做 echo 与计数，不涉及任何业务逻辑。

- WS  /api/v1/spike/ws/echo   收到什么回什么，附服务端时间戳，便于客户端算往返延迟
- GET /api/v1/spike/stats     服务端视角的连接记录，用来判断是网关断的还是客户端断的
"""

from __future__ import annotations

import json
import time
from collections import deque
from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, WebSocket
from pydantic import BaseModel
from starlette.websockets import WebSocketDisconnect, WebSocketState

from app.schemas.common import ApiResponse

router = APIRouter(prefix="/spike", tags=["spike"])

MAX_RECORDS = 50
_records: deque[dict[str, Any]] = deque(maxlen=MAX_RECORDS)
_conn_seq = 0


class ConnectionRecord(BaseModel):
    conn_id: int
    opened_at: str
    closed_at: str | None = None
    duration_s: float | None = None
    messages: int = 0
    bytes_in: int = 0
    close_reason: str | None = None


class SpikeStats(BaseModel):
    active: int
    total: int
    records: list[ConnectionRecord]


def _now_ms() -> int:
    return int(time.time() * 1000)


@router.websocket("/ws/echo")
async def ws_echo(websocket: WebSocket) -> None:
    global _conn_seq

    # 云托管的健康检查会尝试建连，属正常现象；正常的 WS 请求带 Upgrade 头。
    await websocket.accept()

    _conn_seq += 1
    record: dict[str, Any] = {
        "conn_id": _conn_seq,
        "opened_at": datetime.now(UTC).astimezone().isoformat(timespec="seconds"),
        "closed_at": None,
        "duration_s": None,
        "messages": 0,
        "bytes_in": 0,
        "close_reason": None,
    }
    _records.append(record)
    started = time.monotonic()

    await websocket.send_text(
        json.dumps({"type": "hello", "conn_id": record["conn_id"], "server_ms": _now_ms()})
    )

    try:
        while True:
            message = await websocket.receive()
            if message["type"] == "websocket.disconnect":
                record["close_reason"] = f"client_disconnect:{message.get('code')}"
                break

            text: str | None = message.get("text")
            payload: bytes | None = message.get("bytes")

            # 心跳：云托管网关空闲 60s 就会断开，客户端每 10s 发一次
            if text == "ping":
                await websocket.send_text("pong")
                continue

            record["messages"] += 1
            if text is not None:
                record["bytes_in"] += len(text.encode())
                try:
                    body = json.loads(text)
                except json.JSONDecodeError:
                    body = {}
                await websocket.send_text(
                    json.dumps(
                        {
                            "type": "echo",
                            "seq": body.get("seq"),
                            "client_ms": body.get("client_ms"),
                            "server_ms": _now_ms(),
                            "bytes": len(text.encode()),
                        }
                    )
                )
            elif payload is not None:
                record["bytes_in"] += len(payload)
                await websocket.send_text(
                    json.dumps({"type": "echo", "server_ms": _now_ms(), "bytes": len(payload)})
                )
    except WebSocketDisconnect as exc:
        record["close_reason"] = f"disconnect:{exc.code}"
    except Exception as exc:  # 尖刺代码，任何异常都要看得见
        record["close_reason"] = f"error:{type(exc).__name__}:{exc}"
    finally:
        record["closed_at"] = datetime.now(UTC).astimezone().isoformat(timespec="seconds")
        record["duration_s"] = round(time.monotonic() - started, 1)
        if websocket.client_state is WebSocketState.CONNECTED:
            await websocket.close()


@router.get("/stats", response_model=ApiResponse[SpikeStats], summary="尖刺连接记录")
async def get_stats() -> ApiResponse[SpikeStats]:
    """按 duration_s 看连接活了多久：客户端说断了但这里 duration 很短，就是网关或平台断的。

    注意多实例/多 worker 部署时这份统计只反映当前进程，尖刺期间把实例数与 WEB_CONCURRENCY
    都设为 1。
    """
    records = [ConnectionRecord(**item) for item in _records]
    active = sum(1 for item in _records if item["closed_at"] is None)
    return ApiResponse.ok(SpikeStats(active=active, total=_conn_seq, records=records))
