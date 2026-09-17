#!/usr/bin/env bash
# CNB SSH 到轻量机后执行。先 git reset 再跑本脚本，这样逻辑在仓库里，不受 settings 插值影响。
# 用法：IMAGE_REGISTRY=... IMAGE_TAG=... CNB_DEPLOY_TOKEN=... bash cnb_remote_deploy.sh <test|prod>
set -euo pipefail

ENV="${1:?用法: $0 <test|prod>}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
COMPOSE="$ROOT/deploy/compose/docker-compose.${ENV}.yml"
ENV_FILE="$ROOT/deploy/env/.env.${ENV}"
LIST="$ROOT/deploy/hub-images.list"

: "${CNB_DEPLOY_TOKEN:?}"
: "${IMAGE_REGISTRY:?}"
: "${IMAGE_TAG:?}"
[[ -f "$COMPOSE" ]] || { echo "缺少 $COMPOSE" >&2; exit 1; }
[[ -f "$ENV_FILE" ]] || { echo "缺少 $ENV_FILE" >&2; exit 1; }
[[ -f "$LIST" ]] || { echo "缺少 $LIST" >&2; exit 1; }

ensure_docker_china_mirror() {
    local cfg=/etc/docker/daemon.json
    if [[ -f "$cfg" ]] && grep -q 'mirror.ccs.tencentyun.com' "$cfg"; then
        return 0
    fi
    if ! sudo -n true 2>/dev/null; then
        echo "==> 无免密 sudo，跳过 Docker Hub 镜像加速（只走制品库）"
        return 0
    fi
    echo "==> 配置腾讯云 Docker Hub 镜像加速"
    sudo tee "$cfg" >/dev/null <<'JSON'
{
  "log-driver": "json-file",
  "log-opts": { "max-size": "100m", "max-file": "5" },
  "registry-mirrors": ["https://mirror.ccs.tencentyun.com"]
}
JSON
    sudo systemctl restart docker
}

ensure_docker_china_mirror

echo "${CNB_DEPLOY_TOKEN}" | docker login docker.cnb.cool -u cnb --password-stdin

pipeline_registry="$IMAGE_REGISTRY"
pipeline_tag="$IMAGE_TAG"
set -a
# shellcheck disable=SC1090
source "$ENV_FILE"
set +a
export IMAGE_REGISTRY="$pipeline_registry" IMAGE_TAG="$pipeline_tag"
export NGINX_CERT_DIR
NGINX_CERT_DIR="$(bash "$ROOT/deploy/scripts/ensure_nginx_certs.sh")"

bash "$ROOT/deploy/scripts/assert_cnb_images.sh" "$COMPOSE" "$ENV_FILE"

echo "==> pull ${IMAGE_REGISTRY}:${IMAGE_TAG}"
docker pull "${IMAGE_REGISTRY}:${IMAGE_TAG}"
docker tag "${IMAGE_REGISTRY}:${IMAGE_TAG}" "${IMAGE_REGISTRY}:latest"

while read -r src tag _; do
    if [[ -z "${src:-}" || "$src" == \#* ]]; then
        continue
    fi
    echo "==> pull ${IMAGE_REGISTRY}:${tag}"
    docker pull "${IMAGE_REGISTRY}:${tag}"
done < "$LIST"

up=(up -d --remove-orphans)
if docker compose up --help 2>/dev/null | grep -q -- '--pull'; then
    up=(up -d --pull never --remove-orphans)
fi

echo "==> compose ${up[*]}"
docker compose -f "$COMPOSE" --env-file "$ENV_FILE" "${up[@]}"
bash "$ROOT/deploy/scripts/wait_http.sh" http://127.0.0.1/health "$COMPOSE" "$ENV_FILE"
