#!/usr/bin/env bash
# 服务器装机：只需在新机器上执行一次。
# 用法：bash deploy/scripts/bootstrap.sh
set -euo pipefail

DEPLOY_PATH="${DEPLOY_PATH:-/opt/medalong}"

echo "==> 安装 docker 与 compose 插件"
if ! command -v docker >/dev/null 2>&1; then
    curl -fsSL https://get.docker.com | sh
    systemctl enable --now docker
fi

echo "==> 创建目录结构"
mkdir -p "$DEPLOY_PATH"/{compose,nginx,env} /data/backups/medalong
chmod 700 "$DEPLOY_PATH/env"

echo "==> 设置时区与日志轮转"
timedatectl set-timezone Asia/Shanghai || true
cat >/etc/docker/daemon.json <<'JSON'
{ "log-driver": "json-file", "log-opts": { "max-size": "100m", "max-file": "5" } }
JSON
systemctl restart docker

echo "==> 完成。接下来把 deploy/env/.env.prod 上传到 $DEPLOY_PATH/env/ 并申请 TLS 证书"
