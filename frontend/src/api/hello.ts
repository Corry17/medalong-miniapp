import { request } from '@/utils/request'

export interface HelloData {
  text: string
}

export interface WhoAmIData {
  from_wx_cloud: boolean
  openid: string | null
  source: string | null
}

/** 连通性自测：GET /api/v1/hello */
export function fetchHello() {
  return request<HelloData>({ url: '/hello' })
}

/** 验证云托管免鉴权链路：GET /api/v1/hello/whoami，通过时能拿到 openid 前缀 */
export function fetchWhoAmI() {
  return request<WhoAmIData>({ url: '/hello/whoami' })
}
