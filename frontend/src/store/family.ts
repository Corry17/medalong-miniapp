/**
 * 家属端的「当前上下文」：选中哪个家庭、哪个日期、哪次就诊。
 *
 * 家属端那些聚合接口（/family/consult-card、/family/chat-messages …）都必须带资源标识，
 * 后端不该靠登录态猜「你现在想看谁」。这些 id 就存在这里，页面 onShow 前先 ensureContext()。
 */
import { reactive } from 'vue'
import { fetchFamilyCards } from '@/utils/api-family'

const STORAGE_KEY = 'medalong_family_context_v1'

export interface FamilyContext {
  familyId: string
  dateId: string
  visitId: string
}

function loadCached(): Partial<FamilyContext> {
  try {
    return (uni.getStorageSync(STORAGE_KEY) as Partial<FamilyContext>) || {}
  } catch {
    return {}
  }
}

const cached = loadCached()

export const familyContext = reactive<FamilyContext>({
  familyId: cached.familyId ?? '',
  dateId: cached.dateId ?? '',
  visitId: cached.visitId ?? ''
})

function persist(): void {
  uni.setStorageSync(STORAGE_KEY, JSON.stringify(familyContext))
}

export function setFamily(id: string): void {
  // 换家庭时下游的日期与就诊都失效，必须一起清掉，否则会拿旧 visitId 去查新家庭
  if (familyContext.familyId !== id) {
    familyContext.dateId = ''
    familyContext.visitId = ''
  }
  familyContext.familyId = id
  persist()
}

export function setDate(id: string): void {
  familyContext.dateId = id
  persist()
}

export function setVisit(id: string): void {
  familyContext.visitId = id
  persist()
}

/**
 * 保证有一个可用家庭：冷启动或缓存被清时取家庭列表的第一个。
 * 返回 false 表示账号下没有任何家庭，页面应走「还没加入家庭」的空态。
 */
export async function ensureFamily(): Promise<boolean> {
  if (familyContext.familyId) return true
  const cards = await fetchFamilyCards()
  if (!cards.length) return false
  setFamily(cards[0].id)
  return true
}
