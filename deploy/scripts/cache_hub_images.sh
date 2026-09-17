#!/usr/bin/env bash
# 在 CNB 构建机上执行：把 deploy/hub-images.list 里的镜像转存到制品库。
# 用法：bash deploy/scripts/cache_hub_images.sh <IMAGE_REGISTRY>
set -euo pipefail

IMAGE="${1:?用法: $0 <IMAGE_REGISTRY>}"
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
LIST="$ROOT/deploy/hub-images.list"
[[ -f "$LIST" ]] || { echo "缺少 $LIST" >&2; exit 1; }

while read -r src tag _; do
    if [[ -z "${src:-}" || "$src" == \#* ]]; then
        continue
    fi
    : "${tag:?$LIST 中 $src 缺少制品库 tag}"
    echo "==> cache $src -> $IMAGE:$tag"
    docker pull --platform linux/amd64 "$src"
    docker tag "$src" "$IMAGE:$tag"
    docker push "$IMAGE:$tag"
done < "$LIST"
