"""我的资料与偏好。

钉住一条容易被写错的规则：切换 default_view 不能碰 family_member.role——
视角是界面偏好，role 是权限，两者混在一起会变成越权入口。
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Iterator
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db.base import Base
from app.db.session import get_session
from app.main import app
from app.models.family import Family, FamilyMember
from app.models.user import User, UserIdentity

NOW = datetime.now(UTC).replace(tzinfo=None)
USER_ID, FAMILY_ID = 1, 10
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
                    Family(
                        id=FAMILY_ID,
                        name="妈妈的就诊群",
                        status="active",
                        creator_id=USER_ID,
                        created_at=NOW,
                        updated_at=NOW,
                    ),
                    # 小敏在妈妈的家庭里是家属，这个身份不该因为切换视角而改变
                    FamilyMember(
                        family_id=FAMILY_ID,
                        user_id=USER_ID,
                        role="companion",
                        member_role="owner",
                        status="active",
                        joined_at=NOW,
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


def test_switch_view_does_not_change_family_role(user_client: TestClient) -> None:
    """从家属切到患者只换界面，不能把他在妈妈家庭里的 role 改掉。"""
    user_client.put("/api/v1/users/me/preferences", json={"default_view": "self"}, headers=_auth())

    async def fetch_role() -> str:
        factory = user_client.app.state.test_session_factory
        async with factory() as session:
            role = await session.scalar(
                select(FamilyMember.role).where(
                    FamilyMember.family_id == FAMILY_ID, FamilyMember.user_id == USER_ID
                )
            )
            assert role is not None
            return role

    assert asyncio.run(fetch_role()) == "companion"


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
