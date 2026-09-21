#!/usr/bin/env bash
# 服务器装机：只需在新机器上执行一次。
# 用法：bash deploy/scripts/bootstrap.sh <test|prod>
set -euo pipefail

ENV="${1:-}"
case "$ENV" in
    test)
        DEPLOY_PATH="${DEPLOY_PATH:-/opt/medalong-test}"
        BACKUP_DIR="${BACKUP_DIR:-/data/backups/medalong-test}"
        ;;
    prod)
        DEPLOY_PATH="${DEPLOY_PATH:-/opt/medalong}"
        BACKUP_DIR="${BACKUP_DIR:-/data/backups/medalong}"
        ;;
    *)
        echo "用法: bash deploy/scripts/bootstrap.sh <test|prod>" >&2
        exit 1
        ;;
esac

echo "==> 安装 docker 与 compose 插件"
if ! command -v docker >/dev/null 2>&1; then
    curl -fsSL https://get.docker.com | sh
    systemctl enable --now docker
fi

echo "==> 创建目录结构（$ENV → $DEPLOY_PATH）"
mkdir -p "$DEPLOY_PATH"/{compose,nginx,env,scripts,logs} "$BACKUP_DIR"
chmod 700 "$DEPLOY_PATH/env"
# logs 被容器挂成 /app/logs，属主必须是镜像里的 appuser（uid 10001），否则容器写不进去
chown 10001:10001 "$DEPLOY_PATH/logs"

echo "==> 设置时区与容器 stdout 日志轮转（应用自身的文件日志按 LOG_RETENTION_DAYS 自行切分）"
timedatectl set-timezone Asia/Shanghai || true
cat >/etc/docker/daemon.json <<'JSON'
{
  "log-driver": "json-file",
  "log-opts": { "max-size": "100m", "max-file": "5" },
  "registry-mirrors": ["https://mirror.ccs.tencentyun.com"]
}
JSON
systemctl restart docker

echo "==> 完成。接下来把 deploy/env/.env.$ENV 上传到 $DEPLOY_PATH/env/ 并申请 TLS 证书"
