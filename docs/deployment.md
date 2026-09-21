# 部署

## 选型结论

**用 Docker，先上微信云托管，实时语音上线前先做长连接尖刺验证。**

用 Docker 的理由不是时髦：腾讯云上可选的托管形态（云托管、TKE、Serverless 容器）交付单位
都是镜像，不用容器就只剩「CVM 手工装环境 + systemd」这条最原始的路；这个项目依赖不轻
（音频处理、ASR SDK），镜像能锁死运行环境，回滚就是换一个 tag。

| 方案 | 适合阶段 | 主要代价 |
| --- | --- | --- |
| 微信云托管（推荐起步） | MVP / 内测 | WebSocket 网关空闲 60s 即断，需 10s 心跳 |
| 轻量服务器 / CVM + Compose | 核心功能求稳、成本可控 | 证书、备案、监控、扩容自己扛 |
| TKE | 多服务多环境之后 | 现阶段纯负担 |
| 云函数 SCF | 不适用 | 长连接 + 流式 ASR 撑不住 |

云托管起步的最大红利是**备案**：它的默认域名可被小程序直接调用，不需要买域名、不需要
ICP 备案、不需要自己配证书。走 CVM 路线时微信要求 `request` 域名必须是已备案的 HTTPS 域名，
没有备案好的域名会卡住两三周。

落地顺序：先用 `pages/hello/index` 打通云托管链路 → 跑
[长连接尖刺验证](spike-websocket.md) → 按实测结果决定全量上云托管还是拆分部署。

## 方案 A：微信云托管

### 一次性配置

1. 控制台新建服务（如 `medalong-backend`），部署方式选**代码仓库自动构建**，Dockerfile 用
   `backend/Dockerfile`，构建目标 `prod`。
2. 服务设置里对齐这几项：
   - 监听端口与镜像的 `PORT` 一致（默认 8000）
   - 健康检查路径 `/health`
   - 环境变量按 `backend/.env.example` 填，`WEB_CONCURRENCY` 保持 1，横向扩容交给实例数
3. 前端 `.env.production` 设 `VITE_API_MODE=cloudrun`，填环境 ID 与服务名。

### 数据库与网络

本项目用 MySQL 8.0，可以直接用云托管内置的 MySQL，或单独买 TencentDB for MySQL
（双节点一主一备 + InnoDB，测试期单节点也够）：

- 数据库与云托管选**同地域、同 VPC、同子网**，安全组放通 TCP 3306
- 在服务设置里开启「私有网络」并绑定该 VPC，代码用内网地址连接
- **关掉公网出口后必须在 VPC 里配 NAT 网关**，否则调用外部 AI 供应商的请求出不去
- Redis 同理，用 VPC 内的云数据库 Redis

### 常驻 worker

arq worker 会被缩容到 0，导致用药提醒不推送。两个办法：单独建一个 worker 服务并把最小实例数
设为 ≥1，或者改用云托管的定时触发器去调一个内部接口。前者简单，后者省钱。

### WebSocket 注意事项

- 只支持 wss；小程序侧用 `wx.cloud.connectContainer`，基础库需 ≥ 2.21.1
- 空闲 60 秒会被网关关闭，客户端每 10 秒发心跳（`frontend/src/utils/socket.ts` 已实现）
- 平台健康检查会尝试建连，正常 WS 请求带 `Connection: Upgrade` 头，可据此区分
- 断线重连按 `last_seq` 补发，把重连当正常流程而不是异常

## 方案 B：轻量服务器 / CVM + Docker Compose

需要一个已备案的域名。仓库里的脚本就是这条路。

```bash
# 1. 服务器装机（一次性；test / prod 目录分开，可同机也可分机）
scp deploy/scripts/bootstrap.sh $DEPLOY_HOST:/tmp/
ssh $DEPLOY_HOST bash /tmp/bootstrap.sh test    # 或 prod

# 2. 配置环境变量（IMAGE_REGISTRY 填 CNB 制品库地址，见下方「路线二」）
cp deploy/env/.env.test.example deploy/env/.env.test   # 填真实值，勿入库
scp deploy/env/.env.test $DEPLOY_HOST:/opt/medalong-test/env/

# 3. 申请证书（小程序要求 HTTPS/WSS）
ssh $DEPLOY_HOST certbot certonly --standalone -d test-api.example.com

# 4. 同步编排（首次必须；之后改 compose/nginx 再跑）
bash deploy/scripts/sync_config.sh test
```

日常发版走 **CNB 流水线**（push `main` → test，push `prod` → 生产）。本机紧急发布：

```bash
bash deploy/scripts/deploy.sh test latest   # 同步编排 → 服务器 pull → 备份 → 迁移 → 重启
bash deploy/scripts/migrate.sh test         # 只补迁移
bash deploy/scripts/rollback.sh test <tag>  # 回滚镜像
```

test 与 prod 不要共用数据库、Redis DB、对象存储桶和加解密密钥。同机部署时 `DEPLOY_PATH` 必须不同；80/443 冲突则分到两台机器，或只跑其中一个环境。

## 路线二：CNB 构建 + 轻量服务器拉取

流水线在云端 `docker build` 推到 CNB 制品库，再用 `tcloud-cmd` 调 TAT 在轻量机上 `docker compose pull && up`。

### IMAGE_REGISTRY 怎么填

它是**完整镜像名，不含 tag**，必须和流水线里这行一致：

```text
${CNB_DOCKER_REGISTRY}/${CNB_REPO_SLUG_LOWERCASE}
```

第一次跑构建任务时看日志里的 `IMAGE_REGISTRY=...`，原样写进服务器上的 `.env.test` / `.env.prod`，例如：

```text
IMAGE_REGISTRY=docker.cnb.cool/your-org/medalong-miniapp
IMAGE_TAG=latest
```

compose 会拼成 `docker.cnb.cool/your-org/medalong-miniapp:abc1234`。不要再加 `/medalong-backend`。

若改推腾讯云 TCR，则改成 `ccr.ccs.tencentyun.com/<命名空间>/medalong-backend`，并在 `.cnb.yml` 构建阶段加 `docker login` TCR；轻量机走内网域名拉取。

### 一次性操作（控制台 + 本机）

1. 轻量服务器开通 **自动化助手 TAT**（实例详情里启用，免费）。
2. 腾讯云 CAM 建 API 密钥，授权 TAT 的 `RunCommand` / `DescribeInvocationTasks`（以及读取该轻量实例）。
3. CNB 仓库 → 设置 → 密钥，添加：
   - `TCLOUD_SECRET_ID` / `TCLOUD_SECRET_KEY`
   - `LIGHTHOUSE_REGION`（如 `ap-guangzhou`）
   - `LIGHTHOUSE_INSTANCE_ID_TEST`（`lhins-xxxxxxxx`；CVM 则是 `ins-xxxxxxxx`）
   - `LIGHTHOUSE_INSTANCE_ID_PROD`（与 test 同机就填同一个）
4. CNB 访问令牌（制品库只读）写入服务器 `.env` 的 `REGISTRY_USER` / `REGISTRY_PASSWORD`，否则 `docker pull` 私有镜像会 401。
5. 提交并 push `.cnb.yml`；push `main` 后看流水线是否构建、TAT 是否在服务器执行 `remote_up.sh`。

编排文件不会随镜像自动更新：改了 `deploy/compose` 或 nginx 后，本机再跑一次 `sync_config.sh`。

## 环境规划

| 环境 | 用途 | 数据库 | 说明 |
| --- | --- | --- | --- |
| local | 本机开发 | docker compose 起的 MySQL | AI 供应商用 mock，不产生费用 |
| test | 联调与小程序体验版 | 云数据库（低配，独立库） | 真 AI Key，脱敏数据 |
| prod | 正式版 | 云数据库（高可用 + 备份） | 变更必须走发布脚本 |

## 日志

应用日志落在服务器硬盘上，不依赖外部日志服务。格式、字段与本地用法见
[backend/README.md 的「日志」](../backend/README.md#日志)。

- 落盘位置：容器内 `/app/logs`，compose 挂到 `$DEPLOY_PATH/logs`（test 默认
  `/opt/medalong-test/logs`，prod `/opt/medalong/logs`），容器重建不丢。
- 文件：`app.<容器名>.log` 全量、`error.<容器名>.log` 只收 WARNING 以上。每天切分，
  默认留 14 天（`LOG_RETENTION_DAYS`）。带容器名是因为多副本写同一个文件会在切分那一刻
  互相抢，丢掉整天的日志。
- 目录属主必须是 uid `10001`（镜像里的 `appuser`），否则容器写不进去。`bootstrap.sh` 与
  `remote_up.sh` 都会自动建好并 `chown`。
- 容器 stdout 仍由 docker 的 json-file driver 收（`bootstrap.sh` 里限 100m × 5），
  `docker compose logs` 看的是这一份。

```bash
# 最近 50 条接口调用
tail -n 50 /opt/medalong/logs/app.*.log | jq -c '{ts,user_id,method,path,status,code,duration_ms}'
# 某个用户今天做了什么
grep '"user_id": 123' /opt/medalong/logs/app.*.log | jq .
# 前端报错时把响应头 X-Request-Id 贴过来，一条日志定位到底
grep '前端给的 request_id' /opt/medalong/logs/app.*.log | jq .
# 只看出错
tail -f /opt/medalong/logs/error.*.log
```

磁盘吃紧时先降 `LOG_RETENTION_DAYS`，再考虑 `LOG_REQUEST_BODY=false`（关掉后写接口只剩 URL
和查询参数，排查会变瞎，不建议）。

## 小程序端发布

1. `make frontend-build` 生成 `frontend/dist/build/mp-weixin`
2. 微信开发者工具导入并上传，后台提交审核
3. 走方案 B（自建域名）时，后台的 `request` 与 `socket` 合法域名都要加上 API 域名，
   否则诊中 WebSocket 连不上；走云托管则不需要配域名
4. 订阅消息模板（用药提醒、总结生成完成）需提前申请并把模板 ID 填进环境变量

## 上线检查清单

- [ ] `SECRET_KEY`、`FIELD_ENCRYPTION_KEYS` 已用随机值，且与测试环境不同
- [ ] 数据库自动备份已开启，并演练过一次恢复
- [ ] 长连接实测 30 分钟不断（尖刺验证结论已归档）
- [ ] AI 接口限流阈值与供应商配额匹配，超限有兜底文案
- [ ] 录音留存策略与用户授权文案一致，过期清理任务已生效
- [ ] 日志中无手机号、身份证、openid 明文（新增敏感字段时同步加进
      `app/core/logging.py` 的 `_SENSITIVE_KEY_PARTS`）
- [ ] `$DEPLOY_PATH/logs` 属主是 uid 10001，服务起来后文件在长（`ls -l` 看时间戳）
- [ ] 健康检查、错误率、AI 调用耗时已接入监控告警
- [ ] 尖刺验证代码已删除（`spike.py` 与 `pages/spike/`）
