#!/usr/bin/env bash
# 发布：构建镜像 → 推送 → 远端拉取 → 迁移 → 滚动重启。
# 用法：bash deploy/scripts/deploy.sh [镜像 tag，默认用 git 短 sha]
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
ENV_FILE="$ROOT/deploy/env/.env.prod"
[[ -f "$ENV_FILE" ]] || { echo "缺少 $ENV_FILE，请先从 .env.prod.example 复制"; exit 1; }
set -a && source "$ENV_FILE" && set +a

IMAGE_TAG="${1:-$(git -C "$ROOT" rev-parse --short HEAD)}"
IMAGE="$IMAGE_REGISTRY/medalong-backend:$IMAGE_TAG"
REMOTE_COMPOSE="$DEPLOY_PATH/compose/docker-compose.prod.yml"

echo "==> 构建镜像 $IMAGE"
docker build --platform linux/amd64 --target prod -t "$IMAGE" "$ROOT/backend"
docker push "$IMAGE"

echo "==> 同步编排文件"
scp "$ROOT/deploy/compose/docker-compose.prod.yml" "$DEPLOY_HOST:$REMOTE_COMPOSE"
scp "$ROOT/deploy/nginx/medalong.conf" "$DEPLOY_HOST:$DEPLOY_PATH/nginx/medalong.conf"

echo "==> 备份数据库后执行迁移"
ssh "$DEPLOY_HOST" "bash -s" < "$ROOT/deploy/scripts/backup_db.sh"
ssh "$DEPLOY_HOST" "cd $DEPLOY_PATH && IMAGE_TAG=$IMAGE_TAG docker compose -f $REMOTE_COMPOSE run --rm backend alembic upgrade head"

echo "==> 滚动重启"
ssh "$DEPLOY_HOST" "cd $DEPLOY_PATH && IMAGE_TAG=$IMAGE_TAG docker compose -f $REMOTE_COMPOSE up -d --remove-orphans"

echo "==> 健康检查"
ssh "$DEPLOY_HOST" "curl -fsS http://127.0.0.1/health" && echo "发布成功：$IMAGE_TAG"
