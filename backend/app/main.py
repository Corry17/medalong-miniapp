"""应用入口。

已装配请求 ID + 访问日志中间件、异常处理器与连通性自测接口；
后续限流与 lifespan 里的 Redis / AI 供应商初始化在这里接入。
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import settings
from app.core.errors import register_exception_handlers
from app.core.logging import get_logger, setup_logging
from app.core.middleware import RequestLogMiddleware
from app.db.session import engine, ping_db

API_PREFIX = "/api/v1"

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    logger.info("app_started", env=settings.app_env, log_dir=app.state.log_dir)
    yield
    logger.info("app_stopping")
    await engine.dispose()


def create_app() -> FastAPI:
    # 建 app 之前先接日志，这样 uvicorn 与依赖库的启动日志也落到同一份文件里
    log_dir = setup_logging()

    app = FastAPI(title="安诊同行 API", version="0.1.0", docs_url="/docs", lifespan=lifespan)
    app.state.log_dir = str(log_dir) if log_dir else None

    # 小程序请求不走 CORS，这里放开主要是为 H5 调试；上线前收敛到域名白名单
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    # 加在 CORS 之后即包在 CORS 里层：浏览器预检（OPTIONS）被 CORS 直接挡掉，不进 access 日志
    app.add_middleware(
        RequestLogMiddleware,
        max_body_bytes=settings.log_body_max_bytes,
        log_body=settings.log_request_body,
    )

    register_exception_handlers(app)
    app.include_router(api_router, prefix=API_PREFIX)

    @app.get("/health", tags=["health"], summary="存活探针")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/ready", tags=["health"], summary="就绪探针（含数据库）")
    async def ready() -> JSONResponse:
        try:
            await ping_db()
        except Exception:
            return JSONResponse({"status": "unready", "database": "error"}, status_code=503)
        return JSONResponse({"status": "ok", "database": "ok"})

    return app


app = create_app()
