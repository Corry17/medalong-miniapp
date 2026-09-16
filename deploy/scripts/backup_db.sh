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

# DATABASE_URL 形如 mysql+asyncmy://user:pwd@host:3306/medalong
# mysqldump 不吃 URL，这里拆开。密码里带 @ 或 / 会拆错，遇到就改用 DB_* 环境变量传。
_url="${DATABASE_URL#*://}"
_cred="${_url%@*}"
_hostpart="${_url##*@}"
DB_USER="${DB_USER:-${_cred%%:*}}"
DB_PASSWORD="${DB_PASSWORD:-${_cred#*:}}"
DB_NAME="${DB_NAME:-${_hostpart##*/}}"
_hostport="${_hostpart%%/*}"
DB_HOST="${DB_HOST:-${_hostport%%:*}}"
DB_PORT="${DB_PORT:-${_hostport##*:}}"

# --single-transaction：InnoDB 走一致性快照，备份期间不锁表、不阻塞线上写入
# --quick：逐行流式取，避免大表把内存打满
mysqldump \
    --single-transaction --quick --routines --skip-comments \
    -h "$DB_HOST" -P "${DB_PORT:-3306}" -u "$DB_USER" -p"$DB_PASSWORD" \
    "$DB_NAME" | gzip > "$FILE"

echo "==> 清理 $KEEP_DAYS 天前的备份"
find "$BACKUP_DIR" -name "medalong_*.sql.gz" -mtime "+$KEEP_DAYS" -delete
ls -lh "$FILE"
