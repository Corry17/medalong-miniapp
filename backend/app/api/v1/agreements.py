"""协议与授权接口。对应前端：pages/login/* 的 9 步注册流程。

前两个接口免鉴权：登录页底部点《用户协议》时用户还没登录，要求 Bearer 会让链接点不开。
后两个接口需要登录身份。
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_client_ip, get_current_user_id
from app.db.session import get_session
from app.schemas.agreement import (
    AckRequest,
    AckResult,
    AgreementDetail,
    AgreementMeta,
    PendingAgreement,
)
from app.schemas.common import ApiResponse
from app.services import agreement_service

router = APIRouter(prefix="/agreements", tags=["agreements"])


@router.get(
    "",
    response_model=ApiResponse[list[AgreementMeta]],
    summary="当前生效协议的元数据（不含正文）",
)
async def list_agreements(
    session: AsyncSession = Depends(get_session),
) -> ApiResponse[list[AgreementMeta]]:
    """小程序进登录页时调一次。只有元数据，几百字节。

    正文不在这里返回：6 份全文加起来几十到上百 KB，而多数用户一份都不会点开。
    前端拿 content_hash 判断本地缓存是否还有效。
    """
    agreements = await agreement_service.list_current(session)
    return ApiResponse.ok(
        [AgreementMeta.model_validate(a, from_attributes=True) for a in agreements]
    )


@router.get(
    "/pending",
    response_model=ApiResponse[list[PendingAgreement]],
    summary="当前用户还需要处理的协议",
)
async def list_pending(
    user_id: int = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_session),
) -> ApiResponse[list[PendingAgreement]]:
    """登录后和每次启动都调。协议升版时这里会自动带出来，前端不用写死版本号。"""
    pending = await agreement_service.list_pending(session, user_id)
    return ApiResponse.ok(
        [
            PendingAgreement(
                **AgreementMeta.model_validate(a, from_attributes=True).model_dump(),
                reason=reason,
            )
            for a, reason in pending
        ]
    )


@router.get(
    "/{code}",
    response_model=ApiResponse[AgreementDetail],
    summary="协议全文",
)
async def get_agreement(
    code: str,
    version: str | None = Query(
        default=None, description="不传给当前生效版本；传了给历史版本，用于查看当年同意的那一版"
    ),
    session: AsyncSession = Depends(get_session),
) -> ApiResponse[AgreementDetail]:
    agreement = await agreement_service.get_agreement(session, code, version)
    return ApiResponse.ok(AgreementDetail.model_validate(agreement, from_attributes=True))


@router.post("/ack", response_model=ApiResponse[AckResult], summary="记录同意/拒绝/撤回")
async def ack_agreements(
    payload: AckRequest,
    request: Request,
    user_id: int = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_session),
) -> ApiResponse[AckResult]:
    """一次可提交多条（第 4 步三个开关是同一次提交）。

    IP 由服务端从请求里取，不接受前端传；device_info 只能前端给，入库前已被 schema 限长。
    """
    recorded = await agreement_service.record_actions(
        session,
        user_id=user_id,
        items=payload.items,
        ip_address=get_client_ip(request),
        device_info=payload.device_info,
    )
    missing = await agreement_service.missing_required(session, user_id)
    return ApiResponse.ok(AckResult(recorded=recorded, pending_required=missing))
