/**
 * 登录态。token 由 POST /auth/wechat/login 下发，之后每个请求都带
 * `Authorization: Bearer <token>`；云托管 callContainer 走网关注入的 X-WX-OPENID，
 * 那时这里为空、不带该头。
 */

const TOKEN_KEY = 'medalong_auth_token'

export function getToken(): string {
  try {
    return (uni.getStorageSync(TOKEN_KEY) as string) || ''
  } catch {
    return ''
  }
}

export function setToken(token: string): void {
  uni.setStorageSync(TOKEN_KEY, token)
}

export function clearToken(): void {
  uni.removeStorageSync(TOKEN_KEY)
}

/** 有 token 才返回鉴权头，避免给登录/协议类免鉴权接口带上空值 */
export function authHeader(): Record<string, string> {
  const token = getToken()
  return token ? { Authorization: `Bearer ${token}` } : {}
}
