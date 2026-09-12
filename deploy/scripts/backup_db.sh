#!/usr/bin/env bash
# 数据库备份。在服务器上执行，也被 deploy.sh / migrate.sh 调用；建议再配一条 cron 每日跑。
# 病历类数据请同时开启云盘快照与异地留存，本脚本只做逻辑备份。
set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-/data/backups/medalong}"
KEEP_DAYS="${BACKUP_KEEP_DAYS:-14}"
STAMP="$(date +%Y%m%d_%H%M%S)"
FILE="$BACKUP_DIR/medalong_$STAMP.sql.gz"

mkdir -p "$BACKUP_DIR"
echo "==> 备份到 $FILE"
pg_dump --no-owner --no-privileges --dbname="${DATABASE_URL/+asyncpg/}" | gzip > "$FILE"

echo "==> 清理 $KEEP_DAYS 天前的备份"
find "$BACKUP_DIR" -name "medalong_*.sql.gz" -mtime "+$KEEP_DAYS" -delete
ls -lh "$FILE"
