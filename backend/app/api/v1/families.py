"""家庭邀请接口。对应前端：注册第 6 步「加入家庭」，以及老用户点邀请链接进来。

两个入口共用同一套判定与同一个页面，不要为老用户再画一个弹窗版本。
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user_id
from app.db.session import get_session
from app.schemas.common import ApiResponse
from app.schemas.family import InvitationPreview, JoinRequest, JoinResult
from app.services import family_service

router = APIRouter(prefix="/families", tags=["families"])


@router.get(
    "/invitation",
    response_model=ApiResponse[InvitationPreview],
    summary="按 token 预览邀请，决定第 6 步要不要弹",
)
async def preview_invitation(
    token: str = Query(min_length=1, max_length=32, description="来自分享卡片或二维码"),
    user_id: int = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_session),
) -> ApiResponse[InvitationPreview]:
    """返回单个预览而不是列表：邀请只能靠 token 发现，「我收到的邀请」这个查询不存在。

    state=invalid 也是 200，注册流程据此静默跳过第 6 步。
    """
    preview = await family_service.preview_invitation(session, user_id, token)
    return ApiResponse.ok(preview)


@router.post("/join", response_model=ApiResponse[JoinResult], summary="接受邀请并加入家庭")
async def join_family(
    payload: JoinRequest,
    user_id: int = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_session),
) -> ApiResponse[JoinResult]:
    """已是成员时返回 already_member 而不是报错，让「连点两次」是幂等的。"""
    result = await family_service.join_family(session, user_id, payload.token, payload.role)
    return ApiResponse.ok(result)
