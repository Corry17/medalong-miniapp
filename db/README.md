# 数据库脚本

## 目录分工

| 目录 | 放什么 | 何时执行 |
| --- | --- | --- |
| `init/` | 扩展启用、库与角色初始化、全量 schema 快照 | 全新环境首次建库（容器启动自动执行，按文件名排序） |
| `seeds/` | 基础字典与演示数据（科室、常见症状、常用药名） | 建库后手动执行，`make seed` |
| `scripts/` | 运维 SQL：索引重建、慢查询排查、过期数据清理 | 按需 |

命名用 `NN_描述.sql` 前缀保证执行顺序，例如 `01_extensions.sql`、`02_schema.sql`。

## 与 Alembic 的关系

**表结构的唯一权威来源是 `backend/migrations/versions/` 里的 Alembic 迁移。**
`init/` 下的 schema 快照由迁移导出，不手工维护：

```bash
cd backend && alembic upgrade head
bash db/scripts/dump_schema.sh        # 导出快照到 db/init/02_schema.sql
```

新环境两种建库方式，任选其一，不要混用：

1. 空库 + `alembic upgrade head`（推荐，线上用这个）
2. 空库 + `db/init/*.sql` 快照（本地起容器时自动走这条）

## 待办

表结构设计待数据库详细需求确认后补充。届时需要一并明确：

- 敏感字段（身份证、手机号、病历文本）的加密与脱敏边界
- 录音与转写文本的留存周期，以及到期清理任务
- 家庭 / 成员角色对老人档案的读写权限矩阵
- 就诊、转写、提醒三类高增长表的分区或归档策略
