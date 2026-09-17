#!/usr/bin/env bash
# 重试 HTTP 探活；失败时打印 compose ps / logs，避免只看到 curl 56。
# 用法：bash wait_http.sh <url> <compose.yml> <env-file>
set -euo pipefail

URL="${1:?}"
COMPOSE="${2:?}"
ENV_FILE="${3:?}"

for i in $(seq 1 30); do
    if out="$(curl -fsS --max-time 5 "$URL" 2>/dev/null)"; then
        echo "$out"
        echo "==> health ok ($URL) 第 ${i} 次"
        exit 0
    fi
    echo "==> health 未就绪 ($i/30) $URL"
    sleep 2
done

echo "==> health 失败，容器状态与近期日志：" >&2
docker compose -f "$COMPOSE" --env-file "$ENV_FILE" ps >&2 || true
docker compose -f "$COMPOSE" --env-file "$ENV_FILE" logs --tail 80 nginx backend worker >&2 || true
exit 1
