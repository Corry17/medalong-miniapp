"""arq worker 入口，compose 以 `arq app.workers.main.WorkerSettings` 启动。

目前只有 ping 一个占位任务：诊后摘要生成、用药提醒推送、报告 OCR 都还没实现，
投递侧（services 里的 create_pool / enqueue）也还没有，所以这里不预留任务名，
避免 worker 领到没人投递也无人消费的任务。
"""

from __future__ import annotations

from typing import Any

from arq.connections import RedisSettings

from app.core.config import settings
from app.core.logging import get_logger, setup_logging

setup_logging()

logger = get_logger(__name__)


async def ping(ctx: dict[str, Any]) -> str:
    """连通性占位任务，同时作为后续真实任务的样板。"""
    return "pong"


async def on_startup(ctx: dict[str, Any]) -> None:
    logger.info("worker_started", env=settings.app_env)


async def on_shutdown(ctx: dict[str, Any]) -> None:
    logger.info("worker_stopping")


class WorkerSettings:
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    functions = [ping]
    on_startup = on_startup
    on_shutdown = on_shutdown
