# 参考 DDL（MySQL 8.0 / InnoDB）

一张表一个文件，按外键依赖编号。来源是 Canvas「数据库 2.1」与 Word《数据库 2.0 设计》对齐后的表结构。

**日常建表仍走 Alembic**（`make migrate`）。这里的 SQL 给人看、给评审对照，不要挂到 mysql 的 `docker-entrypoint-initdb.d`，也不要和迁移混着用。

执行顺序（空库手工试跑时）：

```text
01_user.sql
02_user_identity.sql
03_patient_info.sql
04_family.sql
05_family_member.sql
06_family_invitation.sql
07_consultation.sql
08_consultation_prep_message.sql
09_consultation_card.sql
10_consultation_message.sql
11_consultation_summary.sql
12_agreement.sql
13_user_authorization_log.sql
```

`12` 不依赖任何表，`13` 只依赖 `01_user.sql`，位置靠后只是为了不打乱既有编号。
