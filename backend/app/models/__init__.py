"""模型汇总。

Alembic 的 autogenerate 只认识 Base.metadata 里已经注册的表，所以每张新表都要在这里
import 一次，否则迁移会把它当成「不存在」而生成删表语句。
"""

from __future__ import annotations

from app.models.agreement import Agreement, UserAuthorizationLog
from app.models.family import Family, FamilyInvitation, FamilyMember
from app.models.user import User, UserIdentity

__all__ = [
    "Agreement",
    "Family",
    "FamilyInvitation",
    "FamilyMember",
    "User",
    "UserAuthorizationLog",
    "UserIdentity",
]
