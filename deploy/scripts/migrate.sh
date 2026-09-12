#!/usr/bin/env bash
# 单独执行数据库迁移（不发版时的补丁场景）。
# 用法：bash deploy/scripts/migrate.sh [目标版本，默认 head]
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
ENV_FILE="$ROOT/deploy/env/.env.prod"
set -a && source "$ENV_FILE" && set +a

TARGET="${1:-head}"
REMOTE_COMPOSE="$DEPLOY_PATH/compose/docker-compose.prod.yml"

echo "==> 迁移前备份"
ssh "$DEPLOY_HOST" "bash -s" < "$ROOT/deploy/scripts/backup_db.sh"

echo "==> alembic upgrade $TARGET"
ssh "$DEPLOY_HOST" "cd $DEPLOY_PATH && docker compose -f $REMOTE_COMPOSE run --rm backend alembic upgrade $TARGET"
ssh "$DEPLOY_HOST" "cd $DEPLOY_PATH && docker compose -f $REMOTE_COMPOSE run --rm backend alembic current"
