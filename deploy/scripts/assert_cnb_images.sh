#!/usr/bin/env bash
# 解析 compose 实际镜像；出现 Docker Hub 引用就立刻失败，避免一台机器上逐个超时。
# 用法：IMAGE_REGISTRY=... IMAGE_TAG=... bash assert_cnb_images.sh <compose.yml> <env-file>
set -euo pipefail

COMPOSE="${1:?}"
ENV_FILE="${2:?}"
: "${IMAGE_REGISTRY:?IMAGE_REGISTRY 未设置}"
: "${IMAGE_TAG:?IMAGE_TAG 未设置}"

echo "==> compose images"
images="$(
    IMAGE_REGISTRY="$IMAGE_REGISTRY" IMAGE_TAG="$IMAGE_TAG" \
        docker compose -f "$COMPOSE" --env-file "$ENV_FILE" config --images
)"
echo "$images"

prefix="${IMAGE_REGISTRY}:"
bad="$(printf '%s\n' "$images" | grep -v -F "$prefix" || true)"
if [[ -n "$bad" ]]; then
    echo "错误: 下列镜像不在制品库 ${IMAGE_REGISTRY}，轻量机访问 Docker Hub 会超时：" >&2
    echo "$bad" >&2
    echo "把它们加进 deploy/hub-images.list，compose 改为 image: \${IMAGE_REGISTRY}:<tag>" >&2
    exit 1
fi
