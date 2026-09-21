"""家庭邀请的接口契约。

预览接口返回单个对象而不是列表：按当前表结构，邀请只能靠 token 发现
（family_invitation 没有被邀请人字段），所以「列出我收到的邀请」这个查询不存在。
将来做定向邀请时另开 GET /families/invitations（复数）返回列表，两者不要混。
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

InvitationState = Literal["joinable", "can_rejoin", "already_member", "self", "invalid"]


class InvitationPreview(BaseModel):
    """第 6 步「加入家庭」的渲染依据。前端只看 state，不自己判断有效性。"""

    state: InvitationState = Field(
        description=(
            "joinable=可加入；can_rejoin=曾退出可重新加入；"
            "already_member=已在该家庭；self=自己发的链接；invalid=过期/用完/撤销"
        )
    )
    family_id: int | None = None
    family_name: str | None = None
    inviter_nickname: str | None = None
    expires_at: datetime | None = None
    other_family_count: int = Field(
        default=0,
        description=(
            "该用户已加入的其他家庭数。>0 且以患者身份加入时，"
            "前端要提示就诊记录将同时对多个家庭可见"
        ),
    )


class JoinRequest(BaseModel):
    token: str = Field(min_length=1, max_length=32)
    role: Literal["patient", "companion"] = Field(
        description=(
            "来自注册第 3 步的身份选择。自报身份不构成越权："
            "声明为 patient 只会让自己的记录对家庭可见"
        )
    )


class JoinResult(BaseModel):
    state: Literal["joined", "rejoined", "already_member"]
    family_id: int
    family_name: str
    role: Literal["patient", "companion"]
