/**
 * 家属端数据访问层（Mock，Promise 风格，模拟真实接口）。
 * 无 pinia：页面 onShow 时拉取；交互态放各页 ref/reactive。
 */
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
  UserProfile,
  VisitStage,
} from '@/types/family'

function delay<T>(data: T, ms = 120): Promise<T> {
  return new Promise((resolve) => setTimeout(() => resolve(data), ms))
}

/* ---------- 首页 ---------- */
export function fetchHome(): Promise<HomeData> {
  return delay(mockHome)
}

/* ---------- 伴诊 ---------- */
export function fetchDateOptions(): Promise<DateOption[]> {
  return delay(mockDateOptions)
}
export function fetchConsultFamilyCard(): Promise<ConsultFamilyCard> {
  return delay(mockConsultFamilyCard)
}
export function fetchVisitStages(): Promise<VisitStage[]> {
  return delay(mockVisitStages)
}
export function fetchArchiveRows(): Promise<ArchiveRow[]> {
  return delay(mockArchiveRows)
}
export function fetchChatMsgs(): Promise<ChatMsg[]> {
  return delay(mockChatMsgs)
}
export function fetchSaidComplaint(): Promise<string> {
  return delay(mockSaidComplaint)
}
export function fetchObservationGroups(): Promise<ObservationGroup[]> {
  return delay(mockObservationGroups)
}
export function fetchSummaryMedications(): Promise<SummaryMedication[]> {
  return delay(mockSummaryMedications)
}
export function fetchReminds(): Promise<RemindItem[]> {
  return delay(mockReminds)
}

/* ---------- 家庭 ---------- */
export function fetchFamilyCards(): Promise<FamilyCardData[]> {
  return delay(mockFamilyCards)
}
export function fetchFamilyDetail(): Promise<FamilyDetailData> {
  return delay(mockFamilyDetail)
}

/* ---------- 我的 ---------- */
export function fetchProfile(): Promise<UserProfile> {
  return delay(mockProfile)
}
export function fetchPlans(): Promise<PlanOption[]> {
  return delay(mockPlanOptions)
}
export function fetchLogs(): Promise<LogEntry[]> {
  return delay(mockLogEntries)
}

/* ---------- 通知中心 ---------- */
export function fetchNotifications(): Promise<AppNotification[]> {
  return delay(mockNotifications)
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
