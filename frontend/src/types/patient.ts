// 全局类型定义（字段名与源 HTML 中 BZ 数据模型保持一致，也是最终接口字段）

/** 就诊阶段：候诊 / 就诊中 / 已结束 */
export type VisitStage = 'pre' | 'intra' | 'done'

/** 家庭成员 */
export interface FamilyMember {
  id: string
  name: string
  role: string
  avatar: string
  pending?: boolean
  /** 本人在此家庭的权限档位：parent 家长 / member 成员 / readonly 只读 / pending 待同意 */
  access?: 'parent' | 'member' | 'readonly' | 'pending'
}

/** 家庭 */
export interface Family {
  id: string
  name: string
  avatar: string
  role: string
  isParent: boolean
  /** 已加入时间戳（排序用） */
  joinedAt: number
  /** 最近互动时间戳，倒序排序 */
  lastAct: number
  members: FamilyMember[]
  unread: number
}

/** 用药条目（结构化） */
export interface MedItem {
  name: string
  dose: string
  freq: string
  /** 已确认 */
  confirmed: boolean
  note: string
}

/** 检查条目 */
export interface CheckItem {
  name: string
  result: string
  note: string
}

/** 就诊提醒 */
export interface Reminder {
  id: string
  visitId: string
  kind: 'med' | 'follow'
  title: string
  sub: string
  src: string
}

/** 就诊档案 */
export interface Visit {
  id: string
  familyId: string
  patientId: string
  patientName: string
  creatorName: string
  /** 是否本人就诊 */
  self: boolean
  dept: string
  date: string
  doctor: string
  place: string
  stage: VisitStage
  /** 是否已整理主诉 */
  chief: boolean
  /** 用药（结构化） */
  meds: MedItem[]
  /** 检查 */
  checks: CheckItem[]
  /** 大白话摘要段落 */
  summary: string[]
  /** 是否本人创建 */
  createdByMe: boolean
}

/** 当前登录用户资料 */
export interface UserProfile {
  nick: string
  avatarChar: string
  /** 头像字配色编号 */
  avatarColor: number
  identity: 'patient' | 'family'
  boundPhone: string
}

/** Toast 消息 */
export interface ToastState {
  show: boolean
  text: string
}
