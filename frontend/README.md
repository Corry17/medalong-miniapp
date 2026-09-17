# 前端（uni-app 小程序端）

目录骨架已建好（见 [根 README 的「文件架构」](../README.md#文件架构)）。

## 运行、构建与检查

在仓库根目录：

```bash
make frontend-install    # npm install
make frontend            # 开发编译，产物 dist/dev/mp-weixin，导入微信开发者工具
make frontend-check      # vue-tsc --noEmit
make frontend-build      # 生产包，产物 dist/build/mp-weixin
```

提交前建议跑根目录的 `make check`（含前端类型检查和生产构建）。
流程说明见 [根 README 的「构建与测试」](../README.md#构建与测试)。

`src/manifest.json` 的 `mp-weixin.appid` 已填 `wxb2b01ae53b9f7328`。

## 两种后端接入方式

由 `.env.*` 里的 `VITE_API_MODE` 切换，封装在 `src/utils/env.ts`：

- `direct`：直连 `VITE_API_BASE_URL`。默认本机 `http://127.0.0.1:8000`；验收腾讯云时用注释里的
  `http://124.221.173.153`。步骤见 [根 README「小程序联调」](../README.md#小程序联调本机--腾讯云)。
  连本机或云 IP 时，开发者工具都要勾选**不校验合法域名**。
- `cloudrun`：走微信云托管。当前测试环境是轻量机，不要用这个模式。

## 已实现的页面

`pages/hello/index` 联调自测：调 `GET /api/v1/hello` 显示返回文本，另一个按钮验证云托管
免鉴权是否生效。它示范了本项目的调用分层：

```
pages/hello/index.vue    只管交互与展示
  → api/hello.ts         接口定义与返回类型
    → utils/request.ts   拼地址、解包 { code, message, data }、统一抛错
```

`pages/spike/index` 长连接压测：验证平台能否扛住 90 分钟诊中会话，
跑法与通过标准见 [docs/spike-websocket.md](../docs/spike-websocket.md)。**验证完删掉这一页**，
但 `utils/socket.ts`（心跳 + 指数退避重连）要留下，诊中字幕会直接复用。

## 页面划分

| 目录 | 页面 | 说明 |
| --- | --- | --- |
| `src/pages/login/` | 登录授权 | 微信登录、隐私政策与录音授权同意 |
| `src/pages/home/` | 首页 | 进行中的就诊、待办、今日服药 |
| `src/pages/patient/` | 老人档案 | 基础信息、慢病、过敏史、长期用药 |
| `src/pages/family/` | 家庭成员 | 邀请家人、角色与称谓管理 |
| `src/pages/prepare/` | 诊前准备 | 症状自述 → AI 追问 → 科室建议 → 携带清单 → 问医生的问题 |
| `src/pages/visit/` | 诊中陪伴 | 老人端录音页、家属端实时字幕页、邀请家人页 |
| `src/pages/summary/` | 诊后总结 | 总结列表、总结详情、用药提醒 |
| `src/pages/profile/` | 我的 | 资料、关怀模式与字号、设置 |

页面注册在 `src/pages.json`（由模板生成后按上表补齐），tabBar 建议只放
首页 / 就诊 / 总结 / 我的四项，减少老人操作负担。

## 适老化基线

- 正文字号不小于 32rpx，关键操作按钮高度不小于 96rpx，支持全局字号放大。
- 对比度达到 WCAG AA；不依赖颜色单独表达状态。
- 关键页面提供语音播报（诊中提示、用药提醒、总结要点）。
- 录音、定位等权限申请前先用大字弹窗解释用途。
