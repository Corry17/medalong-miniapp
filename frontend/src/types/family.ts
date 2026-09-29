/**
 * 家属端数据模型（以线上 family_reg_main.js / family_main.js / family_gate.js 为准）。
 * 本工程无 pinia：静态业务数据放 mock，页面交互态用 ref/reactive。
 */

/* ============ 通用 ============ */
export interface IdName {
  id: string
  name: string
}

/** 伴诊页（page-consult）页内视图集合；供时间线/归档卡片 target 使用 */
export type ConsultView = 'main' | 'remote' | 'pre' | 'summary' | 'reminds'

/** 统一后端响应包络 { code, message, data } */
export interface ApiResponse<T> {
  code: number
  message?: string
  data: T
}

/* ============ 首页（page-home）============ */
export interface HomeVisitItem {
  /** 时间，如 09:30 */
  time: string
  /** 单字角标，如 妈 / 爸 */
  avatarText: string
  /** 姓名 */
  name: string
  /** 关系，如 母亲 / 父亲 */
  relation: string
  /** 科室 · 主任描述 */
  detail: string
  /** 是否主按钮（进入陪诊室），否则为“已设提醒”弱态 */
  primary?: boolean
}

export interface HomeData {
  greeting: string
  /** 渐变大卡标题，如 明天 9月16日（周二） */
  heroTitle: string
  heroSub: string
  visits: HomeVisitItem[]
  /** 待办条 */
  todoTitle: string
  todoSub: string
}

/* ============ 伴诊（page-consult）============ */
export interface DateOption {
  id: string
  /** 主日期，如 9/16 */
  label: string
  /** 次说明，如 明天 / 已过 / 周四 */
  sub: string
  /** 默认选中 */
  selected?: boolean
}

export interface PersonOption {
  id: string
  /** 妈 王秀兰 */
  label: string
  /** 09:30 老年科 */
  sub: string
  selected?: boolean
}

/** 首页日期条内“家庭 · 就诊人选择”卡 */
export interface ConsultFamilyCard {
  familyName: string
  familySub: string
  persons: PersonOption[]
}

/** 时间线行（诊前准备 / 诊中陪伴 / 诊后归档） */
export interface VisitRow {
  id: string
  time: string
  timeTag: string
  /** “今日”角标颜色态：green / ink3 */
  timeTagKind?: 'green' | 'ink3'
  title: string
  sub: string
  /** 右侧 CTA 文案 */
  cta?: string
  /** 跳转的页内视图 */
  target: ConsultView
}

export interface VisitStage {
  id: string
  index: string
  title: string
  desc: string
  /** 序号底色风格 coral / green / yellow */
  kind: 'coral' | 'green' | 'yellow'
  rows: VisitRow[]
}

/** 诊后归档卡片行（图标式） */
export interface ArchiveRow {
  id: string
  iconBg: string
  iconColor: string
  title: string
  sub: string
  badge?: string
  target: ConsultView
}

/* ---- 远程陪伴视图 ---- */
export interface ChatMsg {
  id: string
  /** left=诊室内说话人，right=家属/AI */
  side: 'left' | 'right'
  /** 说话人标签（左侧），如 说话人B / 说话人A */
  speaker?: string
  /** 声纹待确认描述 */
  voice?: string
  /** 右侧身份标题，如 家属 · 悄悄话 / 玉兔AI 提醒 */
  head?: string
  /** 气泡内容 */
  text: string
  /** 右侧气泡类型：whisper=家属悄悄话，ai=玉兔AI提醒 */
  bubble?: 'whisper' | 'ai'
}

/* ---- 诊前协同视图 ---- */
export interface ObservationItem {
  id: string
  label: string
  value: string
  picked?: boolean
}
export interface ObservationGroup {
  title: string
  items: ObservationItem[]
}

/* ---- 就诊摘要视图 ---- */
export interface SummaryMedication {
  id: string
  name: string
  usage: string
  /** 状态：ok=已设提醒，stop=停用 */
  status: 'ok' | 'stop'
  statusText: string
  iconBg: string
  iconColor: string
}

/* ---- 提醒列表视图 ---- */
export interface RemindItem {
  id: string
  title: string
  sub: string
  /** 左边条颜色：coral / yellow */
  kind: 'coral' | 'yellow'
  /** 是否带“确认已吃 / 稍后提醒”按钮 */
  actionable?: boolean
  confirmed?: boolean
}

/* ============ 家庭（page-family）============ */
export interface FamilyMemberBubble {
  name: string
  color: string
}
export interface FamilyCardData {
  id: string
  name: string
  memberCount: number
  visits: number
  members: FamilyMemberBubble[]
  current?: boolean
}

/** 家庭详情 —— 成员标签 */
export interface FamilyMemberTag {
  emoji: string
  name: string
  role: string
}
/** 家庭详情 —— 本月就诊行 */
export interface FamilyVisitRow {
  date: string
  name: string
  department: string
  doctor: string
  /** 状态标签 */
  status: string
  statusKind: 'coral' | 'gray'
  desc: string
}
/** 家庭详情 —— 家庭数据入口 */
export interface FamilyDataEntry {
  id: string
  title: string
  sub: string
  iconBg: string
  iconColor: string
}
export interface FamilyDetailData {
  name: string
  countText: string
  members: FamilyMemberTag[]
  visits: FamilyVisitRow[]
  dataEntries: FamilyDataEntry[]
}

/* ============ 我的（page-me）============ */
export interface UserProfile {
  nickname: string
  planLabel: string
  phoneMasked: string
  relation: string
  trialLeft: number
}

export type PlanId = 'trial' | 'single' | 'quarter' | 'year'
export interface PlanOption {
  id: PlanId
  name: string
  desc: string
  price: string
  priceSuffix: string
  selected?: boolean
}

export interface LogEntry {
  id: string
  action: string
  detail: string
  time: string
  dotBg: string
  dotColor: string
}

/* ============ 通知中心（铃铛）============ */
export type NotifTarget = 'pre' | 'remote' | 'summary'
export interface AppNotification {
  id: string
  title: string
  sub: string
  time: string
  dot: boolean
  iconBg: string
  iconColor: string
  target: NotifTarget
}

/* ============ 主诉补充同步（微信好友多选）============ */
export interface SupplementFriend {
  id: string
  name: string
  relation: string
  avatarText: string
  picked?: boolean
}

/* ============ 兼容旧类型（旧独立子页仍在使用，暂保留）============ */
export interface HomeTodo {
  id: string
  title: string
  sub: string
  icon: string
  bgColor: string
  actionText: string
}
export interface Appointment {
  id: string
  dateLabel: string
  patientName: string
  department: string
  doctorName: string
  timeLabel: string
  statusText: string
  statusKind: string
  desc: string
}
export interface FamilySummary {
  id: string
  name: string
  memberCount: string
  patientCount: string
}
export interface Patient {
  id: string
  name: string
  relation: string
  avatarText: string
  avatarColor: string
}
