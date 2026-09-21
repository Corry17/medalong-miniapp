"""我的资料与偏好。

default_view 是界面偏好而不是身份：它只换首页布局，不决定任何数据权限。
「切换视角不改动家庭内角色」那条断言要等 family 模型落地后才能写，见 test_families.py。
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Iterator
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db.base import Base
from app.db.session import get_session
from app.main import app
from app.models.user import User, UserIdentity

NOW = datetime.now(UTC).replace(tzinfo=None)
USER_ID = 1
OPENID = "oUSER0001"


@pytest.fixture
def user_client() -> Iterator[TestClient]:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async def override_get_session() -> AsyncIterator[AsyncSession]:
        async with factory() as session:
            yield session

    async def prepare() -> None:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with factory() as session:
            session.add_all(
                [
                    User(id=USER_ID, nickname="小敏", created_at=NOW, updated_at=NOW),
                    UserIdentity(
                        user_id=USER_ID,
                        provider="wechat",
                        identifier=OPENID,
                        created_at=NOW,
                    ),
                ]
            )
            await session.commit()

    asyncio.run(prepare())
    app.dependency_overrides[get_session] = override_get_session
    app.state.test_session_factory = factory
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    asyncio.run(engine.dispose())


def _auth() -> dict[str, str]:
    return {"X-WX-OPENID": OPENID}


def test_default_view_is_null_before_choosing(user_client: TestClient) -> None:
    """没选过身份必须是 null，不能是 self——否则前端无法判断要不要弹第 3 步。"""
    data = user_client.get("/api/v1/users/me", headers=_auth()).json()["data"]
    assert data["default_view"] is None
    assert data["nickname"] == "小敏"


def test_choosing_self_is_distinguishable_from_never_choosing(
    user_client: TestClient,
) -> None:
    """显式选「我是患者本人」之后不再是 null，第 3 步下次登录就不该弹了。"""
    data = user_client.put(
        "/api/v1/users/me/preferences", json={"default_view": "self"}, headers=_auth()
    ).json()["data"]
    assert data["default_view"] == "self"
    assert user_client.get("/api/v1/users/me", headers=_auth()).json()["data"]["default_view"] == (
        "self"
    )


def test_switch_view_persists(user_client: TestClient) -> None:
    """注册第 3 步选「我是家属」当场提交；之后在「我的」里还能切回来。"""
    data = user_client.put(
        "/api/v1/users/me/preferences", json={"default_view": "family"}, headers=_auth()
    ).json()["data"]
    assert data["default_view"] == "family"
    assert (
        user_client.get("/api/v1/users/me", headers=_auth()).json()["data"]["default_view"]
        == "family"
    )

    back = user_client.put(
        "/api/v1/users/me/preferences", json={"default_view": "self"}, headers=_auth()
    ).json()["data"]
    assert back["default_view"] == "self"


def test_empty_payload_keeps_current_value(user_client: TestClient) -> None:
    """前端漏传字段时不能把已选的身份抹回 null，那会导致第 3 步重复弹。"""
    user_client.put(
        "/api/v1/users/me/preferences", json={"default_view": "family"}, headers=_auth()
    )
    data = user_client.put("/api/v1/users/me/preferences", json={}, headers=_auth()).json()["data"]
    assert data["default_view"] == "family"


def test_invalid_view_is_rejected(user_client: TestClient) -> None:
    response = user_client.put(
        "/api/v1/users/me/preferences", json={"default_view": "doctor"}, headers=_auth()
    )
    assert response.status_code == 422


def test_preferences_requires_login(user_client: TestClient) -> None:
    assert user_client.get("/api/v1/users/me").status_code == 401
