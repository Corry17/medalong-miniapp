/**
 * 统一请求封装：拼地址、带鉴权头、转换字段命名、解包后端的 { code, message, data } 响应体。
 *
 * 线上 JSON 是 snake_case，页面类型是 camelCase，两边在这里互转，调用方不感知。
 * 业务失败（code != 0）抛 ApiError，带上后端错误码，便于调用方区分 40100 之类的分支。
 */

import {
  API_BASE_URL,
  API_PREFIX,
  WX_CLOUD_ENV,
  WX_CLOUD_SERVICE,
  getCloud,
  isCloudRun
} from '@/utils/env'
import { authHeader, clearToken } from '@/utils/auth'
import { keysToCamel, keysToSnake } from '@/utils/case'

export const CODE_UNAUTHORIZED = 40100

export interface ApiEnvelope<T> {
  code: number
  message: string
  data: T | null
}

export interface RequestOptions {
  url: string
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE'
  data?: Record<string, unknown>
}

export class ApiError extends Error {
  constructor(
    readonly code: number,
    message: string
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

function unwrap<T>(statusCode: number, body: unknown): T {
  const envelope = body as ApiEnvelope<T> | null
  if (statusCode === 401 || envelope?.code === CODE_UNAUTHORIZED) {
    // token 过期或失效：本地态先清掉，再由页面引导重新登录
    clearToken()
    throw new ApiError(CODE_UNAUTHORIZED, envelope?.message || '登录已过期')
  }
  if (statusCode !== 200) throw new ApiError(statusCode, `网络异常（${statusCode}）`)
  if (!envelope || envelope.code !== 0) throw new ApiError(envelope?.code ?? -1, envelope?.message || '请求失败')
  return keysToCamel<T>(envelope.data)
}

/** 请求体转成线上格式：camelCase → snake_case，并去掉 undefined 字段 */
function toWire(data?: Record<string, unknown>): Record<string, unknown> | undefined {
  if (!data) return undefined
  const pruned: Record<string, unknown> = {}
  for (const [key, value] of Object.entries(data)) if (value !== undefined) pruned[key] = value
  return keysToSnake(pruned) as Record<string, unknown>
}

export function request<T>(options: RequestOptions): Promise<T> {
  const method = options.method ?? 'GET'
  const path = `${API_PREFIX}${options.url}`
  const data = toWire(options.data)

  if (isCloudRun) {
    return new Promise<T>((resolve, reject) => {
      try {
        getCloud().callContainer({
          config: { env: WX_CLOUD_ENV },
          path,
          method,
          header: { 'X-WX-SERVICE': WX_CLOUD_SERVICE, 'content-type': 'application/json' },
          data,
          timeout: 15000,
          success: (res) => {
            try {
              resolve(unwrap<T>(res.statusCode, res.data))
            } catch (err) {
              reject(err)
            }
          },
          fail: (err) => reject(new Error(err.errMsg || '云托管调用失败'))
        })
      } catch (err) {
        reject(err)
      }
    })
  }

  return new Promise<T>((resolve, reject) => {
    uni.request({
      url: `${API_BASE_URL}${path}`,
      method,
      data,
      timeout: 15000,
      header: { 'Content-Type': 'application/json', ...authHeader() },
      success: (res) => {
        try {
          resolve(unwrap<T>(res.statusCode, res.data))
        } catch (err) {
          reject(err)
        }
      },
      fail: (err) => reject(new Error(err.errMsg || '网络不可用，请检查后端是否已启动'))
    })
  })
}
