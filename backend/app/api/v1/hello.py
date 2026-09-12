"""前后端连通性自测接口。对应前端：pages/hello/index。

验证三件事：域名与端口可达、统一响应体解包正常、微信云托管的免鉴权身份注入是否生效。
"""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.deps import WxCloudIdentity, get_wx_identity
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/hello", tags=["hello"])


class HelloData(BaseModel):
    text: str


class WhoAmIData(BaseModel):
    from_wx_cloud: bool
    openid: str | None = None
    source: str | None = None


@router.get("", response_model=ApiResponse[HelloData], summary="联调用的固定文本")
async def get_hello() -> ApiResponse[HelloData]:
    return ApiResponse.ok(HelloData(text="welcome to MedAlong"))


@router.get("/whoami", response_model=ApiResponse[WhoAmIData], summary="验证云托管免鉴权链路")
async def whoami(identity: WxCloudIdentity = Depends(get_wx_identity)) -> ApiResponse[WhoAmIData]:
    """部署到微信云托管后，用 wx.cloud.callContainer 调这个接口应能拿到 openid。

    openid 只回传前 6 位做校验，避免完整标识出现在日志与前端缓存里。
    """
    masked = f"{identity.openid[:6]}***" if identity.openid else None
    return ApiResponse.ok(
        WhoAmIData(from_wx_cloud=identity.from_wx_cloud, openid=masked, source=identity.source)
    )
