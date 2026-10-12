/**
 * 家庭邀请接口，对齐后端 app/schemas/family.py。
 *
 * 预览返回单个对象而不是列表：family_invitation 没有被邀请人字段，
 * 邀请只能靠 token 发现，所以「列出我收到的邀请」这个查询不存在。
 */
import { request } from '@/utils/request'
import { keysToCamel } from '@/utils/case'

/** 后端返回 int，前端一律按字符串处理，避免 === 比较时类型不一致 */
function asString(value: unknown): string | null {
  if (value === null || value === undefined) return null
  return String(value)
}

export type InvitationState = 'joinable' | 'can_rejoin' | 'already_member' | 'self' | 'invalid'

export interface InvitationPreview {
  state: InvitationState
  familyId: string | null
  familyName: string | null
  inviterNickname: string | null
  expiresAt: string | null
  /** >0 且以患者身份加入时，要提示「就诊记录将同时对多个家庭可见」 */
  otherFamilyCount: number
}

/**
 * GET /families/invitation?token= —— 决定要不要弹「加入家庭」确认页。
 *
 * 有效性一律看服务端给的 state，前端不自己判断过期/名额。
 * invalid 也返回 200，不弹用户看不懂的错误 toast。
 */
export async function previewInvitation(token: string): Promise<InvitationPreview> {
  const raw = await request<Record<string, unknown>>({
    url: '/families/invitation',
    data: { token }
  })
  const d = keysToCamel<Record<string, unknown>>(raw)
  return {
    state: d.state as InvitationPreview['state'],
    familyId: asString(d.familyId),
    familyName: (d.familyName as string) ?? null,
    inviterNickname: (d.inviterNickname as string) ?? null,
    expiresAt: (d.expiresAt as string) ?? null,
    otherFamilyCount: (d.otherFamilyCount as number) ?? 0
  }
}

export interface JoinResult {
  state: 'joined' | 'rejoined' | 'already_member'
  familyId: string
  familyName: string
  role: 'patient' | 'companion'
}

/**
 * POST /families/join —— 接受邀请。
 * role 来自注册第 3 步的身份选择；声明为 patient 只会让自己的记录对家庭可见，不构成越权。
 */
export async function joinFamily(token: string, role: 'patient' | 'companion'): Promise<JoinResult> {
  const raw = await request<Record<string, unknown>>({
    url: '/families/join',
    method: 'POST',
    data: { token, role }
  })
  const d = keysToCamel<Record<string, unknown>>(raw)
  return {
    state: d.state as JoinResult['state'],
    familyId: String(d.familyId),
    familyName: (d.familyName as string) ?? '',
    role: d.role as JoinResult['role']
  }
}
