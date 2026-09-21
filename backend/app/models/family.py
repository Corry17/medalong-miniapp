"""家庭、成员与邀请。

对照 db/schema/04_family.sql、05_family_member.sql、06_family_invitation.sql。
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.types import BigIntPk, SmallUInt, UtcDateTime

# family_member.role：身份的唯一落库点，决定就诊记录在家庭内对谁可见
ROLE_PATIENT = "patient"
ROLE_COMPANION = "companion"

# family_member.member_role：家庭内的管理权限，与 role 无关
MEMBER_ROLE_OWNER = "owner"
MEMBER_ROLE_ADMIN = "admin"
MEMBER_ROLE_MEMBER = "member"

# family_member.status
MEMBER_ACTIVE = "active"
MEMBER_LEFT = "left"
MEMBER_REMOVED = "removed"

# family_invitation.status
INVITATION_ACTIVE = "active"
INVITATION_REVOKED = "revoked"
INVITATION_EXHAUSTED = "exhausted"
INVITATION_EXPIRED = "expired"

FAMILY_ACTIVE = "active"


class Family(Base):
    __tablename__ = "family"

    id: Mapped[int] = mapped_column(BigIntPk, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(16), default=FAMILY_ACTIVE)
    creator_id: Mapped[int] = mapped_column(
        BigIntPk, ForeignKey("user.id", name="fk_family_creator"), index=True
    )
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
    updated_at: Mapped[datetime] = mapped_column(UtcDateTime)


class FamilyMember(Base):
    """成员身份。判断「用户有没有响应过邀请」的唯一权威，不要去看 invitation.used_count。"""

    __tablename__ = "family_member"
    __table_args__ = (
        UniqueConstraint("family_id", "user_id", name="uk_family_member_family_user"),
        Index("idx_family_member_user_status", "user_id", "status"),
        Index("idx_family_member_family_role_status", "family_id", "role", "status"),
    )

    id: Mapped[int] = mapped_column(BigIntPk, primary_key=True, autoincrement=True)
    family_id: Mapped[int] = mapped_column(
        BigIntPk, ForeignKey("family.id", name="fk_family_member_family")
    )
    user_id: Mapped[int] = mapped_column(
        BigIntPk, ForeignKey("user.id", name="fk_family_member_user")
    )
    role: Mapped[str] = mapped_column(String(16))
    member_role: Mapped[str] = mapped_column(String(16), default=MEMBER_ROLE_MEMBER)
    status: Mapped[str] = mapped_column(String(16), default=MEMBER_ACTIVE)
    joined_at: Mapped[datetime] = mapped_column(UtcDateTime)
    left_at: Mapped[datetime | None] = mapped_column(UtcDateTime)


class FamilyInvitation(Base):
    """链接式邀请：谁拿到 token 谁能用，表里没有被邀请人字段。

    max_uses=1 限制的是「只能被接受一次」，不是「只有某个人能接受」。
    定向邀请（按手机号找人）要另加 invitee_phone 列，第一期不做。
    """

    __tablename__ = "family_invitation"
    __table_args__ = (
        UniqueConstraint("token", name="uk_family_invitation_token"),
        Index("idx_family_invitation_family_status", "family_id", "status"),
    )

    id: Mapped[int] = mapped_column(BigIntPk, primary_key=True, autoincrement=True)
    family_id: Mapped[int] = mapped_column(
        BigIntPk, ForeignKey("family.id", name="fk_family_invitation_family")
    )
    inviter_id: Mapped[int] = mapped_column(
        BigIntPk, ForeignKey("user.id", name="fk_family_invitation_inviter")
    )
    token: Mapped[str] = mapped_column(String(32))
    expires_at: Mapped[datetime] = mapped_column(UtcDateTime)
    max_uses: Mapped[int] = mapped_column(SmallUInt)
    used_count: Mapped[int] = mapped_column(SmallUInt, default=0)
    status: Mapped[str] = mapped_column(String(16), default=INVITATION_ACTIVE)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
