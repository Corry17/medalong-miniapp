"""种子数据导入：`make seed`（等价 `python -m app.scripts.seed`）。

目前只有协议正文。正文的唯一来源是 app/scripts/agreements/*.md，
运营后台上线前，法务改字就改这些 Markdown 文件，然后重新跑 seed。

两种用法：
    python -m app.scripts.seed              # 直连数据库写入，已存在的 (code, version) 跳过
    python -m app.scripts.seed --emit-sql   # 打印 INSERT 语句，供手工执行或落到 db/seed/

注意：这里的协议正文是产品草案，**上线前必须经法务审核**。审核后的定稿替换同名 Markdown
文件并升版本号，不要直接改已发布的库内正文（content_hash 会对不上）。
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import select, update

from app.db.session import SessionLocal
from app.models.agreement import (
    CODE_ASR_SENSITIVE,
    CODE_HUMAN_QC,
    CODE_PRIVACY_POLICY,
    CODE_RESEARCH_OPTIMIZE,
    CODE_SERVICE_ASSIST,
    CODE_USER_AGREEMENT,
    CONSENT_OPTIONAL,
    CONSENT_REQUIRED,
    Agreement,
)
from app.services.agreement_service import content_hash

CONTENT_DIR = Path(__file__).parent / "agreements"

# 截图上的更新日期，作为首版发布时间
PUBLISHED_AT = datetime(2026, 9, 11)


@dataclass(frozen=True)
class AgreementSeed:
    code: str
    version: str
    title: str
    consent_type: str
    filename: str
    update_desc: str

    @property
    def content(self) -> str:
        return (CONTENT_DIR / self.filename).read_text(encoding="utf-8")


# consent_type 只回答「不同意能不能完成注册」：
# asr_sensitive 是 optional——第 5 步可以「暂不开启，先逛逛」，
# 它的「功能必需」由诊中接口查 is_granted 把门，不靠这个字段表达。
AGREEMENTS: tuple[AgreementSeed, ...] = (
    AgreementSeed(
        code=CODE_USER_AGREEMENT,
        version="v1.0.0",
        title="用户协议",
        consent_type=CONSENT_REQUIRED,
        filename="user_agreement.md",
        update_desc="首版",
    ),
    AgreementSeed(
        code=CODE_PRIVACY_POLICY,
        version="v1.0.0",
        title="隐私政策",
        consent_type=CONSENT_REQUIRED,
        filename="privacy_policy.md",
        update_desc="首版",
    ),
    AgreementSeed(
        code=CODE_SERVICE_ASSIST,
        version="v1.0.0",
        title="服务协助 · 授权说明",
        consent_type=CONSENT_REQUIRED,
        filename="service_assist.md",
        update_desc="首版",
    ),
    AgreementSeed(
        code=CODE_HUMAN_QC,
        version="v1.0.0",
        title="人工质检与陪跑 · 授权说明",
        consent_type=CONSENT_OPTIONAL,
        filename="human_qc.md",
        update_desc="首版",
    ),
    AgreementSeed(
        code=CODE_RESEARCH_OPTIMIZE,
        version="v1.0.0",
        title="研究与模型优化 · 授权说明",
        consent_type=CONSENT_OPTIONAL,
        filename="research_optimize.md",
        update_desc="首版",
    ),
    AgreementSeed(
        code=CODE_ASR_SENSITIVE,
        version="v1.0.0",
        title="语音转写与敏感信息授权书",
        consent_type=CONSENT_OPTIONAL,
        filename="asr_sensitive.md",
        update_desc="首版",
    ),
)


async def seed_agreements() -> None:
    """写入协议。已存在的 (code, version) 跳过，不覆盖正文。

    要发新版就在 AGREEMENTS 里升 version：先把同 code 的旧行 is_current 置 0，
    再插新行，两步必须在同一事务里——数据库上有 uk_agreement_current_code 兜底，
    顺序错了会直接报唯一键冲突而不是静默出现两个生效版本。
    """
    async with SessionLocal() as session:
        for seed in AGREEMENTS:
            exists = await session.scalar(
                select(Agreement.id).where(
                    Agreement.code == seed.code, Agreement.version == seed.version
                )
            )
            if exists:
                print(f"跳过 {seed.code} {seed.version}（已存在）")
                continue

            await session.execute(
                update(Agreement).where(Agreement.code == seed.code).values(is_current=0)
            )
            now = datetime.now(UTC).replace(tzinfo=None)  # 库里存 naive UTC
            session.add(
                Agreement(
                    code=seed.code,
                    version=seed.version,
                    title=seed.title,
                    consent_type=seed.consent_type,
                    content=seed.content,
                    content_hash=content_hash(seed.content),
                    is_current=1,
                    require_reconsent=0,
                    update_desc=seed.update_desc,
                    published_at=PUBLISHED_AT,
                    created_at=now,
                    updated_at=now,
                )
            )
            await session.commit()
            print(f"写入 {seed.code} {seed.version}")


def _sql_quote(value: str) -> str:
    """MySQL 字符串字面量转义。反斜杠也要翻倍，否则 Markdown 里的转义符会被吃掉。"""
    return "'" + value.replace("\\", "\\\\").replace("'", "''") + "'"


def emit_sql(*, transactional: bool = True) -> str:
    """生成可直接执行的 INSERT，给还没有运营后台的阶段手工插入用。

    transactional=False 去掉事务包裹，给腾讯云 DMC 这类网页执行面板用：那里的连接由面板托管，
    START TRANSACTION 开的事务不一定能活到 COMMIT，没提交就整批丢失。让每条语句各自自动提交，
    代价是中途失败会留下部分数据（6 条互不依赖，重跑前 DELETE 一次即可）。

    这里拼的是要写进 .sql 文件的文本，不是要执行的查询，所以 ruff 的 S608 在本函数内不适用：
    取值全部来自仓库内的常量与 Markdown 文件，且都过了 _sql_quote 转义。
    """
    lines = [
        "-- 协议首版种子数据。由 `python -m app.scripts.seed --emit-sql` 生成，不要手改这个文件。",
        "-- 正文来源：backend/app/scripts/agreements/*.md；改字请改 Markdown 后重新生成。",
        "-- 正文为产品草案，上线前必须经法务审核。",
        "-- 前置：先执行 db/schema/12_agreement.sql 建表。重复执行会因唯一键报错，这是故意的。",
        "--",
        "-- 执行时必须先选库：脚本里故意没有 USE（库名各环境不同），靠客户端的当前库。",
        "--   命令行：mysql -h <地址> -P 3306 -u <用户> -p -D <库名> < db/seed/01_agreement.sql",
        "--   网页面板（腾讯云 DMC 等）：先在顶部把当前库切到目标库，再粘贴全文执行。",
        "-- 没选库的话，后面每条都报 ERROR 1046 (No database selected)，表里一行都不会有——",
        "-- 看起来就像「脚本跑完了但查不到数据」。别用 --force 绕过报错，那只会把问题藏起来。",
    ]
    if transactional:
        lines += [
            "--",
            "-- 网页面板里如果这份脚本整批不生效，改用 `--emit-sql --no-transaction` 重新生成：",
            "-- 面板托管连接，START TRANSACTION 开的事务不一定能活到下面的 COMMIT。",
            "",
            "START TRANSACTION;",
            "",
        ]
    else:
        lines += [
            "--",
            "-- 本版不含事务包裹，每条语句各自自动提交，供网页执行面板使用。",
            "-- 中途失败会留下部分数据，重跑前先 DELETE FROM `agreement`。",
            "",
        ]
    for seed in AGREEMENTS:
        content = seed.content
        lines.append(f"-- {seed.title}（{seed.code} {seed.version}，{seed.consent_type}）")
        lines.append(
            "UPDATE `agreement` SET `is_current` = 0, `updated_at` = UTC_TIMESTAMP(3) "  # noqa: S608
            f"WHERE `code` = {_sql_quote(seed.code)};"
        )
        lines.append(
            "INSERT INTO `agreement`\n"
            "  (`code`, `version`, `title`, `consent_type`, `content`, `content_hash`,\n"
            "   `is_current`, `require_reconsent`, `update_desc`, `published_at`,"
            " `created_at`, `updated_at`)\n"
            "VALUES (\n"
            f"  {_sql_quote(seed.code)},\n"
            f"  {_sql_quote(seed.version)},\n"
            f"  {_sql_quote(seed.title)},\n"
            f"  {_sql_quote(seed.consent_type)},\n"
            f"  {_sql_quote(content)},\n"
            f"  {_sql_quote(content_hash(content))},\n"
            "  1, 0,\n"
            f"  {_sql_quote(seed.update_desc)},\n"
            f"  '{PUBLISHED_AT:%Y-%m-%d %H:%M:%S}.000', UTC_TIMESTAMP(3), UTC_TIMESTAMP(3)\n"
            ");"
        )
        lines.append("")
    if transactional:
        lines.append("COMMIT;")
        return "\n".join(lines) + "\n"
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="导入种子数据")
    parser.add_argument(
        "--emit-sql",
        action="store_true",
        help="只打印 INSERT 语句到标准输出，不连数据库",
    )
    parser.add_argument(
        "--no-transaction",
        action="store_true",
        help="配合 --emit-sql：去掉事务包裹，供腾讯云 DMC 这类网页执行面板使用",
    )
    args = parser.parse_args()

    if args.emit_sql:
        sys.stdout.write(emit_sql(transactional=not args.no_transaction))
        return
    asyncio.run(seed_agreements())


if __name__ == "__main__":
    main()
