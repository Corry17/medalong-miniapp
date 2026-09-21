"""家庭邀请的判定与接受。覆盖讨论过的每个边界情况。

最要紧的两条：
- 去重键是 family_id 不是 token（群发链接 + 定向链接指向同一家庭时不能重复弹）；
- 已是成员的人点链接不能消耗 used_count，否则群发名额会被自己人点光。
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Iterator
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db.base import Base
from app.db.session import get_session
from app.main import app
from app.models.family import Family, FamilyInvitation, FamilyMember
from app.models.user import User, UserIdentity

NOW = datetime.now(UTC).replace(tzinfo=None)  # 库里存 naive UTC
INVITEE_ID, INVITER_ID = 1, 2
INVITEE_OPENID = "oINVITEE001"
FAMILY_ID, OTHER_FAMILY_ID = 10, 11

# 同一个家庭的两个链接：群发的和定向的
GROUP_TOKEN = "t_group_0000000000000000000000"
DIRECT_TOKEN = "t_direct_000000000000000000000"


@pytest.fixture
def family_client() -> Iterator[TestClient]:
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
                    User(id=INVITEE_ID, nickname="王秀兰", created_at=NOW, updated_at=NOW),
                    User(id=INVITER_ID, nickname="小敏", created_at=NOW, updated_at=NOW),
                    UserIdentity(
                        user_id=INVITEE_ID,
                        provider="wechat",
                        identifier=INVITEE_OPENID,
                        created_at=NOW,
                    ),
                    Family(
                        id=FAMILY_ID,
                        name="妈妈的就诊群",
                        status="active",
                        creator_id=INVITER_ID,
                        created_at=NOW,
                        updated_at=NOW,
                    ),
                    Family(
                        id=OTHER_FAMILY_ID,
                        name="弟弟建的群",
                        status="active",
                        creator_id=INVITER_ID,
                        created_at=NOW,
                        updated_at=NOW,
                    ),
                    FamilyMember(
                        family_id=FAMILY_ID,
                        user_id=INVITER_ID,
                        role="companion",
                        member_role="owner",
                        status="active",
                        joined_at=NOW,
                    ),
                    FamilyInvitation(
                        family_id=FAMILY_ID,
                        inviter_id=INVITER_ID,
                        token=GROUP_TOKEN,
                        expires_at=NOW + timedelta(hours=24),
                        max_uses=5,
                        used_count=0,
                        status="active",
                        created_at=NOW,
                    ),
                    FamilyInvitation(
                        family_id=FAMILY_ID,
                        inviter_id=INVITER_ID,
                        token=DIRECT_TOKEN,
                        expires_at=NOW + timedelta(hours=24),
                        max_uses=1,
                        used_count=0,
                        status="active",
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
    return {"X-WX-OPENID": INVITEE_OPENID}


def _preview(client: TestClient, token: str) -> dict[str, object]:
    return client.get(
        "/api/v1/families/invitation", params={"token": token}, headers=_auth()
    ).json()["data"]


def _join(client: TestClient, token: str, role: str = "patient") -> dict[str, object]:
    return client.post(
        "/api/v1/families/join", json={"token": token, "role": role}, headers=_auth()
    ).json()


async def _fetch_invitation(client: TestClient, token: str) -> FamilyInvitation:
    factory = client.app.state.test_session_factory
    async with factory() as session:
        invitation = await session.scalar(
            select(FamilyInvitation).where(FamilyInvitation.token == token)
        )
        assert invitation is not None
        return invitation


def test_preview_requires_login(family_client: TestClient) -> None:
    response = family_client.get("/api/v1/families/invitation", params={"token": GROUP_TOKEN})
    assert response.status_code == 401


def test_preview_joinable(family_client: TestClient) -> None:
    data = _preview(family_client, GROUP_TOKEN)
    assert data["state"] == "joinable"
    assert data["family_name"] == "妈妈的就诊群"
    assert data["inviter_nickname"] == "小敏"
    assert data["other_family_count"] == 0


def test_preview_unknown_token_is_invalid_not_error(family_client: TestClient) -> None:
    """注册流程要静默跳过第 6 步，所以无效邀请是 200 + state=invalid。"""
    response = family_client.get(
        "/api/v1/families/invitation", params={"token": "t_not_exist"}, headers=_auth()
    )
    assert response.status_code == 200
    body = response.json()
    assert body["code"] == 0
    assert body["data"]["state"] == "invalid"
    assert body["data"]["family_id"] is None


def test_second_link_does_not_prompt_again(family_client: TestClient) -> None:
    """从群发链接加入后，再点定向链接不应再弹邀请页——去重键是 family_id。"""
    assert _join(family_client, GROUP_TOKEN)["data"]["state"] == "joined"
    assert _preview(family_client, DIRECT_TOKEN)["state"] == "already_member"


def test_already_member_does_not_consume_quota(family_client: TestClient) -> None:
    """已是成员的人反复点链接，不能吃掉群发链接的名额。"""
    _join(family_client, GROUP_TOKEN)
    again = _join(family_client, DIRECT_TOKEN)
    assert again["data"]["state"] == "already_member"

    direct = asyncio.run(_fetch_invitation(family_client, DIRECT_TOKEN))
    assert direct.used_count == 0
    assert direct.status == "active"


def test_join_twice_is_idempotent(family_client: TestClient) -> None:
    assert _join(family_client, GROUP_TOKEN)["data"]["state"] == "joined"
    assert _join(family_client, GROUP_TOKEN)["data"]["state"] == "already_member"
    group = asyncio.run(_fetch_invitation(family_client, GROUP_TOKEN))
    assert group.used_count == 1


def test_join_exhausts_single_use_link(family_client: TestClient) -> None:
    assert _join(family_client, DIRECT_TOKEN)["data"]["state"] == "joined"
    direct = asyncio.run(_fetch_invitation(family_client, DIRECT_TOKEN))
    assert direct.used_count == 1
    assert direct.status == "exhausted"


def test_preview_self_invitation(family_client: TestClient) -> None:
    """邀请人自己点自己的链接。"""
    factory = family_client.app.state.test_session_factory

    async def make_inviter_current() -> None:
        async with factory() as session:
            session.add(
                UserIdentity(
                    user_id=INVITER_ID,
                    provider="wechat",
                    identifier="oINVITER001",
                    created_at=NOW,
                )
            )
            await session.commit()

    asyncio.run(make_inviter_current())
    data = family_client.get(
        "/api/v1/families/invitation",
        params={"token": GROUP_TOKEN},
        headers={"X-WX-OPENID": "oINVITER001"},
    ).json()["data"]
    assert data["state"] == "self"


def test_expired_invitation_is_invalid(family_client: TestClient) -> None:
    factory = family_client.app.state.test_session_factory

    async def expire() -> None:
        async with factory() as session:
            invitation = await session.scalar(
                select(FamilyInvitation).where(FamilyInvitation.token == GROUP_TOKEN)
            )
            assert invitation is not None
            invitation.expires_at = NOW - timedelta(minutes=1)
            await session.commit()

    asyncio.run(expire())
    assert _preview(family_client, GROUP_TOKEN)["state"] == "invalid"
    assert _join(family_client, GROUP_TOKEN)["code"] == 40020


def test_left_member_can_rejoin(family_client: TestClient) -> None:
    factory = family_client.app.state.test_session_factory

    async def leave() -> None:
        async with factory() as session:
            session.add(
                FamilyMember(
                    family_id=FAMILY_ID,
                    user_id=INVITEE_ID,
                    role="patient",
                    member_role="member",
                    status="left",
                    joined_at=NOW - timedelta(days=30),
                    left_at=NOW - timedelta(days=1),
                )
            )
            await session.commit()

    asyncio.run(leave())
    assert _preview(family_client, GROUP_TOKEN)["state"] == "can_rejoin"
    assert _join(family_client, GROUP_TOKEN)["data"]["state"] == "rejoined"


def test_removed_member_cannot_reuse_old_link(family_client: TestClient) -> None:
    """被移除的人不能拿移除之前的旧链接绕回来。"""
    factory = family_client.app.state.test_session_factory

    async def remove_after_invite() -> None:
        async with factory() as session:
            session.add(
                FamilyMember(
                    family_id=FAMILY_ID,
                    user_id=INVITEE_ID,
                    role="patient",
                    member_role="member",
                    status="removed",
                    joined_at=NOW - timedelta(days=30),
                    left_at=NOW + timedelta(hours=1),  # 移除发生在邀请创建之后
                )
            )
            await session.commit()

    asyncio.run(remove_after_invite())
    assert _preview(family_client, GROUP_TOKEN)["state"] == "invalid"
    assert _join(family_client, GROUP_TOKEN)["code"] == 40020


def test_removed_member_can_use_new_link(family_client: TestClient) -> None:
    """移除之后重新邀请的，允许回来。"""
    factory = family_client.app.state.test_session_factory

    async def remove_before_invite() -> None:
        async with factory() as session:
            session.add(
                FamilyMember(
                    family_id=FAMILY_ID,
                    user_id=INVITEE_ID,
                    role="patient",
                    member_role="member",
                    status="removed",
                    joined_at=NOW - timedelta(days=30),
                    left_at=NOW - timedelta(days=1),  # 移除发生在邀请创建之前
                )
            )
            await session.commit()

    asyncio.run(remove_before_invite())
    assert _preview(family_client, GROUP_TOKEN)["state"] == "can_rejoin"


def test_other_family_count_triggers_notice(family_client: TestClient) -> None:
    """已在别的家庭时要让前端提示：就诊记录将同时对两个家庭可见。"""
    factory = family_client.app.state.test_session_factory

    async def join_other_family() -> None:
        async with factory() as session:
            session.add(
                FamilyMember(
                    family_id=OTHER_FAMILY_ID,
                    user_id=INVITEE_ID,
                    role="patient",
                    member_role="member",
                    status="active",
                    joined_at=NOW,
                )
            )
            await session.commit()

    asyncio.run(join_other_family())
    data = _preview(family_client, GROUP_TOKEN)
    assert data["state"] == "joinable"
    assert data["other_family_count"] == 1
