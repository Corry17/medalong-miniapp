#!/usr/bin/env bash
# 把编排 / Nginx / 运维脚本同步到服务器（不含镜像、不含 .env）。
# 用法：bash deploy/scripts/sync_config.sh <test|prod>
# 首次上线或改了 compose/nginx/scripts 后跑一次；之后日常发版由 CNB 只更新镜像。
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
# shellcheck source=_common.sh
source "$ROOT/deploy/scripts/_common.sh"
load_deploy_env "${1:-}"

echo "==> 同步编排到 $DEPLOY_HOST:$DEPLOY_PATH"
ssh "$DEPLOY_HOST" "mkdir -p $DEPLOY_PATH/{compose,nginx,env,scripts} && chmod 700 $DEPLOY_PATH/env"
scp "$COMPOSE_SRC" "$DEPLOY_HOST:$REMOTE_COMPOSE"
scp "$NGINX_SRC" "$DEPLOY_HOST:$REMOTE_NGINX"
scp "$ROOT/deploy/scripts/remote_up.sh" "$DEPLOY_HOST:$DEPLOY_PATH/scripts/remote_up.sh"
scp "$ROOT/deploy/scripts/backup_db.sh" "$DEPLOY_HOST:$DEPLOY_PATH/scripts/backup_db.sh"
ssh "$DEPLOY_HOST" "chmod 700 $DEPLOY_PATH/scripts/remote_up.sh $DEPLOY_PATH/scripts/backup_db.sh"
echo "==> 已同步。若尚未上传环境文件：scp deploy/env/.env.$APP_DEPLOY_ENV $DEPLOY_HOST:$REMOTE_ENV"
