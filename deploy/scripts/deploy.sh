#!/usr/bin/env bash
# 本机紧急发布：同步编排后让服务器 pull 镜像（不在本机/服务器构建）。
# 日常发版走 CNB；改了 compose/nginx 或流水线不可用时用本脚本。
# 用法：bash deploy/scripts/deploy.sh <test|prod> [镜像 tag，默认 latest]
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
# shellcheck source=_common.sh
source "$ROOT/deploy/scripts/_common.sh"
load_deploy_env "${1:-}"

IMAGE_TAG="${2:-${IMAGE_TAG:-latest}}"
: "${IMAGE_REGISTRY:?IMAGE_REGISTRY 未在 $ENV_FILE 中设置}"

echo "==> 发布 $APP_DEPLOY_ENV → $DEPLOY_HOST:$DEPLOY_PATH  ${IMAGE_REGISTRY}:${IMAGE_TAG}"
bash "$ROOT/deploy/scripts/sync_config.sh" "$APP_DEPLOY_ENV"
ssh "$DEPLOY_HOST" "IMAGE_TAG=$IMAGE_TAG bash $DEPLOY_PATH/scripts/remote_up.sh"
