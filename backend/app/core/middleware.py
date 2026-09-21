"""请求中间件：给每个接口调用出一条 access 记录。

每条记录包含调用方（user_id / 脱敏 openid / IP）、关键参数（路径参数、查询串、请求体）、
结果（HTTP 状态 + 信封里的业务 code）与耗时。字段与脱敏规则见 app/core/logging.py。
"""

from __future__ import annotations

import json
import logging
import re
import time
from collections.abc import Collection
from urllib.parse import parse_qsl
from uuid import uuid4

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.logging import bind_log_context, clear_log_context, get_logger, mask, redact

logger = get_logger("app.access")

# 探针与文档页不记：云托管每 15 秒探一次 /health，记了等于把真实调用埋掉
DEFAULT_SKIP_PATHS = frozenset(
    {"/health", "/ready", "/docs", "/redoc", "/openapi.json", "/favicon.ico"}
)

# 只有这些方法会带 body
_BODY_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})
# 响应只窥探开头一段：信封的 code 是第一个字段，够取业务结果，又不把大响应搬进内存
_MAX_RESPONSE_PEEK_BYTES = 4096
_ENVELOPE_CODE = re.compile(rb'"code"\s*:\s*(-?\d+)')


class RequestLogMiddleware:
    """裸 ASGI 中间件，不用 BaseHTTPMiddleware。

    两个原因：一是请求体要顺着下游的读取顺带截取，BaseHTTPMiddleware 里提前
    `await request.body()` 会把流吃掉，还得再塞回去；二是它另起任务跑下游，
    路由依赖里用 contextvars 绑的 user_id 就传不回中间件了。
    WebSocket（/spike/ws/*）直接透传。
    """

    def __init__(
        self,
        app: ASGIApp,
        *,
        skip_paths: Collection[str] = DEFAULT_SKIP_PATHS,
        max_body_bytes: int = 2048,
        log_body: bool = True,
    ) -> None:
        self.app = app
        self.skip_paths = frozenset(skip_paths)
        self.max_body_bytes = max_body_bytes
        self.log_body = log_body

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope.get("path") in self.skip_paths:
            await self.app(scope, receive, send)
            return

        request_id = _header(scope, "x-request-id") or uuid4().hex[:16]
        clear_log_context()
        bind_log_context(request_id=request_id)

        body = bytearray()
        body_bytes_seen = 0
        capture_body = self.log_body and scope.get("method") in _BODY_METHODS

        async def receive_logging() -> Message:
            nonlocal body_bytes_seen
            message = await receive()
            if capture_body and message["type"] == "http.request":
                chunk: bytes = message.get("body", b"")
                body_bytes_seen += len(chunk)
                room = self.max_body_bytes - len(body)
                if room > 0:
                    body.extend(chunk[:room])
            return message

        status = 0
        peek = bytearray()
        peek_json = False
        response_bytes = 0

        async def send_logging(message: Message) -> None:
            nonlocal status, peek_json, response_bytes
            if message["type"] == "http.response.start":
                status = message["status"]
                headers = MutableHeaders(raw=message["headers"])
                # 回给前端：报错截图里带上它就能直接定位到这一条日志
                headers["X-Request-Id"] = request_id
                peek_json = headers.get("content-type", "").startswith("application/json")
            elif message["type"] == "http.response.body" and peek_json:
                chunk = message.get("body", b"")
                response_bytes += len(chunk)
                if len(peek) < _MAX_RESPONSE_PEEK_BYTES:
                    peek.extend(chunk[: _MAX_RESPONSE_PEEK_BYTES - len(peek)])
            await send(message)

        started = time.perf_counter()
        try:
            try:
                await self.app(scope, receive_logging, send_logging)
            except Exception:
                # 这里只负责把请求上下文记全，异常继续往上抛给 Starlette 转 500
                logger.exception(
                    "api_exception",
                    **_request_fields(scope, bytes(body), body_bytes_seen, self.max_body_bytes),
                    # 响应还没开始发时状态由上层的 ServerErrorMiddleware 定，就是 500；
                    # 写死一个值是为了让「status >= 500」这一条过滤同时捞到异常记录
                    status=status or 500,
                    duration_ms=_elapsed_ms(started),
                )
                raise
            code = _business_code(bytes(peek), truncated=response_bytes > len(peek))
            logger.log(
                _level_for(status, code),
                "api_request",
                **_request_fields(scope, bytes(body), body_bytes_seen, self.max_body_bytes),
                status=status,
                code=code,
                duration_ms=_elapsed_ms(started),
            )
        finally:
            # 连接复用时不能让下一个请求继承上一个的 user_id
            clear_log_context()


def _elapsed_ms(started: float) -> float:
    return round((time.perf_counter() - started) * 1000, 1)


def _level_for(status: int, business_code: int | None) -> int:
    if status >= 500:
        return logging.ERROR
    if status >= 400 or (business_code is not None and business_code != 0):
        return logging.WARNING
    return logging.INFO


def _header(scope: Scope, name: str) -> str | None:
    target = name.encode()
    for key, value in scope.get("headers", []):
        if key == target:
            return value.decode("latin-1")
    return None


def _client_ip(scope: Scope) -> str | None:
    """与 deps.get_client_ip 同一套规则：只信网关补的 X-Forwarded-For 最左一跳。"""
    forwarded = _header(scope, "x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()[:45]
    client = scope.get("client")
    return client[0] if client else None


def _request_fields(
    scope: Scope, body: bytes, body_bytes_seen: int, max_body_bytes: int
) -> dict[str, object]:
    fields: dict[str, object] = {
        "method": scope.get("method"),
        "path": scope.get("path"),
        "client_ip": _client_ip(scope),
    }
    # 路由模板（/agreements/{code}，不含 API 前缀）用来聚合统计，原始 path 用来定位单次调用
    route_path = getattr(scope.get("route"), "path", None)
    if route_path and route_path != scope.get("path"):
        fields["route"] = route_path

    if scope.get("path_params"):
        fields["path_params"] = redact(scope["path_params"])
    query_string = scope.get("query_string", b"").decode("latin-1")
    if query_string:
        fields["query"] = redact(dict(parse_qsl(query_string, keep_blank_values=True)))

    user_agent = _header(scope, "user-agent")
    if user_agent:
        fields["user_agent"] = user_agent[:120]

    # user_id 由 deps.get_current_user_id 绑进日志上下文；这里补一个脱敏 openid，
    # 让「账号不存在」「参数校验失败」这类还没换到 user_id 的调用也追得到人
    openid = _header(scope, "x-wx-openid")
    if openid:
        fields["openid"] = mask(openid)

    if body_bytes_seen:
        fields["body"] = _decode_body(body, body_bytes_seen, max_body_bytes)
    return fields


def _decode_body(body: bytes, body_bytes_seen: int, max_body_bytes: int) -> object:
    if body_bytes_seen > max_body_bytes:
        return f"（请求体 {body_bytes_seen} 字节，超过 {max_body_bytes} 上限未记录）"
    try:
        return redact(json.loads(body))
    except (ValueError, UnicodeDecodeError):
        # 表单与文件上传不落盘：录音分片、报告图片进日志毫无意义
        return f"（非 JSON 请求体 {body_bytes_seen} 字节）"


def _business_code(payload: bytes, *, truncated: bool) -> int | None:
    """从统一信封里取业务 code。业务失败也返回 HTTP 200，只看 status 会满屏成功。"""
    if not payload:
        return None
    if not truncated:
        try:
            parsed = json.loads(payload)
        except (ValueError, UnicodeDecodeError):
            return None
        if isinstance(parsed, dict) and isinstance(parsed.get("code"), int):
            return parsed["code"]
        return None
    # 被截断时只认信封第一个字段；data 里的 code 排在它后面，不会先匹配到
    matched = _ENVELOPE_CODE.search(payload)
    return int(matched.group(1)) if matched else None
