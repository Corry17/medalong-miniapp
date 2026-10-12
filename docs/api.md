# API 一览（v1）

接口设计草案，实现时在 `backend/app/api/v1/` 下按下表分模块落地（一个功能页面组一个文件）。

> **字段级契约见 [api-contract.md](./api-contract.md)** —— 前端已删除全部 mock，
> 那份文档里写的就是前端此刻会去读的字段，缺一个就是页面上的一块空白。

所有接口前缀 `/api/v1`，除 `auth/*`、`health` 与协议读取接口（`GET /agreements`、
`GET /agreements/{code}`）外均需 `Authorization: Bearer <access_token>`。
协议读取免鉴权是因为登录页底部的《用户协议》链接在登录前就要能点开。
统一响应体：`{"code":0,"message":"ok","data":{...}}`。

## 页面 ↔ 接口对照

> 2026-09-29 按当前工程更新（玉兔·患者端 + 嫦娥·家属端合并后的单工程 frontend/）。
> 前端数据流：`pages/*` → `api/patient.ts`（患者）/ `utils/api-family.ts`（家属）→ `utils/request.ts`（统一封装，`direct`/`cloudrun` 双模式，自动拼 `/api/v1` 前缀并解包 `{code,message,data}`）。
> Mock 已于 2026-10-09 全部移除：`VITE_USE_MOCK` 开关与 `src/mock/` 都已删除，页面每次 onShow 直接打后端。
> "后端"列：✓=已实现，~=部分实现，✗=待实现（按本表在 `backend/app/api/v1/` 落地）。

### 患者端（玉兔）pages

| 页面 | 接口（前端已留好调用） | 后端 |
| --- | --- | --- |
| `pages/login/wxg-s1~s6`（微信登录 6 步） | `POST /auth/wechat/login`、`POST /auth/phone`、`GET /agreements`、`GET /agreements/{code}`、`POST /agreements/ack` | 协议类 ✓ / 登录 ✗ |
| `pages/home/index`（首页） | `GET /users/me`、`GET /families/mine`、`GET /medications/reminders` | 用户 ✓ / 其余 ✗ |
| `pages/visit/list`（伴诊档案） | `GET /families/{id}/visits`、`POST /visits`、`POST /visits/{id}/clone` | ✗ |
| `pages/family/index`、`pages/family/detail`（家庭） | `GET /families/mine`、`GET /families/invitation`、`POST /families/join`、`POST /visits/{id}/share` | 邀请/加入 ✓ / 其余 ✗ |
| `pages/prepare/chief`、`pages/prepare/card`（诊前） | `PUT /visits/{id}`（chief 标记等 patch） | ✗ |
| `pages/visit/presence`、`visit/transcribe`、`visit/unasked`（诊中） | `PUT /visits/{id}`（stage）、`WS /live/ws/{session_id}`（见 WebSocket 一节） | ✗ |
| `pages/summary/generating`、`summary/index`、`summary/transcript` | `GET /summaries/{visit_id}`、`POST /visits/{id}/finish`、`PUT /visits/{id}` | ✗ |
| `pages/profile/*`（我的 + member/settings/visits/archive/remind/feedback/history 子页） | `GET /users/me`、`PUT /users/me`、`PUT /users/me/preferences` | 用户 ✓ / 其余 ✗ |
| `pages/hello`、`pages/spike`（联调自测，保留） | `GET /hello`、`GET /hello/whoami`、`WS /spike/ws/echo`、`GET /spike/stats` | ✓ |

### 家属端（嫦娥）pages

| 页面 | 接口（前端已留好调用） | 后端 |
| --- | --- | --- |
| `pages/login/f-a1~b8`（邀请/登录 11 步） | `GET /families/invitation`、`POST /families/join`、`POST /auth/phone` | 邀请/加入 ✓ / 其余 ✗ |
| `pages/home/family`（首页） | `GET /family/home` | ✗ |
| `pages/visit/family`（伴诊 5 视图）、`pages/visit/remote`（远程陪诊） | `GET /family/date-options`、`/family/consult-card`、`/family/visit-stages`、`/family/archive-rows`、`/family/chat-messages`、`/family/said-complaint`、`/family/observation-groups`、`/family/summary-medications`、`/family/reminds`、`/family/notifications` | ✗ |
| `pages/family/f-home`、`pages/family/f-detail`（家庭） | `GET /family/families`、`GET /family/families/detail` | ✗ |
| `pages/profile/f-me` 及子页（f-edit/f-log/f-fb/f-member/f-phone/f-settings） | `GET /family/profile`、`GET /family/plans`、`GET /family/logs` | ✗ |
| `pages/prepare/f-pre`（诊前协同） | `GET /family/supplement-friends` | ✗ |
| `pages/summary/f-summary`（就诊摘要） | `GET /family/summary-medications` | ✗ |

> 家属端 `/family/*` 为 BFF 风格聚合接口（一页一次拉齐），必须显式带 `family_id` / `visit_id` / `date`。

## 协议与授权（注册 9 步）

| 接口 | 鉴权 | 说明 |
| --- | --- | --- |
| `GET /agreements` | 免 | 当前生效协议的元数据（`code`/`version`/`title`/`consent_type`/`content_hash`），**不含正文**。进登录页调一次 |
| `GET /agreements/{code}` | 免 | 协议全文。带 `?version=` 可取历史版本，用于查看当年同意的那一版 |
| `GET /agreements/pending` | 需 | 该用户还要处理的协议，`reason` 为 `never` 或 `reconsent`。协议升版时自动带出来 |
| `POST /agreements/ack` | 需 | 记录 `agree` / `reject` / `revoke`，支持一次提交多条。IP 由服务端取，不接受前端传 |

`consent_type` 只有 `required`（不同意无法完成注册）和 `optional` 两种。功能级影响不靠它表达：
诊中开转写前由 `live` 模块调 `agreement_service.is_granted(user_id, "asr_sensitive")` 判断。

正文不随元数据一起下发：6 份全文合计几十到上百 KB，而多数用户一份都不会点开
（摘要卡文案 hardcode 在小程序端）。前端按 `content_hash` 缓存全文，命中就不请求。

## 身份视角（注册第 3 步 / 之后切换）

`user.default_view` 取 `self`（患者本人）、`family`（家属）或 `null`，由
`PUT /users/me/preferences` 写入。第 3 步选完**当场提交**，不要攒到第 9 步：
这一列是纯界面偏好、没有权限含义，提前落库不构成半条授权记录；而攒到最后意味着用户在
第 4 到 8 步任何一处退出都要重选一遍，偏偏第 4、5 步要读协议，是最容易中断的地方。

**`null` 表示还没选过**，前端据此决定要不要弹第 3 步——老用户登录不该再被问一次。
所以这一列可空且不设默认值：一旦有了默认值，「选了患者本人」和「没选过」就是同一个值。
渲染时把 `null` 当 `self` 处理即可，但别把它写回库。

**它是界面偏好，不是身份。** 只影响首页布局与适老化默认值，不参与任何鉴权。
身份是「用户 × 家庭」的属性，落在 `family_member.role`——同一个人可以在妈妈的家庭里是
`companion`、在自己的家庭里是 `patient`。切换视角不改变任何家庭里的 `role`，
用户也不能自己改 `role`（那等于改权限）。

第 3 步这一次选择有两个落点：总是写 `default_view`，并在第 6 步有邀请时作为
`POST /families/join` 的 `role` 传进去。没有家庭的用户只有前一个落点，`role` 无处存是正常的。

`PUT` 只更新显式传了的字段，前端漏传不会把已选的身份抹回 `null`。

## 家庭邀请（注册第 6 步 / 老用户点链接）

| 接口 | 说明 |
| --- | --- |
| `GET /families/invitation?token=` | 预览邀请，返回 `state` 决定要不要弹第 6 步 |
| `POST /families/join` | 接受邀请，入参 `{token, role}`，`role` 来自第 3 步身份选择 |

预览返回**单个对象而非列表**：`family_invitation` 没有被邀请人字段，邀请只能靠 token 发现，
「列出我收到的邀请」这个查询不存在。将来做定向邀请（加 `invitee_phone`）时另开
`GET /families/invitations`（复数）返回列表。

`state` 取值与前端行为：

| state | 含义 | 前端 |
| --- | --- | --- |
| `joinable` | 有效且未加入 | 弹第 6 步 |
| `can_rejoin` | 曾退出，可重新加入 | 弹，文案改「重新加入」 |
| `already_member` | 已是 active 成员 | 不弹，提示已在该家庭 |
| `self` | 自己发出的链接 | 不弹 |
| `invalid` | 过期 / 用完 / 撤销 / 家庭已归档 | 注册流程静默跳过 |

几条不可改的规则：

- **去重键是 `family_id` 不是 token**。群发链接与定向链接指向同一家庭时 token 不同，
  从任一链接加入后另一个不再弹。
- **已是成员的人点链接不消耗 `used_count`**，否则群发名额会被自己人点光。
- 被移除的成员不能用移除之前创建的旧链接绕回来（比对 `invitation.created_at` 与 `left_at`）。
- `invalid` 返回 200 而不是错误码，避免前端拦截器弹出用户看不懂的 toast。
- `other_family_count > 0` 时，前端要提示「就诊记录将同时对多个家庭可见」——
  一个用户可以同时属于多个家庭，这是表结构允许的。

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
| 40010 | 必需协议未同意（注册完成与关键业务接口的闸门） |
| 40011 | 协议已更新，需重新查看后再确认（前端应重新拉 `GET /agreements`） |
| 40020 | 邀请已失效（过期 / 名额用完 / 已撤销 / 自己的链接） |
| 40100 | 未登录 / token 失效（唯一走 HTTP 401 的错误码） |
| 40300 | 无该患者/家庭的访问权限 |
| 40400 | 资源不存在 |
| 42900 | 频率限制（AI 接口按用户限流） |
| 50000 | 服务端异常 |
| 50201 | AI 供应商不可用（前端应提示「稍后重试」并保留本地草稿） |
