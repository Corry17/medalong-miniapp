"""协议正文与用户授权记录。对照 db/schema/12_agreement.sql、13_user_authorization_log.sql。"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Computed, ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.types import BigIntPk, MediumText, TinyFlag, UtcDateTime

# agreement.code 取值。业务代码里不要写裸字符串，闸门判断都引这些常量。
CODE_USER_AGREEMENT = "user_agreement"
CODE_PRIVACY_POLICY = "privacy_policy"
CODE_SERVICE_ASSIST = "service_assist"
CODE_HUMAN_QC = "human_qc"
CODE_RESEARCH_OPTIMIZE = "research_optimize"
CODE_ASR_SENSITIVE = "asr_sensitive"

# consent_type 取值。只回答一个问题：不同意能不能完成注册。
# 功能级影响（如不同意 asr_sensitive 就不能开转写）由各业务接口按 code 自己判断。
CONSENT_REQUIRED = "required"
CONSENT_OPTIONAL = "optional"

# action 取值。reject 也要记：能证明用户看到了并选择了拒绝，而不是没看到。
ACTION_AGREE = "agree"
ACTION_REJECT = "reject"
ACTION_REVOKE = "revoke"


class Agreement(Base):
    """一行 = 一个协议的一个版本。已发布行禁止改正文，改字只能出新版本。"""

    __tablename__ = "agreement"
    __table_args__ = (
        UniqueConstraint("code", "version", name="uk_agreement_code_version"),
        # 「同一个 code 只能有一个生效版本」交给数据库，而不是靠两条 UPDATE 的执行顺序
        UniqueConstraint("current_code", name="uk_agreement_current_code"),
        Index("idx_agreement_current_consent", "is_current", "consent_type"),
    )

    id: Mapped[int] = mapped_column(BigIntPk, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(32))
    version: Mapped[str] = mapped_column(String(16))
    title: Mapped[str] = mapped_column(String(64))
    consent_type: Mapped[str] = mapped_column(String(16))
    content: Mapped[str] = mapped_column(MediumText)
    content_hash: Mapped[str] = mapped_column(String(64))
    is_current: Mapped[int] = mapped_column(TinyFlag, default=0)
    # 生成列，只为上面那个唯一键服务。CASE WHEN 而非 MySQL 专有的 IF()，SQLite 上同样能建。
    current_code: Mapped[str | None] = mapped_column(
        String(32),
        Computed("CASE WHEN is_current = 1 THEN code END", persisted=True),
    )
    require_reconsent: Mapped[int] = mapped_column(TinyFlag, default=0)
    update_desc: Mapped[str | None] = mapped_column(String(255))
    published_at: Mapped[datetime | None] = mapped_column(UtcDateTime)
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
    updated_at: Mapped[datetime] = mapped_column(UtcDateTime)


class UserAuthorizationLog(Base):
    """只 INSERT，永不 UPDATE。撤回是再插一条 action=revoke。

    当前状态 = 同 user_id + agreement_code 下 id 最大的那条。不加 is_latest 冗余列：
    按索引取一行的成本比维护置 0 事务更低，这张表也因此保持纯追加。
    """

    __tablename__ = "user_authorization_log"
    __table_args__ = (
        Index("idx_ual_user_code_id", "user_id", "agreement_code", "id"),
        Index("idx_ual_audit", "agreement_code", "created_at"),
    )

    id: Mapped[int] = mapped_column(BigIntPk, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigIntPk, ForeignKey("user.id", name="fk_ual_user"))
    # 不外键到 agreement：协议行可归档，授权记录必须比协议活得更久
    agreement_code: Mapped[str] = mapped_column(String(32))
    agreement_version: Mapped[str] = mapped_column(String(16))
    action: Mapped[str] = mapped_column(String(16))
    ip_address: Mapped[str | None] = mapped_column(String(45))
    device_info: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(UtcDateTime)
