// 患者端接口层：页面与 store 的唯一数据出口。
// 全部走真实后端；线上 JSON 为 snake_case，由 @/utils/request 与页面里的 camelCase 类型互转。
// 契约（我们发什么、要什么）见 docs/api.md 的「字段级契约」。
import { request } from '@/utils/request'
import type { Family, Visit, UserProfile, Reminder } from '@/types/patient'

/** GET /users/me —— 当前登录用户 */
export function fetchProfile(): Promise<UserProfile> {
  return request<UserProfile>({ url: '/users/me' })
}

/** PUT /users/me —— 更新昵称/头像等资料。后端尚未实现，见 docs/api.md */
export function putUser(patch: Partial<UserProfile>): Promise<UserProfile> {
  return request<UserProfile>({
    url: '/users/me',
    method: 'PUT',
    data: patch as unknown as Record<string, unknown>
  })
}

/** PUT /users/me/preferences —— 只写界面视角，后端已实现 */
export function putDefaultView(defaultView: 'self' | 'family'): Promise<UserProfile> {
  return request<UserProfile>({
    url: '/users/me/preferences',
    method: 'PUT',
    data: { default_view: defaultView }
  })
}

/** GET /families/mine —— 我加入的家庭（含成员，供首页与家庭页共用） */
export function fetchFamilies(): Promise<Family[]> {
  return request<Family[]>({ url: '/families/mine' })
}

/** GET /families/{familyId}/visits —— 某家庭下的就诊档案，服务端按日期倒序 */
export function fetchVisits(familyId: string): Promise<Visit[]> {
  return request<Visit[]>({ url: `/families/${familyId}/visits` })
}

/** 发起新就诊的请求体。id / 派生字段由服务端生成后回传 */
export interface CreateVisitPayload {
  familyId: string | null
  patientId: string
  dept: string
  date: string
  doctor: string
  place: string
}

/** POST /visits —— 新建就诊，返回带服务端 id 的完整档案 */
export function postVisit(payload: CreateVisitPayload): Promise<Visit> {
  return request<Visit>({
    url: '/visits',
    method: 'POST',
    data: payload as unknown as Record<string, unknown>
  })
}

/** PUT /visits/{visitId} —— 局部更新（阶段 / 主诉标记等），只传变化字段 */
export function putVisit(id: string, patch: Partial<Visit>): Promise<Visit> {
  return request<Visit>({
    url: `/visits/${id}`,
    method: 'PUT',
    data: patch as unknown as Record<string, unknown>
  })
}

/** POST /visits/{visitId}/clone —— 复制为复诊草稿，返回新档案 */
export function cloneVisit(id: string): Promise<Visit> {
  return request<Visit>({ url: `/visits/${id}/clone`, method: 'POST' })
}

/** POST /visits/{visitId}/finish —— 结束就诊，服务端顺带生成摘要与提醒 */
export function finishVisitApi(id: string): Promise<Visit> {
  return request<Visit>({ url: `/visits/${id}/finish`, method: 'POST' })
}

/** POST /visits/{visitId}/share —— 把档案共享给某家庭 */
export function shareVisitApi(id: string, familyId: string): Promise<Visit> {
  return request<Visit>({
    url: `/visits/${id}/share`,
    method: 'POST',
    data: { family_id: familyId }
  })
}

/** GET /medications/reminders —— 待办提醒（用药 + 复诊） */
export function fetchReminders(): Promise<Reminder[]> {
  return request<Reminder[]>({ url: '/medications/reminders' })
}

/** POST /medications/reminders/{id}/confirm —— 确认已服药 / 已知晓 */
export function confirmReminder(id: string): Promise<Reminder> {
  return request<Reminder>({ url: `/medications/reminders/${id}/confirm`, method: 'POST' })
}
