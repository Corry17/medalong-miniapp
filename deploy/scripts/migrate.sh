#!/usr/bin/env bash
# 单独执行数据库迁移（不发版时的补丁场景）。
# 用法：bash deploy/scripts/migrate.sh <test|prod> [目标版本，默认 head]
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
# shellcheck source=_common.sh
source "$ROOT/deploy/scripts/_common.sh"
load_deploy_env "${1:-}"

TARGET="${2:-head}"

echo "==> 迁移前备份（$APP_DEPLOY_ENV）"
ssh "$DEPLOY_HOST" "set -a && source $REMOTE_ENV && set +a && bash -s" < "$ROOT/deploy/scripts/backup_db.sh"

echo "==> alembic upgrade $TARGET"
remote_compose run --rm backend alembic upgrade "$TARGET"
remote_compose run --rm backend alembic current
