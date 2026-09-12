"""路由公共依赖。

目前只有微信云托管的免鉴权身份读取；后续 JWT 解析、家庭权限校验、分页参数都加在这里。
"""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Header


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
