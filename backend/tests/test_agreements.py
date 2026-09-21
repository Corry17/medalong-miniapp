"""协议与授权接口。跑在 SQLite 内存库上，不需要起 MySQL。

重点钉住三条容易被改坏的规则：列表接口不能漏出正文、提交旧版本必须被拒、
当前状态取「最后一条记录」而不是「有没有同意过」。
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Iterator
from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db.base import Base
from app.db.session import get_session
from app.main import app
from app.models.agreement import Agreement
from app.models.user import User, UserIdentity
from app.services.agreement_service import content_hash

OPENID = "oTESTopenid001"
USER_ID = 1


def _agreement(
    code: str, version: str, consent_type: str, content: str, **kwargs: object
) -> Agreement:
    now = datetime(2026, 9, 11)
    return Agreement(
        code=code,
        version=version,
        title=code,
        consent_type=consent_type,
        content=content,
        content_hash=content_hash(content),
        is_current=1,
        require_reconsent=0,
        published_at=now,
        created_at=now,
        updated_at=now,
        **kwargs,
    )


@pytest.fixture
def agreement_client() -> Iterator[TestClient]:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_session() -> AsyncIterator[AsyncSession]:
        async with session_factory() as session:
            yield session

    async def prepare() -> None:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with session_factory() as session:
            now = datetime(2026, 9, 11)
            session.add(User(id=USER_ID, created_at=now, updated_at=now))
            session.add(
                UserIdentity(
                    user_id=USER_ID,
                    provider="wechat",
                    identifier=OPENID,
                    created_at=now,
                )
            )
            session.add(_agreement("user_agreement", "v1.0.0", "required", "# 用户协议\n正文"))
            session.add(_agreement("asr_sensitive", "v1.0.0", "optional", "# 语音转写\n正文"))
            await session.commit()

    import asyncio

    asyncio.run(prepare())
    app.dependency_overrides[get_session] = override_get_session
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    asyncio.run(engine.dispose())


def _auth() -> dict[str, str]:
    return {"X-WX-OPENID": OPENID}


def test_list_agreements_excludes_content(agreement_client: TestClient) -> None:
    """列表接口是每次启动都调的，必须只回元数据，否则首屏要多传几十 KB。"""
    body = agreement_client.get("/api/v1/agreements").json()
    assert body["code"] == 0
    codes = {item["code"] for item in body["data"]}
    assert codes == {"user_agreement", "asr_sensitive"}
    assert all("content" not in item for item in body["data"])


def test_get_agreement_returns_full_text(agreement_client: TestClient) -> None:
    data = agreement_client.get("/api/v1/agreements/user_agreement").json()["data"]
    assert data["content"].startswith("# 用户协议")
    assert data["content_hash"] == content_hash("# 用户协议\n正文")


def test_get_agreement_not_found(agreement_client: TestClient) -> None:
    body = agreement_client.get("/api/v1/agreements/not_exist").json()
    assert body["code"] == 40400


def test_agreement_detail_is_public(agreement_client: TestClient) -> None:
    """登录页底部的《用户协议》链接在登录前就要能点开，所以这个接口不能要鉴权。"""
    assert agreement_client.get("/api/v1/agreements/user_agreement").json()["code"] == 0


def test_pending_requires_login(agreement_client: TestClient) -> None:
    assert agreement_client.get("/api/v1/agreements/pending").status_code == 401


def test_pending_lists_untouched_agreements(agreement_client: TestClient) -> None:
    data = agreement_client.get("/api/v1/agreements/pending", headers=_auth()).json()["data"]
    assert {item["code"] for item in data} == {"user_agreement", "asr_sensitive"}
    assert all(item["reason"] == "never" for item in data)


def test_ack_records_and_reports_missing_required(agreement_client: TestClient) -> None:
    body = agreement_client.post(
        "/api/v1/agreements/ack",
        headers=_auth(),
        json={
            "items": [{"code": "asr_sensitive", "version": "v1.0.0", "action": "reject"}],
            "device_info": "iPhone 13 / iOS 17.4 / 0.1.0",
        },
    ).json()
    assert body["data"] == {"recorded": 1, "pending_required": ["user_agreement"]}

    # 拒绝过的可选协议不再出现在 pending 里，避免每次启动都骚扰用户
    pending = agreement_client.get("/api/v1/agreements/pending", headers=_auth()).json()["data"]
    assert {item["code"] for item in pending} == {"user_agreement"}


def test_ack_rejects_stale_version(agreement_client: TestClient) -> None:
    """用户把页面挂在后台、期间协议升版时，不能让他同意一份已经作废的协议。"""
    body = agreement_client.post(
        "/api/v1/agreements/ack",
        headers=_auth(),
        json={"items": [{"code": "user_agreement", "version": "v0.9.0", "action": "agree"}]},
    ).json()
    assert body["code"] == 40011


def test_revoke_overrides_earlier_agree(agreement_client: TestClient) -> None:
    """当前状态取最后一条记录：同意过再撤回，必需协议要重新变成未满足。"""
    agree = {"items": [{"code": "user_agreement", "version": "v1.0.0", "action": "agree"}]}
    assert (
        agreement_client.post("/api/v1/agreements/ack", headers=_auth(), json=agree).json()["data"][
            "pending_required"
        ]
        == []
    )

    revoke = {"items": [{"code": "user_agreement", "version": "v1.0.0", "action": "revoke"}]}
    body = agreement_client.post("/api/v1/agreements/ack", headers=_auth(), json=revoke).json()
    assert body["data"]["pending_required"] == ["user_agreement"]
