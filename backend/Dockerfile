# 多阶段构建：dev 供本地容器调试，prod 用于发布。
FROM python:3.11-slim AS base
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    TZ=Asia/Shanghai
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl default-mysql-client tzdata \
    && rm -rf /var/lib/apt/lists/*

# ---------- 依赖层：单独 COPY 依赖清单，利用缓存 ----------
FROM base AS deps
COPY pyproject.toml ./
RUN pip install --upgrade pip && pip install ".[dev]"

# ---------- 开发镜像：代码用 volume 挂载，带热重载 ----------
FROM deps AS dev
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# ---------- 生产镜像 ----------
FROM base AS prod
# PORT 由平台注入（微信云托管在服务设置里配置监听端口）；本地与 compose 默认 8000。
# WEB_CONCURRENCY 默认 1：横向扩容交给平台的实例数，进程内状态更容易推理。
ENV PORT=8000 WEB_CONCURRENCY=1
COPY --from=deps /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=deps /usr/local/bin /usr/local/bin
COPY . .
# /app/logs 是 LOG_DIR 的默认位置，compose 把它挂到宿主机盘；uid 必须与宿主机目录属主一致
RUN useradd -m -u 10001 appuser && mkdir -p /app/logs && chown -R appuser:appuser /app
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s --retries=5 \
    CMD curl -fsS "http://127.0.0.1:${PORT}/health" || exit 1
# proxy-headers 让 uvicorn 采信网关传来的协议与客户端 IP（云托管/Nginx 都在前面做了 TLS 卸载）
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT} \
    --workers ${WEB_CONCURRENCY} --proxy-headers --forwarded-allow-ips='*' \
    --timeout-keep-alive 75"]
