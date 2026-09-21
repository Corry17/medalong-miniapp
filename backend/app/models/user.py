"""用户主体与登录凭据。对照 db/schema/01_user.sql、02_user_identity.sql。

这里只补了协议模块必须用到的部分：授权记录要外键指向 user，鉴权要拿 openid 换 user_id。
资料字段等 auth / users 模块落地时再补齐。
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.types import BigIntPk, UtcDateTime

# user.default_view：首页默认视角，不是身份。
# 身份是「用户 × 家庭」的属性，看 family_member.role——同一个人可以在妈妈的家庭里是家属、
# 在自己的家庭里是患者。鉴权一律走 family_member，不要读这一列。
#
# NULL 表示还没选过身份，登录时据此弹注册第 3 步；所以这一列不设默认值，
# 否则「选了患者本人」和「没选过」无法区分。渲染时把 NULL 当 VIEW_SELF 处理。
VIEW_SELF = "self"
VIEW_FAMILY = "family"


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(BigIntPk, primary_key=True, autoincrement=True)
    nickname: Mapped[str | None] = mapped_column(String(64))
    avatar_url: Mapped[str | None] = mapped_column(String(512))
    default_view: Mapped[str | None] = mapped_column(String(16))
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
    updated_at: Mapped[datetime] = mapped_column(UtcDateTime)
    last_login_at: Mapped[datetime | None] = mapped_column(UtcDateTime)


class UserIdentity(Base):
    __tablename__ = "user_identity"
    __table_args__ = (
        UniqueConstraint("provider", "identifier", name="uk_user_identity_provider_identifier"),
    )

    id: Mapped[int] = mapped_column(BigIntPk, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigIntPk, ForeignKey("user.id", name="fk_user_identity_user"), index=True
    )
    provider: Mapped[str] = mapped_column(String(16))
    identifier: Mapped[str] = mapped_column(String(128))
    unionid: Mapped[str | None] = mapped_column(String(128))
    verified_at: Mapped[datetime | None] = mapped_column(UtcDateTime)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
