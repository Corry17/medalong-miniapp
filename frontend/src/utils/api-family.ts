/**
 * 家属端接口层：页面唯一数据出口。
 *
 * 全部走真实后端；线上 JSON 为 snake_case，由 @/utils/request 与页面里的 camelCase 类型互转。
 * 每个聚合接口都显式带资源标识（family_id / visit_id / date），不靠登录态猜「当前是哪次就诊」——
 * 否则页面永远无法查看历史就诊，后端也难测。
 * 契约见 docs/api.md 的「字段级契约」。
 */
import { request } from '@/utils/request'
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
  VisitStage
} from '@/types/family'

/* ---------- 首页 ---------- */
/** GET /family/home —— 问候 + 今日预约大卡 + 待办计数 */
export function fetchHome(familyId: string): Promise<HomeData> {
  return request<HomeData>({ url: '/family/home', data: { family_id: familyId } })
}

/** GET /family/families —— 我加入的家庭卡片列表（选家庭时用） */
export function fetchFamilyCards(): Promise<FamilyCardData[]> {
  return request<FamilyCardData[]>({ url: '/family/families' })
}

/* ---------- 伴诊 ---------- */
/** GET /family/date-options —— 日期筛选条 */
export function fetchDateOptions(familyId: string): Promise<DateOption[]> {
  return request<DateOption[]>({ url: '/family/date-options', data: { family_id: familyId } })
}

/** GET /family/consult-card —— 指定日期的就诊人卡 */
export function fetchConsultFamilyCard(
  familyId: string,
  date: string
): Promise<ConsultFamilyCard> {
  return request<ConsultFamilyCard>({
    url: '/family/consult-card',
    data: { family_id: familyId, date }
  })
}

/** GET /family/visit-stages —— 一次就诊的进度节点 */
export function fetchVisitStages(visitId: string): Promise<VisitStage[]> {
  return request<VisitStage[]>({ url: '/family/visit-stages', data: { visit_id: visitId } })
}

/** GET /family/archive-rows —— 该日期下的历史档案行 */
export function fetchArchiveRows(familyId: string, date: string): Promise<ArchiveRow[]> {
  return request<ArchiveRow[]>({
    url: '/family/archive-rows',
    data: { family_id: familyId, date }
  })
}

/**
 * GET /family/chat-messages —— 实时转写流。
 * afterSeq 用于断线补发：只回 seq 大于它的内容，全量首拉时不传。
 */
export function fetchChatMsgs(visitId: string, afterSeq?: number): Promise<ChatMsg[]> {
  return request<ChatMsg[]>({
    url: '/family/chat-messages',
    data: { visit_id: visitId, after_seq: afterSeq }
  })
}

/** GET /family/said-complaint —— AI 已整理出的主诉文本 */
export function fetchSaidComplaint(visitId: string): Promise<string> {
  return request<string>({ url: '/family/said-complaint', data: { visit_id: visitId } })
}

/** GET /family/observation-groups —— 诊前协同的观察勾选项 */
export function fetchObservationGroups(visitId: string): Promise<ObservationGroup[]> {
  return request<ObservationGroup[]>({
    url: '/family/observation-groups',
    data: { visit_id: visitId }
  })
}

/** GET /family/summary-medications —— 摘要里的用药条目 */
export function fetchSummaryMedications(visitId: string): Promise<SummaryMedication[]> {
  return request<SummaryMedication[]>({
    url: '/family/summary-medications',
    data: { visit_id: visitId }
  })
}

/** GET /family/reminds —— 吃药 / 复诊提醒 */
export function fetchReminds(familyId: string, status?: 'pending' | 'confirmed'): Promise<RemindItem[]> {
  return request<RemindItem[]>({ url: '/family/reminds', data: { family_id: familyId, status } })
}

/** POST /family/reminds/{id}/confirm —— 家属代患者确认提醒 */
export function confirmRemind(id: string): Promise<RemindItem> {
  return request<RemindItem>({ url: `/family/reminds/${id}/confirm`, method: 'POST' })
}

/** GET /family/supplement-friends —— 「同步给家人/好友」的候选名单 */
export function fetchSupplementFriends(visitId: string): Promise<SupplementFriend[]> {
  return request<SupplementFriend[]>({
    url: '/family/supplement-friends',
    data: { visit_id: visitId }
  })
}

/* ---------- 家庭 ---------- */
/** GET /family/families/detail —— 指定家庭的成员与统计 */
export function fetchFamilyDetail(familyId: string): Promise<FamilyDetailData> {
  return request<FamilyDetailData>({
    url: '/family/families/detail',
    data: { family_id: familyId }
  })
}

/* ---------- 我的 ---------- */
/** GET /family/profile —— 家属账号资料 */
export function fetchProfile(): Promise<UserProfile> {
  return request<UserProfile>({ url: '/family/profile' })
}

/** PUT /family/profile —— 改昵称/头像 */
export function updateProfile(patch: Partial<UserProfile>): Promise<UserProfile> {
  return request<UserProfile>({
    url: '/family/profile',
    method: 'PUT',
    data: patch as unknown as Record<string, unknown>
  })
}

/** GET /family/plans —— 套餐列表 */
export function fetchPlans(): Promise<PlanOption[]> {
  return request<PlanOption[]>({ url: '/family/plans' })
}

/** GET /family/logs —— 操作记录，分页 */
export function fetchLogs(familyId: string, page = 1, size = 20): Promise<LogEntry[]> {
  return request<LogEntry[]>({ url: '/family/logs', data: { family_id: familyId, page, size } })
}

/* ---------- 通知中心 ---------- */
/** GET /family/notifications —— 通知列表 */
export function fetchNotifications(unreadOnly = false, page = 1, size = 20): Promise<AppNotification[]> {
  return request<AppNotification[]>({
    url: '/family/notifications',
    data: { unread_only: unreadOnly, page, size }
  })
}
