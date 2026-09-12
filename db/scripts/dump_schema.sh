#!/usr/bin/env bash
# 把当前数据库结构导出为 db/init/02_schema.sql 快照，供全新环境一键建库。
# 用法：DATABASE_URL=postgresql://user:pwd@host:5432/medalong bash db/scripts/dump_schema.sh
set -euo pipefail

DB_URL="${DATABASE_URL:-postgresql://medalong:medalong_dev_pwd@127.0.0.1:5432/medalong}"
OUT="$(cd "$(dirname "$0")/.." && pwd)/init/02_schema.sql"

pg_dump --schema-only --no-owner --no-privileges --dbname="$DB_URL" > "$OUT"
echo "schema 快照已更新：$OUT"
