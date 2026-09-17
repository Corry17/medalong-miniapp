#!/usr/bin/env bash
# 保证 nginx 能加载证书：优先 Let's Encrypt，否则生成自签到 deploy/certs。
# 把证书目录打印到 stdout，供 NGINX_CERT_DIR 使用。
set -euo pipefail

DOMAIN="${NGINX_SERVER_NAME:-localhost}"
LE="/etc/letsencrypt/live/${DOMAIN}"
FALLBACK="$(cd "$(dirname "$0")/.." && pwd)/certs"

if [[ -f "$LE/fullchain.pem" && -f "$LE/privkey.pem" ]]; then
    echo "==> 使用 Let's Encrypt $LE" >&2
    printf '%s\n' "$LE"
    exit 0
fi

mkdir -p "$FALLBACK"
if [[ ! -f "$FALLBACK/fullchain.pem" || ! -f "$FALLBACK/privkey.pem" ]]; then
    echo "==> 缺少 $LE，生成自签证书 $FALLBACK (CN=$DOMAIN)" >&2
    openssl req -x509 -nodes -newkey rsa:2048 -days 825 \
        -keyout "$FALLBACK/privkey.pem" -out "$FALLBACK/fullchain.pem" \
        -subj "/CN=${DOMAIN}"
fi
# 容器内 nginx worker 不是 host 上的 ubuntu uid，600 会导致证书读不了
chmod 644 "$FALLBACK/fullchain.pem" "$FALLBACK/privkey.pem"
printf '%s\n' "$FALLBACK"
