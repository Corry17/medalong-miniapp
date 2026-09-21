"""我的资料与偏好的接口契约。"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

DefaultView = Literal["self", "family"]


class UserProfile(BaseModel):
    id: int
    nickname: str | None = None
    avatar_url: str | None = None
    default_view: DefaultView | None = Field(
        default=None,
        description=("首页默认视角。null=还没选过身份，前端据此弹注册第 3 步，渲染时按 self 处理"),
    )


class PreferencesUpdate(BaseModel):
    """偏好更新。只更新显式传了的字段，没传的保持原值。

    注册第 3 步选完身份立刻提交，之后在「我的」里切换视角走同一个接口。
    以后的字号、关怀模式、语音播报开关也加在这里。
    """

    default_view: DefaultView | None = Field(
        default=None,
        description="首页默认视角。只影响布局与适老化默认值，不改变任何家庭里的权限",
    )
