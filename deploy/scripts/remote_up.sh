#!/usr/bin/env bash
# 在轻量服务器上执行：登录制品库 → pull → 备份 → 迁移 → compose up。
# 由 CNB tcloud-cmd / 本机 deploy.sh 调用。IMAGE_TAG 可通过环境变量覆盖。
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [[ -f "$ROOT/env/.env.test" && -f "$ROOT/env/.env.prod" ]]; then
    echo "同一 DEPLOY_PATH 下同时存在 .env.test 与 .env.prod，请拆开目录" >&2
    exit 1
fi
if [[ -f "$ROOT/env/.env.test" ]]; then
    ENV_FILE="$ROOT/env/.env.test"
    COMPOSE="$ROOT/compose/docker-compose.test.yml"
elif [[ -f "$ROOT/env/.env.prod" ]]; then
    ENV_FILE="$ROOT/env/.env.prod"
    COMPOSE="$ROOT/compose/docker-compose.prod.yml"
else
    echo "缺少 $ROOT/env/.env.test 或 .env.prod" >&2
    exit 1
fi
[[ -f "$COMPOSE" ]] || { echo "缺少 $COMPOSE，请先在本机跑 deploy/scripts/sync_config.sh" >&2; exit 1; }

# 老机器是在加日志挂载之前 bootstrap 的，这里补一次；uid 要与镜像里的 appuser 对上
mkdir -p "$ROOT/logs"
chown 10001:10001 "$ROOT/logs" 2>/dev/null || true

REQUESTED_TAG="${IMAGE_TAG:-}"
set -a
# shellcheck disable=SC1090
source "$ENV_FILE"
set +a
IMAGE_TAG="${REQUESTED_TAG:-${IMAGE_TAG:-latest}}"
: "${IMAGE_REGISTRY:?IMAGE_REGISTRY 未在 $ENV_FILE 中设置}"

REGISTRY_HOST="${IMAGE_REGISTRY%%/*}"
if [[ -n "${REGISTRY_USER:-}" && -n "${REGISTRY_PASSWORD:-}" ]]; then
    echo "==> docker login $REGISTRY_HOST"
    echo "$REGISTRY_PASSWORD" | docker login -u "$REGISTRY_USER" --password-stdin "$REGISTRY_HOST"
fi

export IMAGE_TAG IMAGE_REGISTRY
export NGINX_CERT_DIR
NGINX_CERT_DIR="$(bash "$ROOT/scripts/ensure_nginx_certs.sh")"
bash "$ROOT/scripts/assert_cnb_images.sh" "$COMPOSE" "$ENV_FILE"

echo "==> pull ${IMAGE_REGISTRY}:${IMAGE_TAG}"
docker compose -f "$COMPOSE" --env-file "$ENV_FILE" pull

if [[ "${SKIP_MIGRATE:-}" != "1" ]]; then
    echo "==> 备份数据库"
    bash "$ROOT/scripts/backup_db.sh"
    echo "==> alembic upgrade head"
    docker compose -f "$COMPOSE" --env-file "$ENV_FILE" run --rm backend alembic upgrade head
fi

echo "==> compose up"
up=(up -d --remove-orphans)
if docker compose up --help 2>/dev/null | grep -q -- '--pull'; then
    up=(up -d --pull never --remove-orphans)
fi
docker compose -f "$COMPOSE" --env-file "$ENV_FILE" "${up[@]}"

bash "$ROOT/scripts/wait_http.sh" http://127.0.0.1/health "$COMPOSE" "$ENV_FILE"
echo "发布成功 ${IMAGE_REGISTRY}:${IMAGE_TAG}"
