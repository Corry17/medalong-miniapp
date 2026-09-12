/**
 * 统一请求封装：拼地址、解包后端的 { code, message, data } 响应体。
 * 业务代码只关心 data，异常一律以 Error 抛出。
 */

import { API_BASE_URL, API_PREFIX, WX_CLOUD_ENV, WX_CLOUD_SERVICE, getCloud, isCloudRun } from '@/utils/env'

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

function unwrap<T>(statusCode: number, body: unknown): T {
  if (statusCode !== 200) throw new Error(`网络异常（${statusCode}）`)
  const envelope = body as ApiEnvelope<T>
  if (envelope?.code !== 0) throw new Error(envelope?.message || '请求失败')
  return envelope.data as T
}

export function request<T>(options: RequestOptions): Promise<T> {
  const method = options.method ?? 'GET'
  const path = `${API_PREFIX}${options.url}`

  if (isCloudRun) {
    return new Promise<T>((resolve, reject) => {
      try {
        getCloud().callContainer({
          config: { env: WX_CLOUD_ENV },
          path,
          method,
          header: { 'X-WX-SERVICE': WX_CLOUD_SERVICE, 'content-type': 'application/json' },
          data: options.data,
          timeout: 15000,
          success: (res) => {
            try {
              resolve(unwrap<T>(res.statusCode, res.data))
            } catch (err) {
              reject(err)
            }
          },
          fail: (err) => reject(new Error(err.errMsg || '云托管调用失败')),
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
      data: options.data,
      timeout: 15000,
      header: { 'Content-Type': 'application/json' },
      success: (res) => {
        try {
          resolve(unwrap<T>(res.statusCode, res.data))
        } catch (err) {
          reject(err)
        }
      },
      fail: (err) => reject(new Error(err.errMsg || '网络不可用，请检查后端是否已启动')),
    })
  })
}
