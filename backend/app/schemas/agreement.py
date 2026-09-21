"""协议模块的接口契约。

出参刻意分成 Meta 与 Detail 两种：小程序启动只拉 Meta（几百字节），全文按需拉 Detail
并在本地按 content_hash 缓存。别为了省一个 schema 把 content 塞进列表接口。
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class AgreementMeta(BaseModel):
    """列表与 pending 用的元数据，不含正文。"""

    code: str
    version: str
    title: str
    consent_type: Literal["required", "optional"]
    content_hash: str
    update_desc: str | None = None
    published_at: datetime | None = None


class AgreementDetail(AgreementMeta):
    """全文。前端比对 content_hash 命中缓存时就不必请求这个接口。"""

    content: str


class PendingAgreement(AgreementMeta):
    reason: Literal["never", "reconsent"] = Field(
        description="never=从未处理过；reconsent=同意过旧版本且该版本要求重新同意"
    )


class AckItem(BaseModel):
    code: str
    version: str = Field(description="必须是当前生效版本，由 GET /agreements 返回")
    action: Literal["agree", "reject", "revoke"]


class AckRequest(BaseModel):
    """一次提交多条：注册第 4 步三个开关是同一个「同意并继续」提交的。"""

    items: list[AckItem] = Field(min_length=1, max_length=20)
    device_info: str | None = Field(
        default=None, max_length=255, description="机型/系统/小程序版本，不要传设备唯一标识"
    )


class AckResult(BaseModel):
    recorded: int
    pending_required: list[str] = Field(
        default_factory=list, description="仍未同意的必需协议 code；非空时前端不应放行注册"
    )
