"""日志机制。

钉住三件事，否则日志要么查不到人，要么变成合规事故：
- 每次接口调用都有一条落盘记录，带调用者与关键参数；
- openid、token、手机号这类字段只能以脱敏形式出现（docs/deployment.md 上线检查项）；
- 探针请求不入日志，否则 15 秒一次的 /health 会把真实调用冲掉。
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from structlog.contextvars import get_contextvars

from app.api.deps import WxCloudIdentity, get_current_user_id
from app.core.logging import bind_log_context, clear_log_context, mask, redact
from app.core.middleware import RequestLogMiddleware
from app.db.base import Base
from app.models.user import User, UserIdentity

NOW = datetime.now(UTC).replace(tzinfo=None)
OPENID = "oLOGGING000000000001"


def _records(log_dir: Path, event: str = "api_request") -> list[dict]:
    lines = (log_dir / "app.log").read_text(encoding="utf-8").splitlines()
    parsed = [json.loads(line) for line in lines if line.strip()]
    return [record for record in parsed if record.get("event") == event]


# ---------- 脱敏 ----------


def test_mask_keeps_both_ends_but_not_the_value() -> None:
    """留首尾是为了人工核对两条日志是不是同一个人，不是为了还原原值。"""
    masked = mask("oABCDEFGHIJKLMN")
    assert masked == "oA***MN"
    assert "CDEFGHIJKL" not in masked
    # 短值整个藏掉：留首尾等于泄露大半
    assert mask("13900") == "***"


def test_redact_masks_by_key_name_at_any_depth() -> None:
    cleaned = redact(
        {
            "token": "t_invitation_0123456789",
            "user_phone": "13900001111",
            "nested": {"session_key": "abcdefghijk", "role": "patient"},
        }
    )
    assert cleaned["token"] == "t_***89"
    assert cleaned["user_phone"] == "13***11"
    assert cleaned["nested"]["session_key"] == "ab***jk"
    # 非敏感字段必须原样保留，否则日志没有排查价值
    assert cleaned["nested"]["role"] == "patient"


def test_redact_keeps_business_codes_readable() -> None:
    """协议 code 与信封 code 不能被当成凭证脱掉，它们是排查的主键。"""
    cleaned = redact({"items": [{"code": "asr_sensitive", "action": "reject"}]})
    assert cleaned["items"][0] == {"code": "asr_sensitive", "action": "reject"}


def test_redact_trims_long_text_and_big_containers() -> None:
    cleaned = redact({"content": "病" * 500, "items": list(range(40))})
    assert cleaned["content"].endswith("（共 500 字）")
    assert len(cleaned["content"]) < 200
    assert cleaned["items"][-1] == "还有 20 项"


# ---------- 落盘的 access 记录 ----------


def test_api_call_is_recorded_on_disk_with_masked_params(client: TestClient, log_dir: Path) -> None:
    response = client.get(
        "/api/v1/hello",
        params={"scene": "1007", "openid": OPENID},
        headers={"X-WX-OPENID": OPENID},
    )
    assert response.status_code == 200

    record = _records(log_dir)[-1]
    assert record["method"] == "GET"
    assert record["path"] == "/api/v1/hello"
    assert record["status"] == 200
    assert record["code"] == 0
    assert record["duration_ms"] >= 0
    # 关键参数进日志，但敏感值只留痕迹
    assert record["query"]["scene"] == "1007"
    assert record["query"]["openid"] == mask(OPENID)
    assert record["openid"] == mask(OPENID)
    assert OPENID not in (log_dir / "app.log").read_text(encoding="utf-8")


def test_request_id_is_echoed_so_a_complaint_maps_to_one_record(
    client: TestClient, log_dir: Path
) -> None:
    response = client.get("/api/v1/hello", headers={"X-Request-Id": "rid-from-gateway"})
    assert response.headers["X-Request-Id"] == "rid-from-gateway"
    assert _records(log_dir)[-1]["request_id"] == "rid-from-gateway"


def test_probe_requests_are_not_recorded(client: TestClient, log_dir: Path) -> None:
    client.get("/health")
    assert all(record["path"] != "/health" for record in _records(log_dir))


# ---------- 中间件本身 ----------


@pytest.fixture
def probe_client() -> Iterator[TestClient]:
    """一个只挂日志中间件的小应用，用来验证请求体与用户上下文，不牵连数据库。"""
    app = FastAPI()
    app.add_middleware(RequestLogMiddleware, max_body_bytes=200)

    async def fake_auth() -> int:
        bind_log_context(user_id=42)
        return 42

    @app.post("/echo")
    async def echo(payload: dict, user_id: int = Depends(fake_auth)) -> dict:
        return {"code": 0, "data": {"user_id": user_id, "size": len(payload)}}

    @app.get("/boom")
    async def boom() -> dict:
        raise RuntimeError("下游炸了")

    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


def test_body_is_recorded_with_the_caller_bound_by_dependencies(
    probe_client: TestClient, log_dir: Path
) -> None:
    probe_client.post("/echo", json={"role": "patient", "token": "t_0123456789abcdef"})
    record = _records(log_dir)[-1]
    # user_id 由路由依赖绑进上下文，中间件在请求结束后仍能读到
    assert record["user_id"] == 42
    assert record["body"]["role"] == "patient"
    assert record["body"]["token"] == "t_***ef"


def test_oversized_body_records_only_its_size(probe_client: TestClient, log_dir: Path) -> None:
    probe_client.post("/echo", json={"note": "长" * 400})
    assert "未记录" in _records(log_dir)[-1]["body"]


def test_unhandled_exception_is_recorded_with_traceback(
    probe_client: TestClient, log_dir: Path
) -> None:
    assert probe_client.get("/boom").status_code == 500
    record = _records(log_dir, event="api_exception")[-1]
    assert record["path"] == "/boom"
    assert record["status"] == 500
    assert "RuntimeError: 下游炸了" in record["exception"]
    # WARNING 以上另写一份，出事时不用在 access 记录里捞
    assert "api_exception" in (log_dir / "error.log").read_text(encoding="utf-8")


def test_log_context_does_not_leak_between_requests(
    probe_client: TestClient, log_dir: Path
) -> None:
    probe_client.post("/echo", json={"role": "patient"})
    probe_client.get("/boom")
    assert "user_id" not in _records(log_dir, event="api_exception")[-1]


# ---------- 与鉴权依赖的契约 ----------


def test_resolving_the_caller_binds_it_into_the_log_context() -> None:
    """deps 负责绑，middleware 负责写。这条断言是两者之间的接口。"""

    async def scenario() -> None:
        engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with factory() as session:
            session.add_all(
                [
                    User(id=7, nickname="小敏", created_at=NOW, updated_at=NOW),
                    UserIdentity(user_id=7, provider="wechat", identifier=OPENID, created_at=NOW),
                ]
            )
            await session.commit()

            clear_log_context()
            identity = WxCloudIdentity(openid=OPENID, unionid=None, appid=None, source=None)
            user_id = await get_current_user_id(identity, None, session)

        await engine.dispose()

        assert user_id == 7
        context = get_contextvars()
        assert context["user_id"] == 7
        assert context["openid"] == mask(OPENID)

    asyncio.run(scenario())
