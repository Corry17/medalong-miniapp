# 数据库约定

表结构的运行时权威是 Alembic（`backend/migrations/`）。本地：`make dev-up` 起空库，再 `make migrate`。

对照用的 MySQL `CREATE TABLE` 放在 [`schema/`](schema/)：一张表一个文件，按外键顺序编号。
不要把它们挂到容器 `docker-entrypoint-initdb.d`，也不要和迁移混跑。

字符集、排序规则、时区、`ngram_token_size` 在 `docker-compose.yml` 的 `command` 里给
（`ngram_token_size` 是只读启动参数，SQL 改不了）。线上由云数据库参数组负责。

备份脚本在 `deploy/scripts/backup_db.sh`，不放这里。

[`changes/`](changes/) 是 Alembic 接入前的过渡：手工建过表的库靠这里的增量脚本跟上 `schema/` 的变化。
空库不用管，直接跑 `schema/` 就是最新结构。Alembic 落地后本目录作废，改表一律走 `make migration`。

[`seed/`](seed/) 放可直接执行的种子 SQL，目前只有协议正文。运营后台还没有，这些 SQL 供手工插入用。
它由 `cd backend && python -m app.scripts.seed --emit-sql` 生成，**不要手改**：
正文的唯一来源是 `backend/app/scripts/agreements/*.md`，改字请改 Markdown 后重新生成。
有数据库连接时直接 `make seed` 更省事，两条路写出来的内容一致。

这些脚本和 `schema/` 一样都没有 `USE`（库名各环境不同），靠客户端的当前库：命令行要带
`-D <库名>`，网页面板要先在顶部把当前库切过去。漏掉的话每条语句都报
`ERROR 1046 (No database selected)`，包在事务里的种子脚本会整体回滚，
现象是「脚本跑完了但表里查不到数据」。

在腾讯云 DMC 这类网页面板里，如果整批不生效，用
`python -m app.scripts.seed --emit-sql --no-transaction` 重新生成一份去掉事务包裹的：
面板托管连接，`START TRANSACTION` 开的事务不一定能活到 `COMMIT`。

## 建表约定（写迁移时按这个来）

- **主键**：`BIGINT UNSIGNED AUTO_INCREMENT`。InnoDB 主键就是聚簇索引，随机 UUID 会持续页分裂
  并让所有二级索引膨胀，`consultation_message` 这种写密集表最先受影响。需要对外暴露 ID 的表
  （目前只有 `consultation`）另开一列 `public_id CHAR(26)` 存 ULID。
- **字符集**：每张表的 DDL 里显式写 `CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci`，
  不要依赖库级默认——这样本地与云上参数组不一致时也不会出现差异。
- **时间**：一律 `DATETIME(3)` 存 UTC。不要用 `TIMESTAMP`，它按会话时区来回转换，和 `DATETIME`
  混用必然出现偏移。
- **状态枚举**：用 `VARCHAR(32)` + 应用层校验，不用 DB `ENUM`。`consultation.status` 这类枚举要
  频繁扩值，`ENUM` 改顺序或删值就得重建表。
- **密文**：用 `VARBINARY`，不能用 `VARCHAR`（字符集转换会破坏字节）。配套三列：密文、
  `content_iv BINARY(12)`、`key_version SMALLINT UNSIGNED`。没有 `key_version` 的话密钥一轮换，
  旧数据就永久解不开了。
- **中文检索**：用 `ngram` 全文索引（`WITH PARSER ngram`），MySQL 没有 `pg_trgm`。

## 待办

- 敏感字段加密：`consultation_message`、`patient_info.medical_history` / `allergy`、
  `consultation_card.card_text`、`consultation_summary.summary_json` 一律按加密列建表
  （密文列 + `_iv BINARY(12)` + `key_version`）。测试期 `key_version=0`、IV 为 NULL，
  把 UTF-8 明文（摘要为 UTF-8 JSON）直接写入密文列；上线打开 AES-256-GCM 后不用改表。
  需要被 SQL 查询的字段（如 `next_visit_date`）保持明文列。密文列用 `VARBINARY` / `MEDIUMBLOB`，
  不能用 `VARCHAR` / `TEXT` / `JSON`。
- 录音与转写文本的留存周期，以及到期清理任务
- 就诊、转写、提醒三类高增长表的分区或归档策略
