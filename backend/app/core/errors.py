"""业务异常与错误码。

错误码清单见 docs/api.md。约定：业务失败也返回 HTTP 200 + code != 0 的信封，
只有鉴权失败（40100）走 HTTP 401，方便前端拦截器统一跳登录。
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.logging import get_logger

logger = get_logger(__name__)

CODE_OK = 0
CODE_INVALID_PARAM = 40001
CODE_UNAUTHORIZED = 40100
CODE_REQUIRED_AGREEMENT_MISSING = 40010
CODE_AGREEMENT_VERSION_STALE = 40011
CODE_INVITATION_INVALID = 40020
CODE_NOT_FOUND = 40400


class ApiError(Exception):
    """业务异常。service 层抛，统一处理器转成信封，路由里不写 try/except。"""

    def __init__(self, code: int, message: str, http_status: int = 200) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.http_status = http_status


class UnauthorizedError(ApiError):
    def __init__(self, message: str = "未登录或登录已过期") -> None:
        super().__init__(CODE_UNAUTHORIZED, message, http_status=401)


class NotFoundError(ApiError):
    def __init__(self, message: str = "资源不存在") -> None:
        super().__init__(CODE_NOT_FOUND, message)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def _handle_api_error(_request: Request, exc: ApiError) -> JSONResponse:
        # access 记录只有 code，这里补上服务端给出的原因；request_id / user_id 由上下文自动带上
        logger.warning("api_business_error", code=exc.code, reason=exc.message)
        return JSONResponse(
            {"code": exc.code, "message": exc.message, "data": None},
            status_code=exc.http_status,
        )
