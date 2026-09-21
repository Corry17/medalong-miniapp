"""结构化日志：标准输出 + 本机磁盘文件。

日志以 JSON 行写入 `settings.log_dir`，按天切分、保留 `settings.log_retention_days` 天，
运维直接在服务器上 `tail` / `grep`，暂不依赖外部日志服务。将来接 CLS / ELK 时
只需在 `setup_logging` 里多挂一个 handler，业务代码不用改。

两个约定：
- 请求级字段（request_id、user_id、openid）用 contextvars 绑定，之后这次请求里的
  每条日志都会自动带上，service 层不需要把 user_id 一路传下去。
- 敏感字段（openid、手机号、身份证、token）一律经 `mask` / `redact` 后再写；
  见 docs/deployment.md 的上线检查项「日志中无手机号、身份证、openid 明文」。
"""

from __future__ import annotations

import logging
import logging.handlers
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

import structlog
from structlog.contextvars import bind_contextvars, clear_contextvars
from structlog.typing import EventDict, Processor, WrappedLogger

from app.core.config import settings

# 键名里出现这些片段就脱敏。用「包含」而不是全等，省得为 user_phone / phone_number 各写一条。
# 刻意不含 code：微信登录 code 是 5 分钟一次性凭证，而协议 code 和信封里的业务 code
# 是排查时最需要看清的东西，脱敏它们等于把 access 日志写废。
_SENSITIVE_KEY_PARTS = (
    "openid",
    "unionid",
    "session_key",
    "token",
    "secret",
    "password",
    "passwd",
    "authorization",
    "credential",
    "phone",
    "mobile",
    "id_card",
    "idcard",
    "id_number",
    "signature",
)

# 单个字符串、单个容器的记录上限。病历文本、消息列表可以很大，日志不是备份。
_MAX_VALUE_CHARS = 120
_MAX_CONTAINER_ITEMS = 20
_MAX_DEPTH = 4


def mask(value: object) -> str:
    """留首尾各 2 位。够人工核对两条日志是不是同一个标识，又拼不回原值。"""
    text = str(value)
    if len(text) <= 6:
        return "***"
    return f"{text[:2]}***{text[-2:]}"


def redact(value: Any, *, _depth: int = 0) -> Any:
    """按键名脱敏并限制体积，返回可直接 JSON 序列化的结构。"""
    if _depth > _MAX_DEPTH:
        return "…"
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for index, (raw_key, raw_value) in enumerate(value.items()):
            if index >= _MAX_CONTAINER_ITEMS:
                out["…"] = f"还有 {len(value) - _MAX_CONTAINER_ITEMS} 个字段"
                break
            key = str(raw_key)
            if raw_value is not None and _is_sensitive(key):
                out[key] = mask(raw_value)
            else:
                out[key] = redact(raw_value, _depth=_depth + 1)
        return out
    if isinstance(value, list | tuple):
        items: list[Any] = [
            redact(item, _depth=_depth + 1) for item in list(value)[:_MAX_CONTAINER_ITEMS]
        ]
        if len(value) > _MAX_CONTAINER_ITEMS:
            items.append(f"还有 {len(value) - _MAX_CONTAINER_ITEMS} 项")
        return items
    if isinstance(value, str) and len(value) > _MAX_VALUE_CHARS:
        return f"{value[:_MAX_VALUE_CHARS]}…（共 {len(value)} 字）"
    return value


def _is_sensitive(key: str) -> bool:
    lowered = key.lower()
    return any(part in lowered for part in _SENSITIVE_KEY_PARTS)


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    return structlog.stdlib.get_logger(name)


def bind_log_context(**fields: Any) -> None:
    """把字段绑到当前请求的日志上下文。middleware 与 deps 在这里写 request_id / user_id。"""
    bind_contextvars(**fields)


def clear_log_context() -> None:
    clear_contextvars()


def _add_timestamp(_logger: WrappedLogger, _name: str, event_dict: EventDict) -> EventDict:
    """本地时区带偏移的 ISO 时间。

    容器 TZ=Asia/Shanghai，运维看日志时间不用换算；带上 +08:00 则机器解析也不会歧义。
    """
    event_dict["ts"] = datetime.now().astimezone().isoformat(timespec="milliseconds")
    return event_dict


def _instance_token() -> str:
    """多副本各写一份文件用的后缀，见 settings.log_instance 的说明。"""
    raw = settings.log_instance or (
        os.getenv("HOSTNAME", "") if settings.app_env != "local" else ""
    )
    return re.sub(r"[^0-9A-Za-z_-]", "-", raw).strip("-")[:24]


def _file_handler(
    directory: Path, filename: str, level: int, formatter: logging.Formatter
) -> logging.Handler:
    handler = logging.handlers.TimedRotatingFileHandler(
        directory / filename,
        when="midnight",
        backupCount=settings.log_retention_days,
        encoding="utf-8",
        delay=True,
    )
    handler.suffix = "%Y-%m-%d"
    handler.setLevel(level)
    handler.setFormatter(formatter)
    return handler


def setup_logging(log_dir: str | Path | None = None, level: str | None = None) -> Path | None:
    """装配日志。由 `create_app()` 调用，重复调用会重建 handler（测试里换目录用）。

    返回实际写入的目录；`log_to_file=false` 时返回 None。
    """
    shared_processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        _add_timestamp,
        structlog.processors.StackInfoRenderer(),
    ]

    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        # 不缓存：setup_logging 重跑（测试、改级别）后已经拿到的 logger 也跟着生效
        cache_logger_on_first_use=False,
    )

    json_formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=shared_processors,
        processors=[
            # traceback 进 exception 字段，整条日志仍是一行 JSON，不会被切成几十行
            structlog.processors.format_exc_info,
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            structlog.processors.JSONRenderer(ensure_ascii=False, default=str),
        ],
    )
    json_console = (
        settings.log_json_console
        if settings.log_json_console is not None
        else settings.app_env != "local"
    )
    console_formatter = (
        json_formatter
        if json_console
        else structlog.stdlib.ProcessorFormatter(
            foreign_pre_chain=shared_processors,
            processors=[
                structlog.stdlib.ProcessorFormatter.remove_processors_meta,
                structlog.dev.ConsoleRenderer(colors=sys.stdout.isatty()),
            ],
        )
    )

    resolved_level = logging.getLevelNamesMapping().get(
        (level or settings.log_level).upper(), logging.INFO
    )
    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(console_formatter)

    root = logging.getLogger()
    for existing in list(root.handlers):
        root.removeHandler(existing)
        if isinstance(existing, logging.FileHandler):
            existing.close()
    root.addHandler(console)
    root.setLevel(resolved_level)

    directory: Path | None = None
    if settings.log_to_file:
        directory = Path(log_dir or settings.log_dir).expanduser()
        directory.mkdir(parents=True, exist_ok=True)
        token = _instance_token()
        suffix = f".{token}" if token else ""
        # app 是全量，error 只收 WARNING 以上：出事时先看 error，那里不会被 access 记录冲掉
        for filename, file_level in (
            (f"app{suffix}.log", resolved_level),
            (f"error{suffix}.log", logging.WARNING),
        ):
            root.addHandler(_file_handler(directory, filename, file_level, json_formatter))

    # 访问日志由 RequestLogMiddleware 统一出（带 user_id 与参数），uvicorn 那份是重复的
    logging.getLogger("uvicorn.access").disabled = True
    # uvicorn 自带 handler 是纯文本，清掉让它们改走 root，格式与我们的一致
    for name in ("uvicorn", "uvicorn.error", "gunicorn.error"):
        unified = logging.getLogger(name)
        unified.handlers.clear()
        unified.propagate = True
    # httpx 在 INFO 上会给每次出站请求（AI 供应商、微信接口）记一行明文 URL，压到 WARNING
    for name in ("httpx", "httpcore"):
        logging.getLogger(name).setLevel(logging.WARNING)

    return directory
