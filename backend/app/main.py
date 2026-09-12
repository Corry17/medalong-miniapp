"""应用入口。

目前只装配了连通性自测接口；后续中间件（请求 ID、访问日志、限流）、
异常处理器与 lifespan（Redis / AI 供应商初始化）在这里接入。
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router

API_PREFIX = "/api/v1"


def create_app() -> FastAPI:
    app = FastAPI(title="安诊同行 API", version="0.1.0", docs_url="/docs")

    # 小程序请求不走 CORS，这里放开主要是为 H5 调试；上线前收敛到域名白名单
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix=API_PREFIX)

    @app.get("/health", tags=["health"], summary="存活探针")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
