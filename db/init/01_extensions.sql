-- 全新环境首次建库时执行（容器启动自动跑）。
-- 只放与表结构无关的库级初始化；表结构由 backend/migrations 的 Alembic 迁移负责。

-- UUID 主键默认值需要
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- 中文病历文本的模糊检索
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- 慢查询分析
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;

SET TIME ZONE 'Asia/Shanghai';
