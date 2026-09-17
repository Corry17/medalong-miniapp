#!/usr/bin/env bash
# 回滚到制品库里已有的镜像 tag（会重新 pull）。
# 用法：bash deploy/scripts/rollback.sh <test|prod> <镜像 tag> [--db-downgrade <alembic 版本>]
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
# shellcheck source=_common.sh
source "$ROOT/deploy/scripts/_common.sh"
load_deploy_env "${1:-}"

IMAGE_TAG="${2:?必须指定要回滚到的镜像 tag}"

if [[ "${3:-}" == "--db-downgrade" ]]; then
    REVISION="${4:?--db-downgrade 需要指定 alembic 版本}"
    echo "==> 数据库降级到 $REVISION（务必确认该迁移可逆）"
    remote_compose run --rm backend alembic downgrade "$REVISION"
fi

echo "==> 从制品库拉取并切回 ${IMAGE_REGISTRY}:$IMAGE_TAG（$APP_DEPLOY_ENV）"
ssh "$DEPLOY_HOST" "SKIP_MIGRATE=1 IMAGE_TAG=$IMAGE_TAG bash $DEPLOY_PATH/scripts/remote_up.sh"
