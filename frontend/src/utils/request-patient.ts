// uni.request 统一封装（接口层最终通过此模块请求；当前 MOCK 开关默认走本地 mock）
export interface RequestOptions {
  url: string
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE'
  data?: Record<string, unknown>
  header?: Record<string, string>
  /** 是否走 mock（默认 true：原型阶段全部本地返回） */
  mock?: boolean
}

export interface ApiResponse<T> {
  code: number
  message: string
  data: T
}

export const BASE_URL = 'https://api.yutu-banzhen.example.com'

/** 是否全局使用 mock 数据；接入真实后端时改为 false */
export const USE_MOCK = true

export function request<T>(options: RequestOptions): Promise<T> {
  return new Promise((resolve, reject) => {
    uni.request({
      url: BASE_URL + options.url,
      method: options.method ?? 'GET',
      data: options.data,
      header: { 'Content-Type': 'application/json', ...options.header },
      success: (res) => {
        const body = res.data as ApiResponse<T>
        if (res.statusCode >= 200 && res.statusCode < 300 && body.code === 0) {
          resolve(body.data)
        } else {
          uni.showToast({ title: body.message || '请求失败', icon: 'none' })
          reject(new Error(body.message || 'request failed'))
        }
      },
      fail: (err) => {
        reject(new Error(err.errMsg))
      }
    })
  })
}
