// 接口层：页面与 store 的唯一数据出口（对齐 docs/api.md 契约）。
// USE_MOCK=true（默认，见 .env 的 VITE_USE_MOCK）时返回本地演示数据；
// 切真实后端只需在 .env 设 VITE_USE_MOCK=false，本文件与调用方无需改动。
// 统一响应体 { code, message, data } 由 @/utils/request 解包，url 传相对路径（自动拼 /api/v1）。
import { request } from '@/utils/request'
import { USE_MOCK } from '@/utils/env'
import type { Family, Visit, UserProfile, Reminder } from '@/types/patient'
import { mockFamilies, mockVisits, mockUser, mockReminders } from '@/mock/patient'

function mockPromise<T>(data: T, delay = 240): Promise<T> {
  return new Promise((resolve) => {
    setTimeout(() => resolve(JSON.parse(JSON.stringify(data)) as T), delay)
  })
}

/** GET /users/me —— 当前登录用户（后端已实现） */
export function fetchProfile(): Promise<UserProfile> {
  if (USE_MOCK) return mockPromise(mockUser)
  return request<UserProfile>({ url: '/users/me' })
}

/** PUT /users/me —— 更新昵称/身份等资料（后端已实现 preferences 子集） */
export function putUser(patch: Partial<UserProfile>): Promise<UserProfile> {
  if (USE_MOCK) return mockPromise({ ...mockUser, ...patch })
  return request<UserProfile>({ url: '/users/me', method: 'PUT', data: patch as unknown as Record<string, unknown> })
}

/** GET /families/mine —— 我的家庭列表 */
export function fetchFamilies(): Promise<Family[]> {
  if (USE_MOCK) return mockPromise(mockFamilies)
  return request<Family[]>({ url: '/families/mine' })
}

/** GET /families/{id}/visits —— 某家庭的档案列表 */
export function fetchVisits(familyId: string): Promise<Visit[]> {
  if (USE_MOCK) return mockPromise(mockVisits.filter((v) => v.familyId === familyId))
  return request<Visit[]>({ url: '/families/' + familyId + '/visits' })
}

/** POST /visits —— 发起新就诊 */
export function postVisit(payload: Omit<Visit, 'id'>): Promise<Visit> {
  if (USE_MOCK) {
    const v: Visit = { ...payload, id: 'v' + Date.now() }
    return mockPromise(v)
  }
  return request<Visit>({ url: '/visits', method: 'POST', data: payload as unknown as Record<string, unknown> })
}

/** PUT /visits/{id} —— 更新就诊（阶段/主诉/摘要等 patch） */
export function putVisit(id: string, patch: Partial<Visit>): Promise<Visit> {
  if (USE_MOCK) {
    const base = mockVisits.find((v) => v.id === id) ?? mockVisits[0]
    return mockPromise({ ...base, ...patch })
  }
  return request<Visit>({ url: '/visits/' + id, method: 'PUT', data: patch as unknown as Record<string, unknown> })
}

/** POST /visits/{id}/clone —— 复制为复诊草稿 */
export function cloneVisit(id: string): Promise<Visit> {
  if (USE_MOCK) {
    const base = mockVisits.find((v) => v.id === id) ?? mockVisits[0]
    return mockPromise({ ...base, id: 'v' + Date.now(), stage: 'pre', summary: [] })
  }
  return request<Visit>({ url: '/visits/' + id + '/clone', method: 'POST' })
}

/** POST /visits/{id}/finish —— 结束本次就诊 */
export function finishVisitApi(id: string): Promise<Visit> {
  if (USE_MOCK) {
    const base = mockVisits.find((v) => v.id === id) ?? mockVisits[0]
    return mockPromise({ ...base, stage: 'done' })
  }
  return request<Visit>({ url: '/visits/' + id + '/finish', method: 'POST' })
}

/** POST /visits/{id}/share —— 分享档案到某家庭 */
export function shareVisitApi(id: string, familyId: string): Promise<Visit> {
  if (USE_MOCK) {
    const base = mockVisits.find((v) => v.id === id) ?? mockVisits[0]
    return mockPromise({ ...base, familyId })
  }
  return request<Visit>({ url: '/visits/' + id + '/share', method: 'POST', data: { familyId } })
}

/** GET /medications/reminders —— 用药/复诊提醒列表 */
export function fetchReminders(): Promise<Reminder[]> {
  if (USE_MOCK) return mockPromise(mockReminders)
  return request<Reminder[]>({ url: '/medications/reminders' })
}
