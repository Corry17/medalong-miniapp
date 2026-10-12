/**
 * 登录接口。
 *
 * 小程序里用 uni.login 拿一次性 code，交给后端换 openid + 建账号 + 发 JWT；
 * code 只能用一次，所以每次登录都重新取，不缓存。
 * 拿到 token 立刻落进本地存储，之后由 @/utils/request 统一带 Authorization 头。
 */
import { request } from '@/utils/request'
import { setToken } from '@/utils/auth'
import type { UserProfile } from '@/types/patient'

export interface LoginResult {
  token: string
  user: UserProfile
  /** true = 还没选过身份（default_view 为 null），前端要引导到注册第 3 步 */
  needs_profile: boolean
  /** 携带邀请 token 进来时，后端顺带预览的邀请状态 */
  invitation_state?: string | null
}

/** 取微信登录 code。H5 直连没有微信身份体系，会明确报错而不是假装成功。 */
export function wxLoginCode(): Promise<string> {
  return new Promise((resolve, reject) => {
    uni.login({
      provider: 'weixin',
      success: (res) => {
        if (res.code) resolve(res.code)
        else reject(new Error('微信登录未返回 code'))
      },
      fail: (err) => reject(new Error(err.errMsg || '微信登录失败，请在小程序内重试'))
    })
  })
}

/** POST /auth/wechat/login */
export function wechatLogin(code: string): Promise<LoginResult> {
  return request<LoginResult>({
    url: '/auth/wechat/login',
    method: 'POST',
    data: { code }
  })
}

/** 完整登录：取 code → 换 token → 存起来。返回结果供页面决定要不要走注册流程 */
export async function login(): Promise<LoginResult> {
  const code = await wxLoginCode()
  const result = await wechatLogin(code)
  setToken(result.token)
  return result
}

/** POST /auth/phone —— 绑定手机号（注册流程里需要手机号的那一步） */
export function bindPhone(code: string): Promise<UserProfile> {
  return request<UserProfile>({ url: '/auth/phone', method: 'POST', data: { code } })
}
