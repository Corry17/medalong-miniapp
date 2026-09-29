// 接口层：最终接口字段与类型，当前全部由本地 mock 返回
// 接入真实后端时，把各方法内 mockPromise 换成 request<T>({...}) 即可（request 已封装 uni.request）
import { request, USE_MOCK, BASE_URL } from '@/utils/request-patient'
import type { Family, Visit, UserProfile, Reminder } from '@/types/patient'
import { mockFamilies, mockVisits, mockUser, mockReminders } from '@/mock/patient'

function mockPromise<T>(data: T, delay = 240): Promise<T> {
  return new Promise((resolve) => {
    setTimeout(() => resolve(JSON.parse(JSON.stringify(data)) as T), delay)
  })
}

/** GET /user/profile —— 当前登录用户 */
export function fetchProfile(): Promise<UserProfile> {
  if (USE_MOCK) return mockPromise(mockUser)
  return request<UserProfile>({ url: BASE_URL + '/user/profile' })
}

/** GET /families —— 我的家庭列表 */
export function fetchFamilies(): Promise<Family[]> {
  if (USE_MOCK) return mockPromise(mockFamilies)
  return request<Family[]>({ url: BASE_URL + '/families' })
}

/** GET /families/:id/visits —— 某家庭档案 */
export function fetchVisits(familyId: string): Promise<Visit[]> {
  if (USE_MOCK) return mockPromise(mockVisits.filter((v) => v.familyId === familyId))
  return request<Visit[]>({ url: BASE_URL + '/families/' + familyId + '/visits' })
}

/** POST /visits —— 发起新就诊 */
export function postVisit(payload: Omit<Visit, 'id'>): Promise<Visit> {
  if (USE_MOCK) {
    const v: Visit = { ...payload, id: 'v' + Date.now() }
    return mockPromise(v)
  }
  return request<Visit>({ url: BASE_URL + '/visits', method: 'POST', data: payload as unknown as Record<string, unknown> })
}

/** PUT /visits/:id —— 更新就诊（阶段/主诉/摘要） */
export function putVisit(id: string, patch: Partial<Visit>): Promise<Visit> {
  if (USE_MOCK) {
    const base = mockVisits.find((v) => v.id === id) ?? mockVisits[0]
    return mockPromise({ ...base, ...patch })
  }
  return request<Visit>({ url: BASE_URL + '/visits/' + id, method: 'PUT', data: patch as unknown as Record<string, unknown> })
}

/** POST /visits/:id/clone —— 复制复诊草稿 */
export function cloneVisit(id: string): Promise<Visit> {
  if (USE_MOCK) {
    const base = mockVisits.find((v) => v.id === id) ?? mockVisits[0]
    return mockPromise({ ...base, id: 'v' + Date.now(), stage: 'pre', summary: [] })
  }
  return request<Visit>({ url: BASE_URL + '/visits/' + id + '/clone', method: 'POST' })
}

/** GET /reminders —— 提醒列表 */
export function fetchReminders(): Promise<Reminder[]> {
  if (USE_MOCK) return mockPromise(mockReminders)
  return request<Reminder[]>({ url: BASE_URL + '/reminders' })
}
