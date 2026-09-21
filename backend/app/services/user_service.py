"""我的资料与偏好。

default_view 是界面偏好，改它不触碰 family_member.role——用户从「家属」切到「患者本人」
只是换首页布局，不会让他在任何家庭里的数据权限发生变化。
"""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFoundError
from app.models.user import User
from app.schemas.user import PreferencesUpdate


async def get_profile(session: AsyncSession, user_id: int) -> User:
    user = await session.scalar(select(User).where(User.id == user_id))
    if user is None:
        raise NotFoundError("用户不存在")
    return user


async def update_preferences(
    session: AsyncSession, user_id: int, payload: PreferencesUpdate
) -> User:
    """只写显式传了的字段。没传的保持原值，避免前端漏传把偏好重置成默认。"""
    user = await get_profile(session, user_id)
    changes = payload.model_dump(exclude_unset=True, exclude_none=True)
    for field, value in changes.items():
        setattr(user, field, value)
    if changes:
        user.updated_at = datetime.now(UTC).replace(tzinfo=None)
        await session.commit()
    return user
