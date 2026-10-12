/**
 * 邀请 token 的捕获与暂存。
 *
 * 这是「模拟收到家人微信邀请链接」那个演示按钮的真实替代：
 * 线上用户是从家人转发的微信卡片点进来的，token 随小程序启动参数带进来，
 * 前端没有、也不该有自己造一条邀请的入口。
 *
 * 存下来而不是当场处理：冷启动时用户可能还没登录，token 要活到
 * 登录完成那一刻再交给 GET /families/invitation。
 */

const TOKEN_KEY = 'medalong_pending_invite'

/** 从小程序启动参数或 H5 地址栏取 token；两处都没有则返回空串 */
export function readInviteToken(): string {
  // 微信：分享卡片 / 扫码进入时 query 或 scene 里带 token
  try {
    const opts = uni.getLaunchOptionsSync()
    const fromQuery = (opts?.query as Record<string, string> | undefined)?.token
    if (fromQuery) return fromQuery
    // 扫码进入时参数在 scene 里，形如 token%3Dabc123
    const scene = (opts?.query as Record<string, string> | undefined)?.scene
    if (scene) {
      const decoded = decodeURIComponent(scene)
      const m = /token=([^&]+)/.exec(decoded)
      if (m) return m[1]
    }
  } catch {
    // 部分基础库不支持 getLaunchOptionsSync，忽略后走 H5 分支
  }

  // H5：?token= 直接在地址栏上
  try {
    const loc = typeof location === 'undefined' ? '' : location.search
    const m = /[?&]token=([^&]+)/.exec(loc)
    if (m) return decodeURIComponent(m[1])
  } catch {
    /* ignore */
  }

  return ''
}

/** 启动时调用：拿到就暂存，等登录后消费 */
export function captureInviteToken(): void {
  const token = readInviteToken()
  if (token) uni.setStorageSync(TOKEN_KEY, token)
}

export function getPendingInviteToken(): string {
  try {
    return (uni.getStorageSync(TOKEN_KEY) as string) || ''
  } catch {
    return ''
  }
}

/** 加入成功或确认无效后清掉，避免下次启动又弹一遍 */
export function clearPendingInviteToken(): void {
  uni.removeStorageSync(TOKEN_KEY)
}

const NEEDS_PROFILE_KEY = 'medalong_needs_profile'

/**
 * 登录响应里的 needs_profile 暂存一下。
 * 「要不要先去完善资料」这个判断只有登录那一刻最准（后端刚查完 user_identity 和资料字段），
 * 等到 s4 再问一次是多一趟请求，而且中途用户可能已经填过了。
 */
export function setNeedsProfile(value: boolean): void {
  uni.setStorageSync(NEEDS_PROFILE_KEY, value ? '1' : '')
}

export function getNeedsProfile(): boolean {
  return uni.getStorageSync(NEEDS_PROFILE_KEY) === '1'
}

export function clearNeedsProfile(): void {
  uni.removeStorageSync(NEEDS_PROFILE_KEY)
}
