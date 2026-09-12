# API 一览（v1）

接口设计草案，实现时在 `backend/app/api/v1/` 下按下表分模块落地（一个功能页面组一个文件）。

所有接口前缀 `/api/v1`，除 `auth/*` 与 `health` 外均需 `Authorization: Bearer <access_token>`。
统一响应体：`{"code":0,"message":"ok","data":{...}}`。

## 页面 ↔ 接口对照

| 前端页面 | 接口 |
| --- | --- |
| `pages/hello/index`（联调自测，已实现） | `GET /hello` → 固定返回 `welcome to MedAlong`；`GET /hello/whoami` 验证云托管免鉴权 |
| `pages/spike/index`（尖刺验证，用完删） | `WS /spike/ws/echo`、`GET /spike/stats`，见 [spike-websocket.md](spike-websocket.md) |
| `pages/login/index` | `POST /auth/wechat/login`、`POST /auth/refresh`、`POST /auth/phone` |
| `pages/home/index`（首页） | `GET /visits?status=`、`GET /patients`、`GET /medications/today` |
| `pages/profile/*` | `GET/PUT /users/me`、`PUT /users/me/preferences` |
| `pages/patient/*`（老人档案） | `GET/POST /patients`、`GET/PUT/DELETE /patients/{id}` |
| `pages/family/*`（家庭成员） | `GET /families/mine`、`POST /families`、`POST /families/invite`、`POST /families/join`、`GET/DELETE /families/{id}/members` |
| `pages/prepare/index` | `POST /visits`、`GET /visits/{id}` |
| `pages/prepare/symptom` | `POST /prepare/{visit_id}/intake`、`POST /prepare/{visit_id}/followup` |
| `pages/prepare/checklist` | `GET /prepare/{visit_id}`、`PUT /prepare/{visit_id}/checklist`、`PUT /prepare/{visit_id}/questions` |
| `pages/prepare/department` | `GET /prepare/{visit_id}/department-advice` |
| `pages/visit/live`（老人端） | `POST /live/sessions`、`WS /live/ws/{session_id}`、`POST /live/{session_id}/stop` |
| `pages/visit/family`（家属端） | `GET /live/{session_id}`、`WS /live/ws/{session_id}`、`GET /live/{session_id}/transcripts` |
| `pages/visit/invite` | `POST /live/{session_id}/invite`、`POST /live/join` |
| `pages/summary/list` | `GET /summaries?patient_id=` |
| `pages/summary/detail` | `GET /summaries/{visit_id}`、`POST /summaries/{visit_id}/regenerate`、`PUT /summaries/{visit_id}`、`GET /summaries/{visit_id}/share-card` |
| `pages/summary/medication` | `GET /medications/plans`、`POST /medications/plans`、`PUT /medications/plans/{id}`、`POST /medications/reminders/{id}/ack` |
| 上传（通用组件） | `POST /files/upload-token`、`POST /files/{id}/ocr`、`GET /files/{id}` |

## WebSocket 事件

`WS /api/v1/live/ws/{session_id}?token=<jwt>&role=elder|family&last_seq=0`

客户端 → 服务端：

| type | data | 说明 |
| --- | --- | --- |
| `audio.chunk` | `{seq, format, payload_b64}` | 老人端音频分片；也支持直接发二进制帧 |
| `audio.end` | `{}` | 一段话结束，触发 ASR flush |
| `hint.send` | `{text, speak}` | 家属提示，`speak=true` 时老人端 TTS 播报 |
| `note.add` | `{text}` | 家属手记，落 `live_messages` |
| `ping` | `{}` | 心跳，30s 一次 |

服务端 → 客户端：

| type | data |
| --- | --- |
| `session.state` | `{status, started_at, participants}` |
| `subtitle.partial` | `{seq, text, speaker}` |
| `subtitle.final` | `{seq, text, speaker, start_ms, end_ms}` |
| `hint.push` | `{text, speak, from}` |
| `summary.ready` | `{visit_id}` |
| `error` | `{code, message}` |

## 错误码

| code | 含义 |
| --- | --- |
| 0 | 成功 |
| 40001 | 参数错误 |
| 40100 | 未登录 / token 失效 |
| 40300 | 无该患者/家庭的访问权限 |
| 40400 | 资源不存在 |
| 42900 | 频率限制（AI 接口按用户限流） |
| 50000 | 服务端异常 |
| 50201 | AI 供应商不可用（前端应提示「稍后重试」并保留本地草稿） |
