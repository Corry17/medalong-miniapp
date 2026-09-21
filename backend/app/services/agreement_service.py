"""协议与授权的业务规则。

三条规则集中在这里，路由层不重复实现：
1. 对外只能看到 is_current=1 的版本（历史版本要显式带 version 才给）；
2. 提交同意时版本必须还是当前生效版本，否则整批拒绝；
3. 当前授权状态 = user_authorization_log 里同 user+code 下 id 最大的那条。
"""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import (
    CODE_AGREEMENT_VERSION_STALE,
    ApiError,
    NotFoundError,
)
from app.models.agreement import (
    ACTION_AGREE,
    CONSENT_REQUIRED,
    Agreement,
    UserAuthorizationLog,
)
from app.schemas.agreement import AckItem


def content_hash(content: str) -> str:
    """协议正文指纹。发布时算一次存库，前端按它决定要不要重新拉全文。"""
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


async def list_current(session: AsyncSession) -> list[Agreement]:
    """所有生效协议，按 code 排序保证前端拿到的顺序稳定。"""
    result = await session.scalars(
        select(Agreement).where(Agreement.is_current == 1).order_by(Agreement.code)
    )
    return list(result)


async def get_agreement(session: AsyncSession, code: str, version: str | None = None) -> Agreement:
    """取全文。不带 version 给当前生效版本；带 version 给历史版本（用户查自己当年同意的那一版）。"""
    stmt = select(Agreement).where(Agreement.code == code)
    stmt = (
        stmt.where(Agreement.version == version)
        if version
        else stmt.where(Agreement.is_current == 1)
    )
    agreement = await session.scalar(stmt)
    if agreement is None or agreement.published_at is None:
        raise NotFoundError("协议不存在或尚未发布")
    return agreement


async def latest_actions(session: AsyncSession, user_id: int) -> dict[str, UserAuthorizationLog]:
    """该用户每个 code 的最后一次动作。

    先按 code 取 max(id) 再回表，比窗口函数更省，也能直接走 idx_ual_user_code_id。
    """
    latest_ids = (
        select(func.max(UserAuthorizationLog.id))
        .where(UserAuthorizationLog.user_id == user_id)
        .group_by(UserAuthorizationLog.agreement_code)
        .scalar_subquery()
    )
    rows = await session.scalars(
        select(UserAuthorizationLog).where(UserAuthorizationLog.id.in_(latest_ids))
    )
    return {row.agreement_code: row for row in rows}


async def list_pending(session: AsyncSession, user_id: int) -> list[tuple[Agreement, str]]:
    """还需要用户处理的协议，附带原因。

    两种情况要弹：从未处理过；以及同意过旧版本、而新版本标了 require_reconsent。
    已明确 reject 过的可选协议不再骚扰用户，让他自己去「我的」里开。
    """
    agreements = await list_current(session)
    actions = await latest_actions(session, user_id)
    pending: list[tuple[Agreement, str]] = []
    for agreement in agreements:
        action = actions.get(agreement.code)
        if action is None:
            pending.append((agreement, "never"))
        elif action.agreement_version != agreement.version and agreement.require_reconsent:
            pending.append((agreement, "reconsent"))
        elif agreement.consent_type == CONSENT_REQUIRED and action.action != ACTION_AGREE:
            # 必需协议被拒过或撤回过，下次进来还得问
            pending.append((agreement, "never"))
    return pending


async def record_actions(
    session: AsyncSession,
    user_id: int,
    items: list[AckItem],
    ip_address: str | None,
    device_info: str | None,
) -> int:
    """写入授权记录。只 INSERT，撤回也是插入 action=revoke。

    版本校验是必须的：用户可能把页面挂在后台很久，期间协议升了版，
    这时候放行就等于让他同意了一份已经作废的协议。
    """
    current = {a.code: a for a in await list_current(session)}
    for item in items:
        agreement = current.get(item.code)
        if agreement is None:
            raise NotFoundError(f"协议不存在或已下线：{item.code}")
        if agreement.version != item.version:
            raise ApiError(
                CODE_AGREEMENT_VERSION_STALE,
                f"《{agreement.title}》已更新到 {agreement.version}，请重新查看后再确认",
            )

    now = datetime.now(UTC).replace(tzinfo=None)
    session.add_all(
        [
            UserAuthorizationLog(
                user_id=user_id,
                agreement_code=item.code,
                agreement_version=item.version,
                action=item.action,
                ip_address=ip_address,
                device_info=device_info,
                created_at=now,
            )
            for item in items
        ]
    )
    await session.commit()
    return len(items)


async def missing_required(session: AsyncSession, user_id: int) -> list[str]:
    """仍未同意的必需协议。注册完成与关键业务接口都要用它把门，不能只信前端。"""
    agreements = await list_current(session)
    actions = await latest_actions(session, user_id)
    return [
        a.code
        for a in agreements
        if a.consent_type == CONSENT_REQUIRED and not _granted(actions.get(a.code), a)
    ]


async def is_granted(session: AsyncSession, user_id: int, code: str) -> bool:
    """功能闸门。诊中开转写前查 asr_sensitive，前端勾没勾不作为依据。"""
    agreement = await session.scalar(
        select(Agreement).where(Agreement.code == code, Agreement.is_current == 1)
    )
    if agreement is None:
        return False
    actions = await latest_actions(session, user_id)
    return _granted(actions.get(code), agreement)


def _granted(action: UserAuthorizationLog | None, agreement: Agreement) -> bool:
    """同意有效的条件：最后一次动作是 agree，且同意的就是当前生效版本。

    版本不一致时是否失效，取决于新版本有没有要求重新同意——小改错别字不该让所有人重新签。
    """
    if action is None or action.action != ACTION_AGREE:
        return False
    if action.agreement_version == agreement.version:
        return True
    return not agreement.require_reconsent
