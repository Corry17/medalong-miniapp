"""家庭邀请的业务规则。

判定全部集中在这里，路由和前端都不重复实现——否则注册流程和「老用户点链接」
两个入口会长出两套规则。

一条贯穿全文的原则：**判断用户有没有响应过邀请，看 family_member，不看 used_count。**
used_count 只记录被接受过几次，不记录是谁；群发链接更无从得知。
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, cast

from sqlalchemy import case, func, select, update
from sqlalchemy.engine import CursorResult
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import CODE_INVITATION_INVALID, ApiError
from app.models.family import (
    FAMILY_ACTIVE,
    INVITATION_ACTIVE,
    INVITATION_EXHAUSTED,
    MEMBER_ACTIVE,
    MEMBER_LEFT,
    MEMBER_REMOVED,
    MEMBER_ROLE_MEMBER,
    Family,
    FamilyInvitation,
    FamilyMember,
)
from app.models.user import User
from app.schemas.family import InvitationPreview, JoinResult

INVALID = InvitationPreview(state="invalid")


@dataclass(frozen=True)
class _Loaded:
    """一次查询拿齐判定需要的全部事实。"""

    invitation: FamilyInvitation
    family: Family
    inviter_nickname: str | None
    member: FamilyMember | None


def _now() -> datetime:
    """库里存的是 naive UTC，比较前要脱掉 tzinfo，否则 MySQL 侧比较会报类型错。"""
    return datetime.now(UTC).replace(tzinfo=None)


async def _load(session: AsyncSession, user_id: int, token: str) -> _Loaded | None:
    """按 token 取邀请，连带当前用户在该家庭的成员行。

    有效性条件**故意不写进 WHERE**：查不到行就分不清是 token 是假的、刚好过期、
    还是用户已经是成员，前端只能一律显示「邀请无效」，用户看了摸不着头脑。
    """
    stmt = (
        select(FamilyInvitation, Family, User.nickname, FamilyMember)
        .join(Family, Family.id == FamilyInvitation.family_id)
        .join(User, User.id == FamilyInvitation.inviter_id)
        .outerjoin(
            FamilyMember,
            (FamilyMember.family_id == FamilyInvitation.family_id)
            & (FamilyMember.user_id == user_id),
        )
        .where(FamilyInvitation.token == token)
    )
    row = (await session.execute(stmt)).first()
    if row is None:
        return None
    # outerjoin 的成员行可能为空，静态类型上看不出来，由 _Loaded.member 承接 None
    invitation, family, nickname, member = row
    return _Loaded(invitation=invitation, family=family, inviter_nickname=nickname, member=member)


def _is_usable(loaded: _Loaded) -> bool:
    """邀请本身还能不能用。四个条件缺一不可。"""
    invitation = loaded.invitation
    return (
        loaded.family.status == FAMILY_ACTIVE
        and invitation.status == INVITATION_ACTIVE
        and invitation.expires_at > _now()
        and invitation.used_count < invitation.max_uses
    )


def _resolve_state(loaded: _Loaded, user_id: int) -> str:
    """判定顺序：无效 → 自己的链接 → 已是成员 → 可重新加入 → 可加入。"""
    if not _is_usable(loaded):
        return "invalid"
    if loaded.invitation.inviter_id == user_id:
        return "self"

    member = loaded.member
    if member is None:
        return "joinable"
    if member.status == MEMBER_ACTIVE:
        # 群发链接与定向链接指向同一个家庭时 token 不同、family_id 相同，
        # 所以去重键是 family_id：从任一链接加入后，另一个链接不再弹邀请页。
        return "already_member"
    if member.status == MEMBER_LEFT:
        return "can_rejoin"
    if member.status == MEMBER_REMOVED:
        # 被管理员移除过的人，不能拿移除之前的旧链接绕回来
        if member.left_at is not None and loaded.invitation.created_at <= member.left_at:
            return "invalid"
        return "can_rejoin"
    return "joinable"


async def _count_other_families(session: AsyncSession, user_id: int, family_id: int) -> int:
    """该用户已加入的其他家庭数。

    一个用户可以同时属于多个家庭（唯一键是 family_id + user_id）。以患者身份加入第二个
    家庭时，他的就诊记录会同时对两边可见，所以要让前端提示一句，把决定权交回用户。
    """
    count = await session.scalar(
        select(func.count())
        .select_from(FamilyMember)
        .where(
            FamilyMember.user_id == user_id,
            FamilyMember.family_id != family_id,
            FamilyMember.status == MEMBER_ACTIVE,
        )
    )
    return int(count or 0)


async def preview_invitation(session: AsyncSession, user_id: int, token: str) -> InvitationPreview:
    """第 6 步要不要弹、弹成什么样，由这里的 state 决定。

    无效邀请返回 200 + state=invalid，而不是错误码：注册流程要静默跳过这一步，
    走错误码会让前端的统一拦截器弹出一个用户看不懂的 toast。
    """
    loaded = await _load(session, user_id, token)
    if loaded is None:
        return INVALID

    state = _resolve_state(loaded, user_id)
    if state == "invalid":
        return INVALID

    return InvitationPreview(
        state=state,  # type: ignore[arg-type]
        family_id=loaded.family.id,
        family_name=loaded.family.name,
        inviter_nickname=loaded.inviter_nickname,
        expires_at=loaded.invitation.expires_at,
        other_family_count=await _count_other_families(session, user_id, loaded.family.id),
    )


async def join_family(session: AsyncSession, user_id: int, token: str, role: str) -> JoinResult:
    """接受邀请。抢名额与写成员必须在同一个事务里。

    先判成员再抢名额，顺序不能倒：已经在家庭里的人反复点链接，不能消耗 used_count，
    否则群发链接的名额会被自己人点光，真正的新成员反而加不进来。
    这也让「连点两次接受」天然幂等。
    """
    loaded = await _load(session, user_id, token)
    if loaded is None:
        raise ApiError(CODE_INVITATION_INVALID, "邀请链接无效")

    # 锁成员行：并发下两个请求同时判定「不是成员」会双倍消耗名额
    if loaded.member is not None:
        await session.execute(
            select(FamilyMember.id).where(FamilyMember.id == loaded.member.id).with_for_update()
        )

    state = _resolve_state(loaded, user_id)
    if state == "already_member":
        return JoinResult(
            state="already_member",
            family_id=loaded.family.id,
            family_name=loaded.family.name,
            role=loaded.member.role,  # type: ignore[union-attr,arg-type]
        )
    if state in ("invalid", "self"):
        message = "这是你自己发出的邀请链接" if state == "self" else "邀请已失效"
        raise ApiError(CODE_INVITATION_INVALID, message)

    # 条件更新抢名额：不能先 SELECT 再 UPDATE，并发下会超发
    consume = (
        update(FamilyInvitation)
        .where(
            FamilyInvitation.id == loaded.invitation.id,
            FamilyInvitation.status == INVITATION_ACTIVE,
            FamilyInvitation.used_count < FamilyInvitation.max_uses,
            FamilyInvitation.expires_at > _now(),
        )
        .values(
            used_count=FamilyInvitation.used_count + 1,
            status=case(
                (
                    FamilyInvitation.used_count + 1 >= FamilyInvitation.max_uses,
                    INVITATION_EXHAUSTED,
                ),
                else_=FamilyInvitation.status,
            ),
        )
    )
    # UPDATE 的返回值运行时是 CursorResult，只有它带 rowcount
    consumed = cast("CursorResult[Any]", await session.execute(consume))
    if consumed.rowcount == 0:
        # 名额被别人抢了，或刚好过期
        await session.rollback()
        raise ApiError(CODE_INVITATION_INVALID, "邀请已被使用完或已过期")

    now = _now()
    if loaded.member is None:
        session.add(
            FamilyMember(
                family_id=loaded.family.id,
                user_id=user_id,
                role=role,
                member_role=MEMBER_ROLE_MEMBER,
                status=MEMBER_ACTIVE,
                joined_at=now,
            )
        )
        result_state = "joined"
    else:
        await session.execute(
            update(FamilyMember)
            .where(FamilyMember.id == loaded.member.id)
            .values(role=role, status=MEMBER_ACTIVE, joined_at=now, left_at=None)
        )
        result_state = "rejoined"

    await session.commit()
    return JoinResult(
        state=result_state,  # type: ignore[arg-type]
        family_id=loaded.family.id,
        family_name=loaded.family.name,
        role=role,  # type: ignore[arg-type]
    )
