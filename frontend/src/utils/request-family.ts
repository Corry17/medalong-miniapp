/**
 * 统一网络请求封装（基于 uni.request，H5 / 微信小程序双端通用）。
 * - 超时 / baseURL 集中配置
 * - 统一注入 token（uni.getStorageSync）
 * - 统一解包 { code, message, data }
 * - 401 等鉴权失效统一处理
 */
import type { ApiResponse } from '@/types/family'

/** 后端基地址：接口联调时替换为真实域名；H5 联调可在 vite 配置 dev proxy。 */
export const BASE_URL = 'https://api.example.com'
const TIMEOUT = 15000
const TOKEN_KEY = 'access_token'

export interface RequestOptions {
  url: string
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE'
  data?: Record<string, unknown> | string
  header?: Record<string, string>
  /** 是否跳过统一错误 Toast（自行处理） */
  silent?: boolean
}

/** 读取本地 token */
export function getToken(): string {
  return uni.getStorageSync(TOKEN_KEY) || ''
}

/** 保存 / 清除 token */
export function setToken(token: string): void {
  uni.setStorageSync(TOKEN_KEY, token)
}
export function clearToken(): void {
  uni.removeStorageSync(TOKEN_KEY)
}

function showError(msg: string) {
  uni.showToast({ title: msg || '网络异常，请稍后再试', icon: 'none', duration: 2000 })
}

/** 核心请求方法，返回解包后的 data */
export function request<T = unknown>(options: RequestOptions): Promise<T> {
  const { url, method = 'GET', data, header = {}, silent = false } = options
  const token = getToken()

  return new Promise<T>((resolve, reject) => {
    uni.request({
      url: url.startsWith('http') ? url : BASE_URL + url,
      method,
      data,
      timeout: TIMEOUT,
      header: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: 'Bearer ' + token } : {}),
        ...header,
      },
      success: (res) => {
        const status = res.statusCode
        const body = res.data as ApiResponse<T>
        if (status >= 200 && status < 300) {
          // 兼容两种返回：标准 { code, message, data } 或直接数据
          if (body && typeof body === 'object' && 'code' in body) {
            if (body.code === 0 || body.code === 200) {
              resolve(body.data)
            } else if (body.code === 401) {
              handleUnauthorized()
              reject(new Error(body.message || '登录已过期'))
            } else {
              if (!silent) showError(body.message || '请求失败')
              reject(new Error(body.message || '请求失败'))
            }
          } else {
            resolve(body as unknown as T)
          }
        } else if (status === 401) {
          handleUnauthorized()
          reject(new Error('登录已过期'))
        } else {
          if (!silent) showError((body && body.message) || '请求失败（' + status + '）')
          reject(new Error('HTTP ' + status))
        }
      },
      fail: (err) => {
        if (!silent) showError('网络连接失败，请检查网络')
        reject(new Error(err.errMsg || 'network error'))
      },
    })
  })
}

function handleUnauthorized() {
  clearToken()
  uni.showToast({ title: '登录已过期，请重新登录', icon: 'none' })
  // 延迟跳转，保证 Toast 可见
  setTimeout(() => {
    uni.reLaunch({ url: '/pages/login/f-a1' })
  }, 800)
}

/** 语义化快捷方法 */
export function get<T = unknown>(url: string, opts?: Partial<RequestOptions>): Promise<T> {
  return request<T>({ url, method: 'GET', ...opts })
}
export function post<T = unknown>(
  url: string,
  data?: Record<string, unknown>,
  opts?: Partial<RequestOptions>,
): Promise<T> {
  return request<T>({ url, method: 'POST', data, ...opts })
}
export function put<T = unknown>(
  url: string,
  data?: Record<string, unknown>,
  opts?: Partial<RequestOptions>,
): Promise<T> {
  return request<T>({ url, method: 'PUT', data, ...opts })
}
export function del<T = unknown>(url: string, opts?: Partial<RequestOptions>): Promise<T> {
  return request<T>({ url, method: 'DELETE', ...opts })
}

export default request
