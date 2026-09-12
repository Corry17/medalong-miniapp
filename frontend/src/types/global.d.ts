/**
 * 平台与构建期的全局类型声明。
 *
 * @dcloudio/types 只覆盖 uni.* API，微信云托管的 wx.cloud.* 不在其中，
 * 这里按实际用到的能力做最小声明——同时也等于显式记录了我们依赖的平台接口。
 */

interface WxCloudCallResult {
  statusCode: number
  data: unknown
  errMsg?: string
}

interface WxCloudSocketTask {
  onOpen: (cb: () => void) => void
  onMessage: (cb: (res: { data: string | ArrayBuffer }) => void) => void
  onClose: (cb: (res: { code?: number; reason?: string }) => void) => void
  onError: (cb: (res: { errMsg?: string }) => void) => void
  send: (options: { data: string | ArrayBuffer }) => void
  close: (options?: { code?: number; reason?: string }) => void
}

interface WxCloud {
  init: (options: { env: string }) => void
  /** 免鉴权 HTTP 调用，网关会注入 X-WX-OPENID */
  callContainer: (options: {
    config: { env: string }
    path: string
    method?: string
    header?: Record<string, string>
    data?: unknown
    timeout?: number
    success?: (res: WxCloudCallResult) => void
    fail?: (err: { errMsg?: string }) => void
  }) => void
  /** WebSocket 连接，需基础库 2.21.1 及以上 */
  connectContainer: (options: {
    config: { env: string }
    service: string
    path: string
  }) => Promise<{ socketTask: WxCloudSocketTask }>
}

declare const wx: { cloud?: WxCloud }

interface ImportMetaEnv {
  readonly VITE_API_MODE?: string
  readonly VITE_API_BASE_URL?: string
  readonly VITE_WX_CLOUD_ENV?: string
  readonly VITE_WX_CLOUD_SERVICE?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
