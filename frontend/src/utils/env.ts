/**
 * 运行环境配置。
 *
 * 两种接入后端的方式，由 VITE_API_MODE 切换：
 * - cloudrun：走微信云托管，用 wx.cloud.callContainer / connectContainer 调用。
 *   网关自动注入 X-WX-OPENID，且不需要备案域名与证书。
 * - direct：直连 HTTP/WS 地址，用于 H5 调试与自建域名部署。
 */

export type ApiMode = 'cloudrun' | 'direct'

export const API_MODE = ((import.meta.env.VITE_API_MODE as string) || 'direct') as ApiMode

export const API_PREFIX = '/api/v1'

/** direct 模式下的后端地址，如 http://192.168.1.10:8000 */
export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL as string) || 'http://127.0.0.1:8000'

/** cloudrun 模式下的云托管环境 ID 与服务名 */
export const WX_CLOUD_ENV = (import.meta.env.VITE_WX_CLOUD_ENV as string) || ''
export const WX_CLOUD_SERVICE = (import.meta.env.VITE_WX_CLOUD_SERVICE as string) || ''

export const isCloudRun = API_MODE === 'cloudrun'

/**
 * Mock 开关（统一入口）：默认 true，页面/Store 走各 api 模块返回的本地演示数据。
 * 切换到真实后端：在 .env.* 里设 VITE_USE_MOCK=false，
 * 并确认 VITE_API_MODE 与 VITE_API_BASE_URL / VITE_WX_CLOUD_ENV 已指向后端。
 */
export const USE_MOCK = (import.meta.env.VITE_USE_MOCK as string) !== 'false'

/** direct 模式下把 http(s) 换成 ws(s)，拼出 WebSocket 地址 */
export function toWsUrl(path: string): string {
  return `${API_BASE_URL.replace(/^http/, 'ws')}${API_PREFIX}${path}`
}

let cloudInited = false

/** 取云托管 SDK，顺带完成一次性 init；基础库过低时抛出可读错误 */
export function getCloud(): WxCloud {
  const cloud = typeof wx === 'undefined' ? undefined : wx.cloud
  if (!cloud) throw new Error('当前环境不支持云托管调用，微信基础库需 2.21.1 及以上')
  if (!cloudInited) {
    cloud.init({ env: WX_CLOUD_ENV })
    cloudInited = true
  }
  return cloud
}
