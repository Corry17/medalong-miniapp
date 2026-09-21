"""路由公共依赖。

目前有微信云托管的免鉴权身份读取和由它换取的 user_id；
后续 JWT 解析、家庭权限校验、分页参数都加在这里。
"""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Depends, Header, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.errors import UnauthorizedError
from app.core.logging import bind_log_context, mask
from app.db.session import get_session
from app.models.user import UserIdentity


@dataclass(frozen=True)
class WxCloudIdentity:
    """微信云托管在「免鉴权调用」时注入的身份头。

    小程序用 wx.cloud.callContainer / connectContainer 访问时，网关会自动带上
    X-WX-OPENID 等请求头，服务内不需要再走 code2session。
    直连（H5 调试、自建域名）时这些头为空，此时改用 Authorization 里的 JWT。
    """

    openid: str | None
    unionid: str | None
    appid: str | None
    source: str | None

    @property
    def from_wx_cloud(self) -> bool:
        return bool(self.openid)


async def get_wx_identity(
    x_wx_openid: str | None = Header(default=None),
    x_wx_unionid: str | None = Header(default=None),
    x_wx_appid: str | None = Header(default=None),
    x_wx_source: str | None = Header(default=None),
) -> WxCloudIdentity:
    return WxCloudIdentity(
        openid=x_wx_openid, unionid=x_wx_unionid, appid=x_wx_appid, source=x_wx_source
    )


async def get_current_user_id(
    identity: WxCloudIdentity = Depends(get_wx_identity),
    x_debug_user_id: str | None = Header(default=None),
    session: AsyncSession = Depends(get_session),
) -> int:
    """解析当前登录用户。

    auth 模块（JWT）还没落地，所以现在只支持两条路：
    - 云托管注入的 openid，查 user_identity 换 user_id；
    - 本地开发用 X-Debug-User-Id 直接指定，仅 app_env=local 生效，测试/线上一律无效。

    JWT 接上后在这里加一条分支，调用方（路由）不需要改。
    """
    if identity.openid:
        user_id = await session.scalar(
            select(UserIdentity.user_id).where(
                UserIdentity.provider == "wechat",
                UserIdentity.identifier == identity.openid,
            )
        )
        if user_id is None:
            raise UnauthorizedError("账号不存在，请重新登录")
        # 绑进日志上下文：这次请求里之后的每条日志（含 access 记录）都会带上调用者
        bind_log_context(user_id=user_id, openid=mask(identity.openid))
        return user_id

    if settings.app_env == "local" and x_debug_user_id and x_debug_user_id.isdigit():
        bind_log_context(user_id=int(x_debug_user_id), auth="debug-header")
        return int(x_debug_user_id)

    raise UnauthorizedError()


def get_client_ip(request: Request) -> str | None:
    """取客户端 IP，只信任网关补的 X-Forwarded-For 最左一跳。

    授权记录里的 IP 是合规证据，不能让前端自己传。
    """
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()[:45]
    return request.client.host if request.client else None
