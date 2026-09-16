# 架构说明

## 全景

```
微信小程序（uni-app）
  ├─ 老人端：大字体 / 一键录音 / 语音播报
  └─ 家属端：远程字幕、发提示、看总结
        │  HTTPS  REST（业务）           WSS（诊中实时）
        ▼                                  ▼
   Nginx / API 网关 ──────────────────────────────
        ▼
   FastAPI（app.main）
     ├─ api/v1/*        路由层，一个功能页面一个模块
     ├─ services/*      业务编排（事务边界在这里）
     ├─ ai/*            LLM / ASR / TTS 供应商抽象
     ├─ realtime/*      房间与连接管理（Redis Pub/Sub 跨实例广播）
     └─ workers/*       异步任务：摘要生成、用药提醒推送
        ▼
   MySQL 8.0          Redis 7            对象存储（OSS/COS/MinIO）
   业务与病历数据      会话/房间/限流/队列   录音分片、报告图片
```

## 分层约定

- `api/v1/*.py` 只做参数校验、鉴权依赖注入、调用 service、返回 schema，不写业务分支。
- `services/*.py` 持有事务：接收 `AsyncSession`，负责聚合模型与 AI 调用。
- `ai/*` 通过 Protocol 定义能力，`ai/registry.py` 依据配置装配具体供应商，业务代码不出现供应商名。
- `models/*` 仅描述表结构与关系；任何跨表业务规则放 service。
- 所有出参走 `schemas/`，避免 ORM 对象直接序列化泄漏敏感字段。

## 关键流程

### 1. 登录与家庭关系

1. 小程序 `uni.login` 拿 `code` → `POST /api/v1/auth/wechat/login`
2. 后端 `code2session` 换 `openid`，落 `users`，签发 JWT（access + refresh）
3. 家属通过邀请码加入家庭：`POST /api/v1/families/join`，权限落在 `family_members.role`
4. 就诊记录挂在 `patients`（被照护的老人档案）上，同家庭成员按角色可见

### 2. 诊前准备

1. 老人/家属填写主诉 → `POST /api/v1/prepare/{visit_id}/intake`
2. `PrepareService` 调 LLM 做结构化预问诊：追问项、疑似方向、推荐科室
3. 生成两份清单：`checklist`（要带的材料/证件/空腹要求）与 `questions`（要问医生的话）
4. 结果写 `visit_preparations`，前端可编辑后再次保存，AI 输出与人工编辑分字段留存

### 3. 诊中实时语音

```
老人端 uni.getRecorderManager (frameSize 分片)
   → WSS /api/v1/live/ws/{session_id}?role=elder
   → LiveService.push_audio() → ASRProvider 流式识别
   → partial/final 文本落 transcripts + Redis 广播
   → 家属端收到字幕事件 subtitle.partial / subtitle.final
   → 家属发 hint 事件 → 老人端弹大字提示 + TTS 播报
```

- 协议见 `app/realtime/protocol.py`，所有事件都是 `{"type": ..., "data": ...}`。
- 断线重连按 `last_seq` 补发，`transcripts.seq` 单调递增。
- 音频分片默认不落盘（`LIVE_KEEP_AUDIO=false`），开启后写对象存储并设置生命周期。

### 4. 诊后总结

1. 结束会话 `POST /api/v1/live/{session_id}/stop` → 投递 `generate_summary` 任务
2. Worker 拉全量 transcripts + 上传的报告 OCR 文本 → LLM 生成结构化摘要
3. 写 `visit_summaries`（诊断、医嘱、用药、复诊时间、风险提示）与 `medication_plans`
4. 用药计划展开为 `medication_reminders`，定时任务推送微信订阅消息

## 技术选型理由（简要）

- **异步 SQLAlchemy 2.0 + asyncmy**：WebSocket 长连接与 LLM 流式响应都是 IO 密集。
- **arq 而非 Celery**：任务少、全异步栈，避免再引入独立的同步 worker 运行时。
- **MySQL 8.0 而非 Postgres**：用腾讯云 TencentDB for MySQL 双节点（一主一备）、InnoDB，
  运维与备份最省心，团队也更熟。代价要清楚：AI 结构化输出只能用 `JSON` 列，想按字段建索引得先
  加生成列（`ALTER TABLE ... ADD COLUMN x VARCHAR(64) AS (json_value(...)) STORED` 再建索引）；
  中文病历检索用 `ngram` 全文索引而不是 `pg_trgm`；后续要做知识检索得外挂向量库（腾讯云
  VectorDB 或 Milvus），不能像 `pgvector` 那样在库内解决。
- **供应商抽象**：ASR/LLM 在国内合规环境下大概率会换（讯飞/阿里/腾讯），换供应商只改 `ai/`。
