#!/usr/bin/env bash
# 回滚到指定镜像 tag。数据库迁移默认不自动降级，需要时显式传 --db-downgrade。
# 用法：bash deploy/scripts/rollback.sh <镜像 tag> [--db-downgrade <alembic 版本>]
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
ENV_FILE="$ROOT/deploy/env/.env.prod"
set -a && source "$ENV_FILE" && set +a

TAG="${1:?必须指定要回滚到的镜像 tag}"
REMOTE_COMPOSE="$DEPLOY_PATH/compose/docker-compose.prod.yml"

if [[ "${2:-}" == "--db-downgrade" ]]; then
    REVISION="${3:?--db-downgrade 需要指定 alembic 版本}"
    echo "==> 数据库降级到 $REVISION（务必确认该迁移可逆）"
    ssh "$DEPLOY_HOST" "cd $DEPLOY_PATH && docker compose -f $REMOTE_COMPOSE run --rm backend alembic downgrade $REVISION"
fi

echo "==> 切回镜像 $TAG"
ssh "$DEPLOY_HOST" "cd $DEPLOY_PATH && IMAGE_TAG=$TAG docker compose -f $REMOTE_COMPOSE up -d"
ssh "$DEPLOY_HOST" "curl -fsS http://127.0.0.1/health" && echo "回滚完成：$TAG"
