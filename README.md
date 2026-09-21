# 安诊同行 · medalong-miniapp

AI 老人就医陪伴小程序（前后端一体化 monorepo）。覆盖三大场景：

| 场景 | 说明 | 前端页面 | 后端接口 |
| --- | --- | --- | --- |
| 诊前准备 | AI 预问诊、科室推荐、就诊清单、要问医生的问题 | `src/pages/prepare/` | `/api/v1/prepare/*` |
| 诊中陪伴 | 实时语音转写，家属远程看字幕并回传提示 | `src/pages/visit/` | `/api/v1/live/*`（含 WebSocket） |
| 诊后总结 | 病历摘要、医嘱结构化、用药提醒、随访 | `src/pages/summary/` | `/api/v1/summaries/*`、`/medications/*` |

当前仓库落地了架构骨架（目录 + 工程配置 + 运维脚本）、一条打通前后端的联调自测链路
（`pages/hello/index` ↔ `GET /api/v1/hello`），以及一套长连接尖刺验证工具。
业务代码与数据库表结构待需求细化后补充。

本文档：[新成员上手](#新成员上手) · [文件架构](#文件架构) · [本地开发与验证](#本地开发与验证) ·
[小程序联调](#小程序联调本机--腾讯云) · [构建与测试](#构建与测试) · [部署](#部署)

详细文档：[接口设计](docs/api.md) · [关键流程](docs/architecture.md) ·
[部署清单](docs/deployment.md) · [长连接尖刺验证](docs/spike-websocket.md)

---

# 新成员上手

测试环境已经接好：**把代码推到 CNB 的 `main`，流水线会构建 Docker 镜像并部署到腾讯云轻量机。**
GitHub 只做代码托管和协作，**push GitHub 不会发版**。

大多数人只写代码、不碰服务器。流水线密钥（SSH、制品库令牌）已经放在 CNB 密钥仓
`ai-home-care/medalong-secrets` 的 `lighthouse.yml` 里，**新成员不要重新配、不要写进本仓库。**

## A. 只做本地开发（默认）

找已有成员开通 **GitHub 仓库 `AI-Home-Care/medalong-miniapp` 的写权限**（或 fork + PR）。

```bash
git clone https://github.com/AI-Home-Care/medalong-miniapp.git
cd medalong-miniapp
```

然后按 [本地开发与验证](#本地开发与验证) 做：`backend/.env`、`make install`、`make backend`、
`make frontend`。小程序默认连本机后端，见 [小程序联调](#小程序联调本机--腾讯云)。
本机不需要 Docker 登录 CNB，不需要轻量机 SSH，不需要 `lighthouse.yml`。

提交前跑 `make check`。日常 `git push origin <你的分支>` 即可。

## B. 需要触发测试环境自动部署

在 A 的基础上，再要两样权限（找已有成员加）：

1. [CNB](https://cnb.cool) 组织 `ai-home-care` 里仓库 `medalong-miniapp` 的**写权限**
2. 自己的 **CNB 个人访问令牌**（用户名固定 `cnb`，密码是令牌；至少能 push 该仓库）

本机加 CNB 远程并推送：

```bash
# 只需做一次
git remote add cnb https://cnb.cool/ai-home-care/medalong-miniapp.git

# 发测试环境：必须推 CNB 的 main（不是 GitHub）
git checkout main
git pull origin main          # 先和 GitHub 对齐，按你们习惯即可
git push cnb main             # 触发流水线：构建 → 推制品库 → SSH 轻量机 pull + compose up
```

推完到 CNB 打开该仓库的云原生构建，看 `build-and-deploy-test` 是否绿。
成功时轻量机 `http://<服务器>/health` 应返回 `{"status":"ok"}`。

没有 CNB 写权限就不要配 remote，发版交给有权限的人 `git push cnb main`。

## C. 不要做的事

| 不要 | 原因 |
| --- | --- |
| 把 `lighthouse.yml`、`cnb_ci_lighthouse`、`deploy/env/.env.test`、`deploy/env/.env.prod` 提交到本仓库 | 含 SSH 私钥和令牌，已在 `.gitignore` |
| 在本仓库里新建一份流水线密钥 | 密钥只放 `medalong-secrets`，由流水线 `imports` |
| 在 `deploy/compose/*.yml` 里写 `nginx:1.27-alpine` 这种 Docker Hub 短名 | 轻量机访问不了 Docker Hub，会超时。第三方镜像加到 `deploy/hub-images.list`，compose 写 `${IMAGE_REGISTRY}:<tag>` |
| 在 `.cnb.yml` 的 `settings.script` 里用 `$IMAGE` / `$TAG` | 插件会在 SSH 前把流水线里不存在的变量替换成空 |
| 改服务器 `/etc/docker/daemon.json` 当常规发版步骤 | 镜像应走 CNB 制品库；加速源只是兜底 |

服务器上的 `deploy/env/.env.test`（数据库、微信、AI Key 等）由运维放在机器上，**不入库**。
新成员一般不用改；要改数据库或密钥时找已有成员要 SSH，改服务器文件，不要 commit。

## D. 现有自动部署是怎么跑的（了解即可）

```
git push cnb main
  → CNB 构建 linux/amd64 镜像，推到 docker.cnb.cool/ai-home-care/medalong-miniapp:<短 sha>
  → 同时把 deploy/hub-images.list 里的第三方镜像（如 nginx）转存到同一制品库
  → SSH 到轻量机：git fetch/reset → docker login → pull → compose up
```

流水线定义在仓库根目录 `.cnb.yml`。密钥仓文件 `lighthouse.yml` 提供 `SSH_HOST` / `SSH_USER` /
`SSH_KEY` / `CNB_DEPLOY_TOKEN`（制品库拉取令牌必须在 **本代码仓** 创建，勾选制品库权限）。

首次装机、证书、回滚等运维步骤见下方 [部署](#部署) 和 [docs/deployment.md](docs/deployment.md)。

---

# 文件架构

```
medalong-miniapp/
├── backend/            Python 3.11 + FastAPI 服务端
├── frontend/           uni-app（Vue3 + Vite + TS）小程序端
├── db/                 建表约定（schema 走 Alembic，种子走 Python）
├── deploy/             部署编排与运维脚本
├── docs/               架构、API、部署文档
├── docker-compose.yml  本地开发依赖（MySQL / Redis / MinIO）
└── Makefile            常用命令入口
```

## backend/

```
backend/
├── pyproject.toml          依赖与工具配置（ruff / mypy / pytest）
├── .env.example            配置项清单（真实 .env 不入库）
├── Dockerfile              镜像构建（dev / prod 两个 target）
├── alembic.ini             迁移配置，首次执行 `alembic init` 后调整
├── migrations/versions/    迁移脚本，数据库结构的唯一权威来源
├── tests/{unit,integration}
└── app/
    ├── main.py             应用入口：装配 FastAPI、中间件、lifespan
    ├── core/               基础设施（配置、日志、鉴权、异常、限流、中间件）
    ├── db/                 ORM 基类、会话工厂、Redis 连接
    ├── models/             数据库表结构（SQLAlchemy）
    ├── schemas/            接口出入参契约（Pydantic）
    ├── api/v1/             路由层：URL、鉴权、参数校验
    ├── services/           业务编排，事务边界在这一层
    ├── ai/                 AI 能力抽象（LLM / ASR / TTS / 提示词）
    ├── realtime/           诊中 WebSocket 通道
    ├── workers/            异步与定时任务（arq）
    ├── utils/              纯函数工具：时间、分页、文本处理
    └── scripts/            一次性脚本：导入字典、数据修复
```

依赖方向单向：`api → services → models`，`services` 可用 `ai / realtime / db`，反向都不允许。

### models/ 与 schemas/ 的区别

两者字段常常长得像，但服务的对象完全不同，**不要合并、不要互相导入**。

`models/` 是**面向数据库**的表结构定义（SQLAlchemy ORM）：一个类对应一张表，关心列类型、
主外键、索引、唯一约束、级联删除、软删标记。它只在 `services` 和 `workers` 内部流转，
永远不直接返回给前端——否则加一个内部字段就会意外泄漏到接口上。

`schemas/` 是**面向前端**的接口契约（Pydantic）：负责入参校验、出参裁剪与脱敏、
FastAPI 文档生成。同一张表通常对应多个 schema，因为每个场景需要的字段不同：

```
PatientCreate    新建档案的入参，不含 id / 创建时间
PatientUpdate    编辑入参，字段全部可选
PatientDetail    详情出参，身份证脱敏为 3301****1234
PatientListItem  列表出参，只要姓名、年龄、慢病标签
```

一句话：**models 决定"数据怎么存"，schemas 决定"接口长什么样"**，
service 层负责在两者之间转换。表结构改了不一定影响接口，接口改了也不必动表。

### api/v1/ 放什么

一个功能页面（组）一个文件，只做四件事：定义 URL 与 HTTP 方法、声明鉴权与权限依赖、
用 schema 校验参数、调用 service 后返回 schema。

明确不放：业务分支判断、直接查数据库、`session.commit()`、调用 AI 供应商。
路由函数超过 10 行通常意味着业务逻辑写错了层。

规划的模块（详细接口清单见 [docs/api.md](docs/api.md)）：

```
hello.py        连通性自测，返回固定文本（已实现）
health.py       存活与就绪探针
auth.py         微信登录、token 刷新、手机号绑定
agreements.py   协议全文与授权记录（注册 9 步的协议部分，已实现）
users.py        我的资料、默认视角与字号偏好（已实现 GET /me、PUT /me/preferences）
families.py     家庭、成员角色、邀请与加入
patients.py     老人健康档案
visits.py       就诊记录主线
prepare.py      诊前：症状自述、AI 追问、科室建议、清单、问医生的问题
live.py         诊中：会话生命周期 + WebSocket 入口
summaries.py    诊后：总结生成、修订、导出、分享卡片
medications.py  用药计划与服药提醒
files.py        上传凭证、报告 OCR
```

### services/ 放什么

真正的业务逻辑都在这里，是唯一持有**事务边界**的一层：接收 session，跨表读写，
调用 `ai/`、`realtime/`、对象存储，投递 worker 任务，最后提交或回滚。

它不依赖 HTTP，所以同一段逻辑能被路由、定时任务、运维脚本共同复用——比如"生成诊后总结"
既被"结束会话"接口调用，也被补偿任务调用。

规划的模块与它们负责的规则：

```
auth_service.py        code2session、首次登录建号、双 token 签发
agreement_service.py   协议版本发布、同意/拒绝/撤回记录、必需协议与功能授权闸门
family_service.py      邀请有效性判定、名额条件更新、加入与重新加入（已实现）；角色权限矩阵、成员上限
patient_service.py     档案字段加密解密、按角色决定脱敏程度
visit_service.py       就诊状态机流转（draft → prepared → ongoing → summarized）
prepare_service.py     组装患者画像 → 调 LLM → 校验输出 → 落库；红旗症状判急诊
live_service.py        会话开关、音频流编排、转写落库、家属提示分发
summary_service.py     汇总转写 + 报告 OCR → 调 LLM → 拆结构化字段 → 生成用药计划
medication_service.py  用药计划展开为提醒时点、服药打卡、用药冲突检查
file_service.py        直传凭证签发、对象生命周期、OCR 任务投递
notify_service.py      微信订阅消息发送与失败重试
```

### ai/ 放什么

把 AI 能力收拢成一层，业务代码里**不出现任何供应商名字**。国内合规环境下换供应商
（讯飞 / 阿里 / 腾讯 / 自建）是高概率事件，换的时候只改这个目录。

```
ai/
├── base.py       三个 Protocol：LLMProvider / ASRProvider / TTSProvider
├── registry.py   按配置装配具体实现，提供 get_llm() / get_asr() / get_tts()
├── llm/          大语言模型适配器
├── asr/          语音识别适配器
├── tts/          语音合成适配器
└── prompts/      提示词模板与输出结构定义
```

**llm/** —— 文本理解与生成，是三个场景的大脑：诊前把老人的口语自述整理成结构化预问诊与
科室建议，诊中做医学名词的通俗解释，诊后把整段对话压成病历摘要与医嘱清单。
每个供应商一个文件（`openai_compatible.py`、`dashscope.py`、`mock.py`），共同职责是：
请求构造与流式响应、超时与重试、token 用量统计（成本要能按用户归因）、
强制 JSON 输出的校验与修复。`mock.py` 让本地开发和单测不花钱、不联网。

**asr/** —— 诊中实时语音转写，唯一的强实时链路。接收老人端上传的音频分片，
边收边出 partial 结果（家属端字幕要跟得上说话），一句话结束后给 final 结果落库。
除了供应商适配，这里要处理：采样率与编码转换（小程序录音格式和供应商要求常常不一致）、
静音与断句检测、供应商长连接的断线重连、以及说话人分离（区分医生与患者，直接影响摘要质量）。

**tts/** —— 语音合成，服务于"老人听得清"：把家属发来的提示、用药提醒、总结要点念出来。
关注点是语速放慢、音色选择（必要时方言）、以及对固定文案缓存合成结果避免重复计费。

**prompts/** —— 提示词与输出 schema 按场景分文件（`prepare.py` / `live.py` / `summary.py`），
连同 few-shot 示例、红旗症状规则、以及"AI 输出不构成诊断结论"的免责话术一起版本化管理。
提示词是产品效果的核心资产，改动要能 review、能回滚、能 A/B。

### realtime/ 放什么

诊中实时通道的**连接与消息路由**，只管"谁连着、消息发给谁"，不碰 AI 也不写业务落库
（那些委托给 `ai/asr` 与 `live_service`）。

```
realtime/
├── protocol.py            事件定义：上行 audio.chunk / hint.send，下行 subtitle.* / hint.push
├── connection_manager.py  单实例内的连接注册表、心跳、异常断开清理
├── room.py                房间成员与广播：一个诊中会话 = 一个房间
└── audio_pipeline.py      音频分片缓冲 → 交给 ASR → 转写结果分发
```

几个必须在这层解决的问题：多实例部署时家属和老人可能连在不同进程上，所以广播走
Redis Pub/Sub 而不是进程内字典；小程序切后台会断连，重连时按 `last_seq` 补发漏掉的字幕；
房间要限制家属观看人数与会话最长时长，防止长连接资源被占满。

### workers/ 放什么

耗时长、不该阻塞请求的活儿：诊后摘要生成（LLM 慢，结束会话后异步跑，完成推订阅消息）、
用药提醒定时扫描与推送、上传报告的 OCR、过期录音清理。任务只做编排与重试，
业务规则仍然复用 `services/`。

## frontend/

```
frontend/
├── package.json
└── src/
    ├── pages.json          页面路由与 tabBar（页面结构的唯一声明处）
    ├── manifest.json       小程序 appid 与权限声明
    ├── pages/              按功能划分，每个功能一个目录
    │     login/            微信登录、授权与隐私同意
    │     home/             首页：待办、进行中的就诊、今日服药
    │     patient/          老人档案的查看与编辑
    │     family/           家庭成员、邀请与角色管理
    │     prepare/          诊前：症状自述 → AI 追问 → 科室建议 → 清单 → 问题单
    │     visit/            诊中：老人端录音页、家属端字幕页、邀请页
    │     summary/          诊后：总结列表、总结详情、用药提醒
    │     profile/          我的：资料、关怀模式与字号、设置
    ├── api/                接口封装，与后端模块一一对应
    ├── store/              Pinia：用户态、当前就诊、实时会话
    ├── composables/        带生命周期的可复用逻辑：录音、WebSocket、语音播报、权限申请
    ├── components/         通用组件：大字按钮、字幕气泡、清单项、总结卡片
    ├── utils/              request 封装、鉴权拦截、时间与格式化
    ├── types/              TS 类型，与后端 schemas 对齐
    ├── styles/             主题变量、适老化字号与对比度
    └── static/             图标与图片
```

页面只做展示与交互；接口调用统一走 `api/`，跨页面状态放 `store/`，
录音与 WebSocket 这类需要 mount/unmount 管理的逻辑放 `composables/`。
适老化基线见 [frontend/README.md](frontend/README.md)。

## db/ —— 建表约定放这里

表结构只走 `backend/migrations/`（Alembic），种子数据只走 `make seed`（`app.scripts.seed`）。
本地 `make dev-up` 起的是空库，再 `make migrate` 建表；线上同样只跑迁移。
字符集、时区、`ngram_token_size` 在 `docker-compose.yml` 的 `command` 里给，线上由云数据库
参数组负责。主键、密文列、全文索引等写迁移时要遵守的约定见 [db/README.md](db/README.md)。

## deploy/ —— 部署脚本放这里

```
deploy/
├── compose/    docker-compose.test.yml / docker-compose.prod.yml
├── nginx/      medalong.test.conf / medalong.prod.conf
├── env/        .env.test.example / .env.prod.example（真实值不入库）
└── scripts/    bootstrap.sh 装机 · cnb_remote_deploy.sh 流水线远端发布
                deploy.sh 紧急发布 · remote_up.sh 服务器 pull+启动
                backup_db.sh 备份 · rollback.sh 回滚
```

CI 只调用 `deploy/scripts/` 里的脚本，不在流水线里内联业务命令，保证本地与 CI 执行路径一致。

## 一个请求穿过各层的样子

以"诊前提交症状自述"为例，能直观看出每层的边界：

```
pages/prepare/symptom.vue        用户口述/输入症状，点「下一步」
  → src/api/prepare.ts           POST /api/v1/prepare/{visit_id}/intake
    → api/v1/prepare.py          校验入参（schemas.prepare.IntakeRequest）、查权限依赖
      → services/prepare_service 取患者画像（models.Patient）、组装上下文
        → ai/prompts/prepare.py  渲染提示词
        → ai/llm/dashscope.py    调用模型，校验 JSON 输出
      ← 落库（models.VisitPreparation）、提交事务
    ← 返回 schemas.prepare.PrepareDetail
```

---

# 本地开发与验证

环境要求：Python ≥ 3.11、Node ≥ 20、npm（pnpm 也可，把命令里的 `npm` 换掉即可）。
以下流程已在 Python 3.13 + Node 24 上实测通过。
在根目录medalong-miniapp执行下列操作

## 1. 启动后端

```bash
cp backend/.env.example backend/.env   # 当前接口不读 .env，但后续要
make install                            # 建 backend/.venv 并装依赖
make backend                            # http://127.0.0.1:8000/docs
```

当前接口不依赖数据库，第一次跑通不用起 MySQL。

## 2. 验证后端

打开 http://127.0.0.1:8000/docs 手点，或者直接 curl：

```bash
curl http://127.0.0.1:8000/health
# {"status":"ok"}

curl http://127.0.0.1:8000/api/v1/hello
# {"code":0,"message":"ok","data":{"text":"welcome to MedAlong"}}

# 模拟云托管注入身份头，验证免鉴权读取逻辑
curl -H "X-WX-OPENID: oABC123456789" http://127.0.0.1:8000/api/v1/hello/whoami
# {"code":0,...,"data":{"from_wx_cloud":true,"openid":"oABC12***","source":null}}

# WebSocket 需要 ws 客户端，装了 websocat 的话
websocat ws://127.0.0.1:8000/api/v1/spike/ws/echo
# 连上先收到 {"type":"hello",...}；发 ping 回 pong；发任意 JSON 回 echo
```

## 3. 启动前端

```bash
make frontend-install   # npm install，首次约 2 分钟
make frontend           # 产物在 frontend/dist/dev/mp-weixin
```
需要先下载“微信开发者工具”，下载地址：https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html

用微信开发者工具「导入项目」选择 `frontend/dist/dev/mp-weixin`。
AppID `wxb2b01ae53b9f7328` 已写在 `frontend/src/manifest.json` 的 `mp-weixin.appid`。
后端服务选“不使用云服务”，开发模式选“小程序”。
「详情 → 本地设置」勾选**不校验合法域名、web-view（业务域名）、TLS 版本以及 HTTPS 证书**，
否则 `127.0.0.1` 或云服务器 IP 都会被拦。

连哪台后端由 `frontend/.env.development` 的 `VITE_API_BASE_URL` 决定，**默认本机**，见下一节。

## 小程序联调：本机 / 腾讯云

地址写在 `frontend/.env.development`。默认启用本机；腾讯云轻量机公网 IP 已写在注释里，验收时再打开。
`VITE_API_MODE` 保持 `direct`。不要用 `cloudrun`（那是微信云托管，不是这台轻量机）。
改 `.env.*` 后必须重新 `make frontend`。

### 怎么选

| 目的 | 连哪里 | 配置 |
| --- | --- | --- |
| 改前端、改接口、日常开发 | 本机 FastAPI | `VITE_API_BASE_URL=http://127.0.0.1:8000`（默认，勿改） |
| 真机预览，后端仍在自己电脑 | 电脑局域网 IP | 改成 `http://192.168.x.x:8000`，手机和电脑同一 Wi-Fi |
| 确认流水线已经部署成功 | 腾讯云轻量机 | 注释掉本机那行，打开 `http://124.221.173.153` |
| 缺 MySQL / Redis / MinIO | 仍用本机后端 | 不要为此去连云，跑 `make dev-up`（见下） |

日常写代码用本机：快、能断点、不污染测试数据。云上后端适合验收部署，不适合当默认开发环境。

当前 `GET /health`、`GET /api/v1/hello` **还不需要数据库**，只起 FastAPI 就能联调。

### 本机联调（默认）

1. `make backend`，确认 http://127.0.0.1:8000/health 返回 `{"status":"ok"}`
2. `frontend/.env.development` 保持 `VITE_API_BASE_URL=http://127.0.0.1:8000`
3. `make frontend`，开发者工具导入 `frontend/dist/dev/mp-weixin`，勾选不校验合法域名
4. 打开 `pages/hello`，点「调用 GET /api/v1/hello」，应显示 `welcome to MedAlong`

### 本机需要数据库时

本地有这些组件，在 `docker-compose.yml` 里，不是「只能用云上的库」：

```bash
make dev-up      # 起 MySQL / Redis / MinIO
make migrate     # 建表（接入数据库之后）
```

小程序仍然连 `http://127.0.0.1:8000`。`backend/.env` 里的 `DATABASE_URL` / `REDIS_URL` 指向本机 compose。

### 连腾讯云验收部署

轻量机公网 IP：**124.221.173.153**。

1. 先确认云上服务活着（不经过小程序）：

   ```bash
   curl http://124.221.173.153/health
   # {"status":"ok"}
   ```

2. 编辑 `frontend/.env.development`：注释掉本机那行，打开腾讯云那行：

   ```
   # VITE_API_BASE_URL=http://127.0.0.1:8000
   VITE_API_BASE_URL=http://124.221.173.153
   ```

3. 重新 `make frontend`，开发者工具同样勾选不校验合法域名。

**现在这样还调不通 `/api/`。** 云上 Nginx 只在 HTTP 80 放行 `/health`，其它路径会 301 到 HTTPS；
证书是自签或占位域名，小程序对 HTTPS 很严。所以：

| 场景 | 怎么测 | 现在行不行 |
| --- | --- | --- |
| 服务是否部署成功 | `curl http://124.221.173.153/health` | 可以 |
| 开发者工具调 `/api/v1/hello` 打到云上 | HTTP 公网 IP | 会被 301 到 HTTPS，基本失败 |
| 真机 / 体验版连云 | 已备案 HTTPS 域名，并配到小程序后台 request / socket 合法域名 | 没有域名先不要走真机连云 |

测完请改回本机地址并再跑一次 `make frontend`，避免下次默认打到云上。

### 真机预览（后端在本机）

把 `VITE_API_BASE_URL` 改成电脑局域网 IP（如 `http://192.168.1.10:8000`），手机和电脑同一网络，
重新 `make frontend`。这和连腾讯云是两回事。

## 5. 页面验证

**`pages/hello/index`（接口联调）**：点「调用 GET /api/v1/hello」，下方文本框显示
`welcome to MedAlong` 即前后端链路打通。第二个按钮验证云托管免鉴权，直连模式下会提示
「未走云托管调用」，这是正常的。

**`pages/spike/index`（长连接压测）**：点「开始压测」后按真实码率发流量（每 200ms 一个
6KB 分片，10 秒心跳），页面实时显示断开次数、close code、丢包与往返延迟。
跑法与通过标准见 [docs/spike-websocket.md](docs/spike-websocket.md)。

---

# 构建与测试

改完代码、提交前用这一套。命令都从仓库根目录跑，依赖走 `backend/.venv` 和 `frontend/node_modules`，不要用全局 Python / 全局 `pytest`。

```bash
make check    # 一键：后端 lint + 测试，前端类型检查 + 生产构建
```

`make check` 等价于依次执行 `make lint`、`make test`、`make frontend-check`、`make frontend-build`。任何一步非零退出都算失败。

## 后端

先确保已经 `make install`（生成 `backend/.venv`）。

| 命令 | 做什么 | 通过标准 |
| --- | --- | --- |
| `make lint` | `ruff format --check` + `ruff check` + `mypy app` | 格式、规则、类型都零报错 |
| `make test` | `pytest -q` | 全部绿（当前 6 条：hello 4 + spike 2） |
| `make fmt` | 自动格式化，不跑测试 | 仅在 lint 报格式问题时用 |

对应的底层命令（调试单文件时用）：

```bash
cd backend
.venv/bin/ruff format --check app tests
.venv/bin/ruff check app tests
.venv/bin/mypy app
.venv/bin/pytest -q
.venv/bin/pytest tests/test_hello.py -q    # 只跑某一个文件
```

本机实测：`ruff` / `mypy` 通过，`6 passed`。

## 前端

先确保已经 `make frontend-install`。

| 命令 | 做什么 | 产物 / 通过标准 |
| --- | --- | --- |
| `make frontend-check` | `vue-tsc --noEmit` | 零类型错误 |
| `make frontend` | 开发编译并监听 | `frontend/dist/dev/mp-weixin`，导入开发者工具联调 |
| `make frontend-build` | 生产构建 | `frontend/dist/build/mp-weixin`，上传体验版 / 正式版 |

开发包和生产包目录不同：日常调试用 `dist/dev`，提审和云托管联调用 `dist/build`。改 `.env.*` 后必须重新跑对应命令，环境变量是编译期注入的。

本机实测：`vue-tsc` 通过，`uni build -p mp-weixin` 输出 `DONE  Build complete.`，产物约 132KB，含 `pages/hello` 与 `pages/spike`。

## 建议节奏

1. 改后端：`make fmt` → `make lint` → `make test` → 必要时 `make backend` 手点 `/docs`
2. 改前端：`make frontend-check` → `make frontend` → 开发者工具里点页面
3. 准备提交或准备部署：`make check`

## 常见问题

| 现象 | 原因与处理 |
| --- | --- |
| 请求报「网络不可用」 | 后端没起，或开发者工具没勾「不校验合法域名」 |
| 真机能开页面但请求失败 | `VITE_API_BASE_URL` 还是 `127.0.0.1`，要换成局域网 IP |
| 小程序连腾讯云调 `/api/` 失败 | 云上 80 端口只放行 `/health`，`/api/` 会跳 HTTPS；先 `curl http://124.221.173.153/health` 验收部署 |
| 云托管模式报「仅微信小程序可用」 | 当前测试环境是轻量机，把 `VITE_API_MODE` 保持 `direct` |
| WebSocket 连上就断 | 检查心跳是否在发；云托管空闲 60s 会被网关断开 |
| 改了 `.env` 不生效 | uni-app 的环境变量在编译期注入，要重启 `make frontend` |

接入数据库之后再执行：

```bash
cd backend && alembic init -t async migrations   # 首次生成 alembic.ini 与 migrations/env.py
make dev-up && make migrate                      # 起 MySQL/Redis/MinIO 并建表
```

---

# 部署

**结论：用 Docker，先上微信云托管，实时语音上线前先跑完长连接尖刺验证。**
完整清单见 [docs/deployment.md](docs/deployment.md)，这里只放要点。

用 Docker 的理由是腾讯云上可选的托管形态（云托管、TKE、Serverless 容器）交付单位都是镜像，
不用容器就只剩「CVM 手工装环境 + systemd」这条路；镜像还能锁死音频与 AI SDK 的运行环境，
回滚就是换一个 tag。`backend/Dockerfile` 已经是 dev / prod 两个 target。

| 方案 | 适合阶段 | 主要代价 |
| --- | --- | --- |
| 微信云托管（推荐起步） | MVP / 内测 | WebSocket 空闲 60s 即断，需 10s 心跳 |
| 轻量服务器 / CVM + Compose | 核心功能求稳 | 证书、备案、监控、扩容自己扛 |
| TKE | 多服务多环境之后 | 现阶段纯负担 |
| 云函数 SCF | 不适用 | 长连接 + 流式 ASR 撑不住 |

选云托管起步的关键原因是**备案**：它的默认域名能被小程序直接调用，不用买域名、不用 ICP 备案、
不用配证书。走 CVM 则要求 `request` 域名必须是已备案的 HTTPS 域名，没备案会卡两三周。

## 方案 A：微信云托管
1. 控制台新建服务（如 `medalong-backend`），部署方式选**代码仓库自动构建**，
   Dockerfile 指向 `backend/Dockerfile`，构建目标 `prod`
2. 服务设置：监听端口与镜像的 `PORT` 一致（默认 8000）、健康检查路径 `/health`、
   环境变量按 `backend/.env.example` 填、`WEB_CONCURRENCY` 保持 1
3. 前端 `.env.production` 设 `VITE_API_MODE=cloudrun`，填环境 ID 与服务名，
   `make frontend-build` 后上传体验版
4. 数据库：用云托管内置的 MySQL，或单独买 TencentDB for MySQL（双节点 + InnoDB），
   与云托管选同地域同 VPC 同子网，安全组放通 3306，服务里开启「私有网络」走内网地址
5. **关掉公网出口后必须在 VPC 里配 NAT 网关**，否则调不到外部 AI 供应商
6. arq worker 会被缩容到 0 导致用药提醒不推送，单独建 worker 服务并把最小实例数设为 ≥1

缺点：只支持短连接，不支持长连接，比如“诊中 90 分钟语音 + 家属字幕”。不能很好的支持python FastAPI框架

## 方案 B：轻量服务器 + CNB 自动部署（当前测试环境）

日常发版见 [新成员上手](#新成员上手)：**`git push cnb main`**。下面这些是**装机/改密钥时**才做，新成员默认不用做。

```bash
# 装机（一次性；当前测试机代码目录是 /home/ubuntu/medalong）
scp deploy/scripts/bootstrap.sh $DEPLOY_HOST:/tmp/
ssh $DEPLOY_HOST bash /tmp/bootstrap.sh test    # 脚本默认目录 /opt/medalong-test，按实际路径调整

# 应用配置只放服务器，勿入库
cp deploy/env/.env.test.example deploy/env/.env.test
# IMAGE_REGISTRY 必须是：docker.cnb.cool/ai-home-care/medalong-miniapp
scp deploy/env/.env.test ubuntu@<主机>:/home/ubuntu/medalong/deploy/env/.env.test

# 正式 HTTPS（小程序要求备案域名）。没有证书时流水线会生成自签，仅供本机探活
ssh $DEPLOY_HOST certbot certonly --standalone -d test-api.example.com
```

密钥仓 `ai-home-care/medalong-secrets` 的 `lighthouse.yml` 需要：`SSH_HOST`、`SSH_USER`、`SSH_KEY`、
`CNB_DEPLOY_TOKEN`（在 **medalong-miniapp** 创建，授权范围勾选制品库）。`.cnb.yml` 通过 `imports` 引用。

紧急发布 / 回滚（不走流水线时）：

```bash
bash deploy/scripts/deploy.sh test latest
bash deploy/scripts/rollback.sh test <tag>
```

Nginx 已对 `/api/v1/live/ws/` 关闭缓冲并把超时放到 3600s，见 `deploy/nginx/medalong.test.conf`。
正式给小程序用需要备案域名；探活 `GET /health` 走 HTTP 80，不依赖证书。

## 方案 C：CloudBase云托管
缺点：

结论：选择。测试阶段


## 上线前必须确认

- [ ] `SECRET_KEY`、`FIELD_ENCRYPTION_KEYS` 是随机值且与测试环境不同
- [ ] 长连接实测 30 分钟不断，尖刺验证结论已归档
- [ ] 数据库自动备份已开启并演练过恢复
- [ ] 走方案 B 时，小程序后台的 `request` 与 `socket` 合法域名都已配置
- [ ] 日志中无手机号、身份证、openid 明文
- [ ] 尖刺验证代码已删除（`app/api/v1/spike.py` 与 `pages/spike/`）

---

## 合规提醒

本项目处理健康与个人敏感信息，落地前必须完成：小程序医疗类目资质、用户知情同意与录音授权、
数据加密存储与最小化留存、AI 输出「非诊断结论」免责声明、就诊录音的院方合规确认。
