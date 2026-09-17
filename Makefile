.DEFAULT_GOAL := help
SHELL := /bin/bash
COMPOSE := docker compose
BACKEND_DIR := backend
FRONTEND_DIR := frontend
# 后端命令统一走 venv，避免误用全局 Python
VENV := .venv/bin

.PHONY: help
help: ## 显示可用命令
	@grep -hE '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

# ---------- 本地依赖 ----------
.PHONY: dev-up dev-down dev-logs
dev-up: ## 启动本地依赖（mysql/redis/minio）
	$(COMPOSE) up -d mysql redis minio

dev-down: ## 停止并清理本地依赖
	$(COMPOSE) down

dev-logs: ## 查看依赖日志
	$(COMPOSE) logs -f --tail=100

# ---------- 后端 ----------
.PHONY: install backend migrate migration seed test lint fmt
install: ## 创建 venv 并安装后端依赖
	cd $(BACKEND_DIR) && python3 -m venv .venv && $(VENV)/pip install -e ".[dev]"

backend: ## 启动 FastAPI 开发服务
	cd $(BACKEND_DIR) && $(VENV)/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

migrate: ## 执行数据库迁移到最新版本
	cd $(BACKEND_DIR) && $(VENV)/alembic upgrade head

migration: ## 生成迁移，用法：make migration m="add xxx"
	cd $(BACKEND_DIR) && $(VENV)/alembic revision --autogenerate -m "$(m)"

seed: ## 导入基础字典与演示数据
	cd $(BACKEND_DIR) && $(VENV)/python -m app.scripts.seed

test: ## 运行后端测试
	cd $(BACKEND_DIR) && $(VENV)/pytest -q

lint: ## 后端静态检查（格式 + 规则 + 类型）
	cd $(BACKEND_DIR) && $(VENV)/ruff format --check app tests \
		&& $(VENV)/ruff check app tests \
		&& $(VENV)/mypy app

fmt: ## 格式化后端代码
	cd $(BACKEND_DIR) && $(VENV)/ruff format app tests && $(VENV)/ruff check --fix app tests

# ---------- 前端 ----------
.PHONY: frontend frontend-install frontend-build frontend-check
frontend-install: ## 安装前端依赖
	cd $(FRONTEND_DIR) && npm install

frontend: ## 编译并监听微信小程序（产物 dist/dev/mp-weixin）
	cd $(FRONTEND_DIR) && npm run dev:mp-weixin

frontend-build: ## 构建微信小程序生产包（产物 dist/build/mp-weixin）
	cd $(FRONTEND_DIR) && npm run build:mp-weixin

frontend-check: ## 前端类型检查
	cd $(FRONTEND_DIR) && npm run type-check

# ---------- 一键校验 ----------
.PHONY: check
check: lint test frontend-check frontend-build ## 提交前跑一遍：后端检查+测试、前端类型检查+构建

# ---------- 部署 ----------
.PHONY: deploy
deploy: ## 紧急发布（同步编排后服务器 pull），用法：make deploy env=test|prod
	@[[ "$(env)" == "test" || "$(env)" == "prod" ]] || { echo "用法: make deploy env=test|prod"; exit 1; }
	bash deploy/scripts/deploy.sh $(env)
