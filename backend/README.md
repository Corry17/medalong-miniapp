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
make dev-up            # 起 Postgres / Redis / MinIO
make backend           # uvicorn 热重载
make migration m="xxx" # 生成迁移
make migrate           # 执行迁移
```

## 开发约定

- 分层方向 `api → services → models`，不允许反向依赖；`api` 层不写业务分支。
- 事务边界在 `services`，路由里不出现 `session.commit()`。
- 出参一律经 `schemas`，不直接序列化 ORM 对象。
- AI 供应商只在 `app/ai/` 内出现，业务代码依赖 `app/ai/base.py` 的 Protocol。
- 敏感字段（手机号、身份证、病历文本）落库前加密，日志与接口返回统一脱敏。
- 涉及老人健康数据的读取要落审计记录，便于合规追溯。
