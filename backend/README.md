# 后端（FastAPI）

目录骨架与各模块职责见 [根 README 的「文件架构」](../README.md#文件架构)，接口设计见
[../docs/api.md](../docs/api.md)。

## 初始化

在仓库根目录：

```bash
cp backend/.env.example backend/.env
make install                 # 建 .venv 并 pip install -e ".[dev]"
```

接入数据库后再执行 `alembic init -t async migrations`。初始化之后改两处：
`sqlalchemy.url` 从 `app.core.config.settings` 读取，
`migrations/env.py` 里 `target_metadata` 指向 `app.db.base.Base.metadata`。

## 构建、检查与测试

```bash
make lint            # ruff 格式/规则 + mypy
make test            # pytest，当前 6 条
make fmt             # 只格式化
make backend         # 开发服务 http://127.0.0.1:8000/docs
```

完整前后端校验用根目录的 `make check`。流程说明见 [根 README 的「构建与测试」](../README.md#构建与测试)。

## 常用命令

```bash
make dev-up            # 起 MySQL / Redis / MinIO
make backend           # uvicorn 热重载
make migration m="xxx" # 生成迁移
make migrate           # 执行迁移
```

## 日志

装配在 `app/core/logging.py`，访问日志在 `app/core/middleware.py`。JSON 行写本机磁盘，
暂不接外部日志服务；将来接 CLS / ELK 只需在 `setup_logging` 里多挂一个 handler。

- 位置：`LOG_DIR`（本机默认 `backend/logs`，容器里 `/app/logs`，线上挂到宿主机盘）。
- 文件：`app[.实例].log` 全量、`error[.实例].log` 只收 WARNING 以上；按天切分，
  保留 `LOG_RETENTION_DAYS` 天。多副本时文件名带容器名，避免切分时抢同一个文件——
  也因此扩容要加副本数而不是 `WEB_CONCURRENCY`：同容器内多进程仍会写同一个文件。
- 控制台：local 是彩色人读格式，其他环境是 JSON（`LOG_JSON_CONSOLE` 可强制）。

每次接口调用出一条 `api_request`，业务失败（信封 `code != 0`）或 4xx 记 WARNING，
5xx 与未捕获异常记 ERROR（异常那条叫 `api_exception`，带 traceback）：

```json
{"ts":"2026-09-22T10:03:41.882+08:00","level":"info","logger":"app.access","event":"api_request",
 "request_id":"8afd6c518dba4402","user_id":1,"openid":"oT***01","method":"POST",
 "path":"/api/v1/agreements/ack","route":"/agreements/ack","client_ip":"116.1.2.3",
 "body":{"items":[{"code":"asr_sensitive","version":"v1.0.0","action":"agree"}]},
 "status":200,"code":0,"duration_ms":17.1}
```

写日志时的三条规矩：

- 调用者不用自己传。`api → deps.get_current_user_id` 已经把 `user_id`、脱敏 `openid` 绑进
  contextvars，service 层直接 `get_logger(__name__).info("事件名", 字段=值)` 就会带上
  `request_id` 与 `user_id`。
- 事件名用固定的蛇形名（`api_request`、`agreement_revoked`），可变信息放字段，
  不要拼进消息里——否则没法按事件聚合。
- 敏感字段靠键名识别后脱敏（见 `_SENSITIVE_KEY_PARTS`），新增手机号、身份证之类的字段名时
  要同步补进去；确实要记原文的走审计表（`user_authorization_log`），不写日志文件。

`request_id` 会回写到响应头 `X-Request-Id`，前端报错截图里带上它就能直接定位到那一条。
`/health`、`/ready`、`/docs` 不记：云托管每 15 秒探一次，记了会把真实调用冲掉。

## 开发约定

- 分层方向 `api → services → models`，不允许反向依赖；`api` 层不写业务分支。
- 事务边界在 `services`，路由里不出现 `session.commit()`。
- 出参一律经 `schemas`，不直接序列化 ORM 对象。
- AI 供应商只在 `app/ai/` 内出现，业务代码依赖 `app/ai/base.py` 的 Protocol。
- 敏感字段（手机号、身份证、病历文本）落库前加密，日志与接口返回统一脱敏。
- 涉及老人健康数据的读取要落审计记录，便于合规追溯。
