# 字段级契约（前端 → 后端）

> 2026-10-09 随「mock 全量切换为真实接口」新增。
> 前端已删除全部本地演示数据，`VITE_USE_MOCK` 开关也一并移除——现在每次 `onShow` 都在打真实接口，
> 所以这份文档里的字段就是**前端会去读的字段**，缺一个就是页面上的一块空白。
>
> 阅读方式：每个接口分「前端发」「前端读」「前端自己渲染」三段。
> 第三段是明确**不要后端给**的东西，列出来是为了避免照着页面样子反推出一个 `icon_bg` 字段。

## 全局约定

| 项 | 约定 |
| --- | --- |
| 前缀 | `/api/v1` |
| 响应体 | `{"code":0,"message":"ok","data":...}`，业务失败也是 HTTP 200 + `code != 0`；只有 40100 走 HTTP 401 |
| 字段命名 | **JSON 一律 snake_case**。前端在请求边界统一与页面内的 camelCase 互转（`src/utils/case.ts`），后端不需要关心前端类型 |
| 鉴权 | `Authorization: Bearer <jwt>`。除 `/auth/*`、`/health`、`GET /agreements*` 外全部需要 |
| 资源标识 | 家属端的聚合接口**必须显式带** `family_id` / `visit_id` / `date`，不接受「从登录态猜当前看谁」。否则页面无法查看历史就诊，后端也无法测 |
| CORS | 直连与 H5 模式下必须允许请求头 `Authorization`、`Content-Type`，并正确响应 `OPTIONS` 预检。**这条已经实测过**：预检不放行时所有请求在浏览器侧直接失败，前端只能看到 `ERR_FAILED` |
| 空列表 | 返回 `[]` 而不是 `null`，前端不做 null 判断 |
| 时间 | ISO 8601 字符串，UTC。前端负责按 `Asia/Shanghai` 展示 |

### 命名冲突：`GET /users/me` 两边对不上（需要后端确认）

后端已实现的 `UserProfile` 是 `{id, nickname, avatar_url, default_view}`，
前端 `src/types/patient.ts` 期望的是 `{nick, avatar_char, avatar_color, identity, bound_phone}`。

前端已在 `api/patient.ts` 的 `toUserProfile()` 做了一层归一：读 `nickname` 当昵称、
按昵称首字算头像字、`default_view` 推 identity。所以**这一组现在能跑通**，
但下面两项后端仍需补，前端无法自己算出来：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 已实现 |
| `nickname` | string\|null | 已实现 |
| `avatar_url` | string\|null | 已实现 |
| `default_view` | `"self"`\|`"family"`\|null | 已实现。`null` = 还没选过身份，前端据此弹注册第 3 步 |
| `identity` | `"patient"`\|`"family"` | 后端没给时前端按 `default_view` 推（family→family，其余→patient） | 该用户在**当前家庭**里的身份，来自 `family_member.role`。多家庭时按 `X-Family-Id` 或 `?family_id=` 决定取哪一条 |
| `bound_phone` | string\|null | 脱敏手机号，如 `138****8000`。前端只展示，不参与逻辑 |

---

## 患者端（玉兔）

### `POST /auth/wechat/login` — 登录换 JWT

前端发：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `code` | string | `uni.login()` 拿到的一次性授权码，只能用一次，前端不缓存 |

前端读（`src/api/auth.ts` 的 `LoginResult`）：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `token` | string | JWT。前端存本地后统一带 `Authorization` 头 |
| `user` | UserProfile | 同 `GET /users/me` 的 `data` |
| `needs_profile` | boolean | `true` = 还没选过身份，前端继续走注册第 2 步；`false` 直接进首页 |
| `invitation_state` | string\|null | 从邀请链接进来时顺带返回预览结果，取值同 `GET /families/invitation` 的 `state`，避免二次请求 |

### `POST /auth/phone` — 绑定手机号

前端发 `{code}`（微信 `getPhoneNumber` 的动态 code）。前端读更新后的 UserProfile。

### `GET /users/me` / `PUT /users/me`

`PUT /users/me` 前端发 `{nickname?, avatar_url?}`，读回完整 UserProfile。
**目前后端没有这条**，只有 `PUT /users/me/preferences`（只接受 `default_view`）。
「我的」页改昵称/头像要用前者。

### `GET /families/mine` — 我加入的家庭

前端发：无参（按 token 认人）。

前端读 `Family[]`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | |
| `name` | string | |
| `role` | string | 我在这个家庭里的称谓，如「母亲」「儿子」 |
| `is_parent` | boolean | 我是否家长 |
| `joined_at` | number | 毫秒时间戳，排序用 |
| `last_act` | number | 最近互动时间戳，列表倒序用 |
| `unread` | number | 未读数，家庭 tab 的红点 |
| `members` | `[{id, name, role, access}]` | `access` ∈ `parent`/`member`/`readonly`/`pending` |

前端自己渲染：`avatar`（头像取 `member.name` 首字 + 一套本地配色）。**不要返回 `avatar_char`、颜色值。**

### `GET /families/{family_id}/visits` — 家庭下的就诊档案

前端发：路径参数 `family_id`。
前端读 `Visit[]`，**服务端按 `date` 倒序返回**（前端不再排序）。

`Visit`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | 对外用 ULID（`public_id`），不要暴露自增主键 |
| `family_id` | string\|null | `null` = 仅本人可见，未共享给任何家庭 |
| `patient_id` | string | |
| `patient_name` | string | |
| `creator_name` | string | |
| `self` | boolean | 我是不是就诊人 |
| `created_by_me` | boolean | 我是不是创建人 |
| `dept` | string | 科室 |
| `date` | string | 展示用日期，如「今天 9:42」「9月18日 09:42」 |
| `doctor` | string | |
| `place` | string | 医院+门诊位置 |
| `stage` | `"pre"`\|`"intra"`\|`"done"` | 前端只有这三段。后端八态的映射见下 |
| `chief` | boolean | 主诉是否已整理（决定档案卡上「诊前整理」节点点亮） |
| `meds` | `[{name, dose, freq, confirmed, note}]` | 用药 |
| `checks` | `[{name, result, note}]` | 检查 |
| `summary` | string[] | 大白话摘要段落，顺序即展示顺序 |

`stage` 与后端 `consultation.status` 的映射（**请后端在响应里直接给 `stage`，不要让前端推**）：

| status | stage |
| --- | --- |
| `created` / `prep_in_progress` / `prep_confirmed` | `pre` |
| `in_progress` / `summarizing` / `summary_failed` | `intra` |
| `completed` / `cancelled` | `done` |

`summary_failed` 归到 `intra` 是有意的：摘要生成失败时用户得能重新触发，
归到 `done` 会让档案卡显示「已结束」从而没有入口。

### `POST /visits` — 发起新就诊

前端发 `{family_id, patient_id, dept, date, doctor, place}`。
前端读**完整的 Visit**——尤其 `id` 必须是服务端生成的 ULID，前端拿到后立刻用于跳转
`/pages/prepare/chief?id=<id>`，自增 id 会暴露数量。

### `PUT /visits/{visit_id}` — 局部更新

前端发**只包含变化字段**的 patch，目前实际用到的有：
`{stage}`（切阶段）、`{chief: true}`（标记主诉已整理）。
未出现的字段保持原值，前端不会全量提交。前端读更新后的完整 Visit。

### `POST /visits/{visit_id}/clone` — 复制为复诊草稿

前端发：仅路径参数。
前端读新的 Visit，服务端需保证：`stage` 重置为 `pre`、`summary`/`checks` 清空、
`chief` 保留 `true`（复诊沿用上次整理好的主诉）。

### `POST /visits/{visit_id}/finish` — 结束就诊

前端发：仅路径参数。
前端读结束后的 Visit。**副作用由服务端负责**：生成摘要、按摘要派生提醒。
前端在拿到响应后会立刻重拉 `GET /medications/reminders`，所以这条接口返回前摘要必须已落库
（或异步生成完成后由 WS 推 `summary.ready`，见既有 WebSocket 一节）。

### `POST /visits/{visit_id}/share` — 共享给某家庭

前端发 `{family_id}`。前端读更新后的 Visit（`family_id` 已变）。

### `GET /medications/reminders` — 待办提醒

前端发：无参。
前端读 `Reminder[]`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | |
| `visit_id` | string | 来源就诊 |
| `kind` | `"med"`\|`"follow"` | 用药 / 复诊 |
| `title` | string | 如「氨氯地平 5mg」 |
| `sub` | string | 如「每天早上一次」 |
| `src` | string | 来源说明，如「9月12日 老年医学科」 |

### `POST /medications/reminders/{id}/confirm` — 确认提醒

前端发：仅路径参数。前端读确认后的 Reminder。
**确认人和归属人可以不同**：家属代患者点「已服药」是常规操作，服务端要分开记。

---

## 家属端（嫦娥）

家属端是 BFF 风格：一个页面一次拉齐。前端已把资源标识改成显式传参，
`family_id` / `visit_id` 存在 `src/store/family.ts`，冷启动时先 `GET /family/families` 取第一个家庭兜底。

### `GET /family/families` — 家庭列表

前端发：无参。
前端读 `FamilyCard[]`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | string | |
| `name` | string | |
| `member_count` | number | |
| `visits` | number | 本月就诊次数 |
| `members` | `[{name}]` | 只用于头像气泡堆叠 |
| `current` | boolean | 是否上次停留的家庭 |

前端自己渲染：气泡颜色、首字头像。

### `GET /family/home?family_id=` — 首页聚合

前端读：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `greeting` | string | 「下午好，小敏」——服务端拼好，前端不做时区判断 |
| `hero_title` | string | 「明天 9月16日（周二）」 |
| `hero_sub` | string | 「2位家人 · 2个科室预约」 |
| `visits` | `[{time, name, relation, detail}]` | 大卡里的每条预约 |
| `todo_title` | string | 「2项医嘱待核对 · 1个问题没问」 |
| `todo_sub` | string | 待办第二行 |

前端自己渲染：`avatar_text`（首字）。

### `GET /family/date-options?family_id=` — 日期筛选条

前端读 `[{id, label, sub, selected}]`。
`id` 会原样回传给所有需要 `date` 的接口；`selected=true` 的那条是服务端建议的默认选中项
（通常是「今天」），前端在缓存的选中值不在列表时用它兜底。

### `GET /family/consult-card?family_id=&date=` — 该日期的就诊人卡

前端读：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `family_name` | string | |
| `family_sub` | string | |
| `persons` | `[{id, label, sub, selected}]` | **`id` 就是 `visit_id`**：日期卡上每个人对应一条预约 |

`persons[].id` 语义要在后端定死——前端拿它当 `visit_id` 去请求下面这一组接口。

### 只依赖 `visit_id` 的四个接口

| 接口 | 前端读 |
| --- | --- |
| `GET /family/visit-stages?visit_id=` | `[{id, index, title, desc, rows}]`，`rows` 见下 |
| `GET /family/chat-messages?visit_id=&after_seq=` | 转写消息数组；`after_seq` 用于断线补发，不传则全量 |
| `GET /family/said-complaint?visit_id=` | **纯字符串**（不是对象），AI 已整理出的主诉正文 |
| `GET /family/observation-groups?visit_id=` | `[{title, items:[{id, label, value, picked}]}]` |
| `GET /family/summary-medications?visit_id=` | `[{id, name, usage, status, status_text}]` |
| `GET /family/supplement-friends?visit_id=` | `[{id, name, relation}]` |

`visit-stages[].rows[]`：`{id, time, time_tag, title, sub, cta?, target}`。
`target` 是前端路由枚举（`remote`/`pre`/`summary`/`reminds`），服务端原样存原样回传即可。

前端自己渲染：`kind`（coral/green/yellow）、`time_tag_kind`、`icon_bg`、`icon_color`、
`voice`、`bubble`、`dot_bg`、`dot_color`、`emoji`、`avatar_text`。
**这些是展示派生值，前端按语义字段算，不要为它们加列。**

### `GET /family/archive-rows?family_id=&date=` — 历史档案行

前端读 `[{id, title, sub, badge?, target}]`。

### `GET /family/reminds?family_id=&status=` — 提醒列表

前端读 `[{id, title, sub, kind, actionable, confirmed}]`。
`status` 可选，取值 `pending`/`confirmed`，不传返回全部。
`actionable` = 这条能不能点确认（复诊提醒通常不可）。

### `GET /family/profile` — 家属账号资料

前端读 `{nickname, plan_label, phone_masked, relation, trial_left}`。
`trial_left` 是剩余试用天数的**数字**，文案由前端拼。

### `GET /family/plans` — 套餐

前端读 `[{id, name, desc, price, price_suffix, selected}]`。
`price` 用字符串（「¥98/年」里的数字部分），避免浮点显示问题；`price_suffix` 单独给是因为前端要小字号渲染。

### `GET /family/logs?family_id=&page=&size=` — 操作记录

前端读 `[{id, action, detail, time}]`，分页；前端目前一次拉 20 条，不做无限滚动。

### `GET /family/notifications?unread_only=&page=&size=` — 通知中心

前端读 `[{id, title, sub, time, dot, target}]`。
`dot` = 是否显示未读小红点；`target` 是前端路由标识，决定点进去看哪次就诊。

---

## 家庭邀请（后端已实现，前端刚接上）

前端原先靠登录页一个「▸ 模拟收到家人微信邀请链接」的按钮进这套界面，**该按钮已删除**。
现在 token 的真实来源是小程序启动参数：`utils/invite.ts` 在 `onLaunch` 里从
`getLaunchOptionsSync().query.token`（或 `scene` 里的 `token%3D…`）捕获并暂存，
等 `POST /auth/wechat/login` 完成后由 `wxg-s3` 消费。H5 侧支持地址栏 `?token=`。

### `GET /families/invitation?token=` — 预览邀请

前端发：query `token`。
前端读（已按后端 `InvitationPreview` 对齐，`family_id` 是 int，前端统一转字符串）：

| 字段 | 类型 | 前端怎么用 |
| --- | --- | --- |
| `state` | `joinable`/`can_rejoin`/`already_member`/`self`/`invalid` | **有效性完全由服务端判定**，前端不自己算过期和名额。`already_member` → 提示后直接进首页；`invalid`/`self` → 静默回登录页 |
| `family_id` | int\|null | 转字符串使用 |
| `family_name` | string\|null | 渲染「「××」」标题 |
| `inviter_nickname` | string\|null | 渲染「×× 邀请你加入」，首字用作头像 |
| `expires_at` | string\|null | 暂不展示 |
| `other_family_count` | number | >0 且以患者身份加入时要提示「就诊记录将同时对多个家庭可见」。**前端目前还没做这个提示，是待办** |

### `POST /families/join` — 接受邀请

前端发 `{token, role}`，`role` 取 `patient` / `companion`。

**一处原型文案与表结构矛盾，请后端确认**：加入页原来写着「你的身份 患者 **（由邀请者指定）**」，
但 `family_invitation` 没有被邀请人字段，`InvitationPreview` 也不返回 role——邀请者无从指定。
前端已改成取**自己在注册第 3 步选的身份**（`user.default_view` 映射），并把那句括号删掉。
如果将来真要做「邀请者指定身份」，需要加 `invitee_role` 列并在预览里返回，那是另一回事。

前端读 `JoinResult`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `state` | `joined`/`rejoined`/`already_member` | |
| `family_id` | int | 前端转字符串 |
| `family_name` | string | 加入成功页标题 |
| `role` | `patient`/`companion` | |
| `inviter_nickname` | string | **请补上**。成功页文案「已加入 ×× 的家庭」需要它，现在只能退化成「已加入 家人 的家庭」 |

加入成功后前端会 `GET /families/mine` 重新 hydrate，用真实成员数渲染「家庭成员 · 共 N 人」，
所以 **join 之后 `/families/mine` 必须立刻能查到这个新家庭**（别放在最终一致性后面）。

---

## 还没接上的页面内容（需要后端新增接口）

`src/mock/` 已删空，但**还有一批页面的内容是直接写死在模板里的**——它们当初不在 mock 模块里，
所以躲过了「删 mock」这一步。下表是逐个页面核出来的缺口，也是这份文档目前**还没定契约**的部分。
后端按这张表补接口，前端再逐页把字面量换成绑定；在接口到位前，这些页面会一直显示假内容。

判定标准：静态界面文案（如「隐私 · 通知 · 关于」这类菜单描述）**不算数据**，保持写死是对的。

| 页面 | 现在写死的内容 | 需要哪个接口 | 备注 |
| --- | --- | --- | --- |
| `summary/index` | 整个页内摘要对象：`digest` / `quote` / `paras` / 医生原话 / 未问问题清单 | `GET /summaries/{visit_id}` | 现有 Visit 只给了 `summary: string[]`，撑不起这个页面 |
| `summary/transcript` | 转写全文 | `GET /visits/{visit_id}/messages` | 与 WebSocket 的 `subtitle.final` 同源，需要能回看 |
| `visit/transcribe` | 转写流、已陪伴时长、声纹确认状态 | `GET /visits/{visit_id}/messages` + `GET /visits/{visit_id}/live-state` | 时长和在线态建议走 WS，不要轮询 |
| `visit/remote` | 家属悄悄话候选、声纹待确认项 | 同上 + `POST /visits/{visit_id}/hints` | |
| `visit/visit` | 「老年医学科 · 复诊」「今天 09:42 · 张明主任」等就诊信息行 | `GET /visits/{visit_id}` | 单条详情接口，列表接口不返回全部字段 |
| `prepare/card` | 就诊卡正文与主诉草稿 | `GET /visits/{visit_id}/card` | 对应 `consultation_card` 表 |
| `prepare/chief` | AI 追问的问答内容 | `GET /visits/{visit_id}/prep-messages` | 对应 `consultation_prep_message` |
| `profile/remind` | 用药/检查/复诊三类待办的条目与确认态 | `GET /medications/reminders` 已有，但**缺确认态与分组** | 需要补 `status`、`group`、`confirmable` |
| `profile/history` `profile/visits` `profile/archive` | 历史就诊行、档案卡 | `GET /visits?year=` 或复用 `GET /families/{id}/visits` | 倾向复用，避免多套列表接口 |
| `family/index` `family/f-detail` | 成员行（「儿子 · 小勇」）、家庭统计 | `GET /families/mine` 已有 members，**统计字段缺** | 需要 `month_visits`、`pending_invitations` |
| `profile/f-member` | 套餐权益文案 | `GET /family/plans` 已有，字段不够细 | 需要 `features: string[]` 而非一段文案 |
| `login/f-b*` 注册流程页 | 邀请人、家庭名、成员数 | 已接 `GET /families/invitation` | 剩余字面量是流程说明文案，保留 |

### 对已定契约的两处补充

1. **`Visit.summary` 撑不起摘要页**。现在只是 `string[]`，但页面要的是「医嘱大白话 / 医生原话 / 用药要点 / 未问问题」四种不同版式。
   建议 `GET /summaries/{visit_id}` 返回结构化对象，而不是让前端去猜一段文本该怎么排版。
2. **`JoinResult` 缺 `inviter_nickname`**。加入成功页文案「已加入 ×× 的家庭」现在只能退化成「已加入 家人的家庭」——这是实测出来的，不是推测。

## 前端已按此实现，联调时的自查顺序

1. 请求没发出 / 浏览器报 `ERR_FAILED` → 先查 **CORS 预检**是否放行 `Authorization` 与 `Content-Type`。
2. 页面空白但接口 200 → 十有八九是**字段名没对上**（前端读 snake_case 转出来的 camelCase，少一个字段就少一块）。
   浏览器 Network 里看原始响应，对照本文档的「前端读」表逐字段核。
3. 家属端整页空白 → `GET /family/families` 返回空数组，前端拿不到 `family_id` 就不会发后续请求。
   这是设计如此（没家庭就没内容），不是 bug。
4. 所有请求都 401 → 前端只在 `loggedIn` 为真时才 hydrate；如果登录接口没通，
   `POST /auth/wechat/login` 必须在小程序真机或开发者工具里测，H5 拿不到 `code`。
5. 邀请页不出现 → 检查启动参数里有没有 `token`。开发者工具模拟时用「编译模式 → 启动参数」加
   `token=xxx`，页面里已经没有任何手动进入邀请流程的入口了。
