/**
 * 家属端接口层：页面唯一数据出口（对齐 docs/api.md 契约）。
 * USE_MOCK=true（默认，见 .env 的 VITE_USE_MOCK）时返回本地演示数据；
 * 切真实后端只需在 .env 设 VITE_USE_MOCK=false，本文件与调用方无需改动。
 * 统一响应体 { code, message, data } 由 @/utils/request 解包，url 传相对路径（自动拼 /api/v1）。
 * 无 pinia：页面 onShow 时拉取；交互态放各页 ref/reactive。
 */
import { request } from '@/utils/request'
import { USE_MOCK } from '@/utils/env'
import {
  mockArchiveRows,
  mockChatMsgs,
  mockConsultFamilyCard,
  mockDateOptions,
  mockFamilyCards,
  mockFamilyDetail,
  mockHome,
  mockLogEntries,
  mockNotifications,
  mockObservationGroups,
  mockPlanOptions,
  mockProfile,
  mockReminds,
  mockSaidComplaint,
  mockSummaryMedications,
  mockSupplementFriends,
  mockVisitStages,
} from '@/mock/family'
import type {
  AppNotification,
  ArchiveRow,
  ChatMsg,
  ConsultFamilyCard,
  DateOption,
  FamilyCardData,
  FamilyDetailData,
  HomeData,
  LogEntry,
  ObservationGroup,
  PlanOption,
  RemindItem,
  SummaryMedication,
  SupplementFriend,
  UserProfile,
  VisitStage,
} from '@/types/family'

function delay<T>(data: T, ms = 120): Promise<T> {
  return new Promise((resolve) => setTimeout(() => resolve(data), ms))
}

/* ---------- 首页 ---------- */
/** GET /family/home —— 首页聚合（问候 / 就诊大卡 / 待办） */
export function fetchHome(): Promise<HomeData> {
  if (USE_MOCK) return delay(mockHome)
  return request<HomeData>({ url: '/family/home' })
}

/* ---------- 伴诊 ---------- */
/** GET /family/date-options —— 日期筛选条 */
export function fetchDateOptions(): Promise<DateOption[]> {
  if (USE_MOCK) return delay(mockDateOptions)
  return request<DateOption[]>({ url: '/family/date-options' })
}
/** GET /family/consult-card —— 家庭·就诊人卡 */
export function fetchConsultFamilyCard(): Promise<ConsultFamilyCard> {
  if (USE_MOCK) return delay(mockConsultFamilyCard)
  return request<ConsultFamilyCard>({ url: '/family/consult-card' })
}
/** GET /family/visit-stages —— 就诊进度节点 */
export function fetchVisitStages(): Promise<VisitStage[]> {
  if (USE_MOCK) return delay(mockVisitStages)
  return request<VisitStage[]>({ url: '/family/visit-stages' })
}
/** GET /family/archive-rows —— 历史档案行 */
export function fetchArchiveRows(): Promise<ArchiveRow[]> {
  if (USE_MOCK) return delay(mockArchiveRows)
  return request<ArchiveRow[]>({ url: '/family/archive-rows' })
}
/** GET /family/chat-messages —— 实时转写流 */
export function fetchChatMsgs(): Promise<ChatMsg[]> {
  if (USE_MOCK) return delay(mockChatMsgs)
  return request<ChatMsg[]>({ url: '/family/chat-messages' })
}
/** GET /family/said-complaint —— 医生已说主诉 */
export function fetchSaidComplaint(): Promise<string> {
  if (USE_MOCK) return delay(mockSaidComplaint)
  return request<string>({ url: '/family/said-complaint' })
}
/** GET /family/observation-groups —— 诊前观察勾选项 */
export function fetchObservationGroups(): Promise<ObservationGroup[]> {
  if (USE_MOCK) return delay(mockObservationGroups)
  return request<ObservationGroup[]>({ url: '/family/observation-groups' })
}
/** GET /family/summary-medications —— 就诊摘要·用药 */
export function fetchSummaryMedications(): Promise<SummaryMedication[]> {
  if (USE_MOCK) return delay(mockSummaryMedications)
  return request<SummaryMedication[]>({ url: '/family/summary-medications' })
}
/** GET /family/reminds —— 吃药 / 复诊提醒 */
export function fetchReminds(): Promise<RemindItem[]> {
  if (USE_MOCK) return delay(mockReminds)
  return request<RemindItem[]>({ url: '/family/reminds' })
}
/** GET /family/supplement-friends —— 微信好友多选（同步给家人/好友） */
export function fetchSupplementFriends(): Promise<SupplementFriend[]> {
  if (USE_MOCK) return delay(mockSupplementFriends)
  return request<SupplementFriend[]>({ url: '/family/supplement-friends' })
}

/* ---------- 家庭 ---------- */
/** GET /family/families —— 家庭卡片列表 */
export function fetchFamilyCards(): Promise<FamilyCardData[]> {
  if (USE_MOCK) return delay(mockFamilyCards)
  return request<FamilyCardData[]>({ url: '/family/families' })
}
/** GET /family/families/detail —— 当前家庭详情（成员/统计） */
export function fetchFamilyDetail(): Promise<FamilyDetailData> {
  if (USE_MOCK) return delay(mockFamilyDetail)
  return request<FamilyDetailData>({ url: '/family/families/detail' })
}

/* ---------- 我的 ---------- */
/** GET /family/profile —— 家属账号资料 */
export function fetchProfile(): Promise<UserProfile> {
  if (USE_MOCK) return delay(mockProfile)
  return request<UserProfile>({ url: '/family/profile' })
}
/** GET /family/plans —— 套餐列表 */
export function fetchPlans(): Promise<PlanOption[]> {
  if (USE_MOCK) return delay(mockPlanOptions)
  return request<PlanOption[]>({ url: '/family/plans' })
}
/** GET /family/logs —— 操作记录 */
export function fetchLogs(): Promise<LogEntry[]> {
  if (USE_MOCK) return delay(mockLogEntries)
  return request<LogEntry[]>({ url: '/family/logs' })
}

/* ---------- 通知中心 ---------- */
/** GET /family/notifications —— 通知列表 */
export function fetchNotifications(): Promise<AppNotification[]> {
  if (USE_MOCK) return delay(mockNotifications)
  return request<AppNotification[]>({ url: '/family/notifications' })
}

/* ============ 以下为旧版接口：旧独立子页暂留，保持可编译 ============ */
export function fetchHomeTodos() {
  return Promise.resolve([])
}
export function fetchAppointments() {
  return Promise.resolve([])
}
export function fetchFamilies() {
  return Promise.resolve([])
}
export function fetchPatients() {
  return Promise.resolve([])
}
export function updateProfile(_data: Partial<UserProfile>) {
  return Promise.resolve({ ok: true })
}
