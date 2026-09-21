"""我的资料与偏好。对应前端：注册第 3 步选身份，以及之后在「我的」里切换视角。"""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user_id
from app.db.session import get_session
from app.schemas.common import ApiResponse
from app.schemas.user import PreferencesUpdate, UserProfile
from app.services import user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.get(
    "/me",
    response_model=ApiResponse[UserProfile],
    summary="我的资料与偏好（default_view 为 null 时前端弹第 3 步）",
)
async def get_me(
    user_id: int = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_session),
) -> ApiResponse[UserProfile]:
    user = await user_service.get_profile(session, user_id)
    return ApiResponse.ok(UserProfile.model_validate(user, from_attributes=True))


@router.put(
    "/me/preferences",
    response_model=ApiResponse[UserProfile],
    summary="更新偏好（注册第 3 步提交身份选择，也用于之后切换视角）",
)
async def update_preferences(
    payload: PreferencesUpdate,
    user_id: int = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_session),
) -> ApiResponse[UserProfile]:
    """切换视角不影响权限：家庭内的可见范围始终由 family_member.role 决定。"""
    user = await user_service.update_preferences(session, user_id, payload)
    return ApiResponse.ok(UserProfile.model_validate(user, from_attributes=True))
