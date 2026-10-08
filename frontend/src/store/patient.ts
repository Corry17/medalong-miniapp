// 全局响应式数据 store（由源 HTML BZ 对象的逻辑 1:1 转写）
import { reactive, computed } from 'vue'
import type { Family, Visit, UserProfile, Reminder } from '@/types/patient'
import { mockFamilies, mockVisits, mockUser, mockReminders } from '@/mock/patient'
import { USE_MOCK } from '@/utils/env'
import {
  fetchProfile,
  fetchFamilies,
  fetchVisits,
  fetchReminders,
  postVisit,
  putVisit,
  cloneVisit,
  finishVisitApi,
  shareVisitApi,
  putUser
} from '@/api/patient'

interface StoreState {
  families: Family[]
  visits: Visit[]
  user: UserProfile
  reminders: Reminder[]
  /** 当前就诊 ID */
  currentId: string | null
  /** 是否已完成登录 */
  loggedIn: boolean
}

const STORAGE_KEY = 'yutu_banzhen_state_v1'

function loadPersisted(): Partial<StoreState> | null {
  try {
    const raw = uni.getStorageSync(STORAGE_KEY)
    if (!raw) return null
    return JSON.parse(raw as string) as Partial<StoreState>
  } catch {
    return null
  }
}

const persisted = loadPersisted()

const state = reactive<StoreState>({
  families: persisted?.families ?? JSON.parse(JSON.stringify(mockFamilies)) as Family[],
  visits: persisted?.visits ?? JSON.parse(JSON.stringify(mockVisits)) as Visit[],
  user: persisted?.user ?? JSON.parse(JSON.stringify(mockUser)) as UserProfile,
  reminders: persisted?.reminders ?? JSON.parse(JSON.stringify(mockReminders)) as Reminder[],
  currentId: persisted?.currentId ?? null,
  loggedIn: persisted?.loggedIn ?? false
})

function persist(): void {
  const snap: StoreState = JSON.parse(JSON.stringify(state)) as StoreState
  uni.setStorageSync(STORAGE_KEY, JSON.stringify(snap))
}

/**
 * 接口预留（fire-and-forget）：非 mock 时把写操作同步到后端。
 * 真实联调时改为 await 并以服务端返回为准（如回填服务端生成的 id）。
 */
function syncRemote(op: () => Promise<unknown>): void {
  if (USE_MOCK) return
  op().catch((e) => console.error('[store] 同步后端失败：', e))
}

/* ---------- 查询方法（对应源 BZ 方法） ---------- */

function family(id: string | null): Family | null {
  if (!id) return null
  return state.families.find((f) => f.id === id) ?? null
}

/** 某家庭的全部档案（按时间倒序） */
function visitsOf(fid: string): Visit[] {
  return state.visits.filter((v) => v.familyId === fid)
}

/**
 * 本人对某档案的权限：
 * - creator  我创建的（可编辑/删除）
 * - patient  我是就诊人、家人创建（可看改不可删）
 * - readonly 同家庭其他家人的就诊（只读）
 */
function permissionOf(v: Visit): 'creator' | 'patient' | 'readonly' {
  if (v.createdByMe) return 'creator'
  if (v.self) return 'patient'
  return 'readonly'
}

/** 全部进行中（未结束）就诊 */
function ongoingAll(): Visit[] {
  return state.visits.filter((v) => v.stage !== 'done')
}

/** 本人未结束就诊 */
function ongoingSelf(): Visit[] {
  return state.visits.filter((v) => v.stage !== 'done' && v.self)
}

function setCurrent(id: string): void {
  state.currentId = id
  persist()
}

const currentVisit = computed<Visit | null>(
  () => state.visits.find((v) => v.id === state.currentId) ?? null
)

/* ---------- 变更方法 ---------- */

interface CreateVisitInput {
  familyId: string | null
  patientId: string
  dept: string
  date: string
  doctor: string
  place: string
}

function createVisit(input: CreateVisitInput): Visit {
  const id = 'v' + Date.now()
  const v: Visit = {
    id,
    familyId: input.familyId ?? 'self',
    patientId: input.patientId,
    patientName: state.user.nick,
    creatorName: state.user.nick,
    self: true,
    dept: input.dept,
    date: input.date,
    doctor: input.doctor,
    place: input.place,
    stage: 'pre',
    chief: false,
    meds: [],
    checks: [],
    summary: [],
    createdByMe: true
  }
  state.visits.unshift(v)
  state.currentId = id
  persist()
  syncRemote(() => postVisit(v))
  return v
}

/** 复制为复诊草稿（对应 BZ.cloneAsFollowup） */
function cloneAsFollowup(id: string): Visit | null {
  const src = state.visits.find((x) => x.id === id)
  if (!src) return null
  const v: Visit = JSON.parse(JSON.stringify(src)) as Visit
  v.id = 'v' + Date.now()
  v.date = '今天'
  v.stage = 'pre'
  v.chief = true
  v.summary = []
  v.checks = []
  state.visits.unshift(v)
  state.currentId = v.id
  persist()
  syncRemote(() => cloneVisit(id))
  return v
}

/** 分享档案到指定家庭（对应 BZ.shareVisit） */
function shareVisit(id: string, fid: string): Visit | null {
  const v = state.visits.find((x) => x.id === id)
  if (!v) return null
  v.familyId = fid
  persist()
  syncRemote(() => shareVisitApi(id, fid))
  return v
}

/** 更新某档案阶段 */
function setStage(id: string, stage: Visit['stage']): void {
  const v = state.visits.find((x) => x.id === id)
  if (v) {
    v.stage = stage
    persist()
    syncRemote(() => putVisit(id, { stage }))
  }
}

/** 标记主诉已整理 */
function markChief(id: string): void {
  const v = state.visits.find((x) => x.id === id)
  if (v) {
    v.chief = true
    persist()
    syncRemote(() => putVisit(id, { chief: true }))
  }
}

/** 结束就诊（stage=done） */
function finishVisit(id: string): void {
  const v = state.visits.find((x) => x.id === id)
  if (!v) return
  v.stage = 'done'
  persist()
  syncRemote(() => finishVisitApi(id))
}

/** 更新用户资料 */
function updateUser(patch: Partial<UserProfile>): void {
  Object.assign(state.user, patch)
  persist()
  syncRemote(() => putUser(patch))
}

function setLoggedIn(value: boolean): void {
  state.loggedIn = value
  persist()
}

/** 清空全部数据（冷启动态，对应 aiBootCold） */
function clearAll(): void {
  state.families.splice(0)
  state.visits.splice(0)
  persist()
}

/** 重置为 mock 种子（对应 aiLoadDemo） */
function resetToSeed(): void {
  state.families.splice(0, state.families.length, ...(JSON.parse(JSON.stringify(mockFamilies)) as Family[]))
  state.visits.splice(0, state.visits.length, ...(JSON.parse(JSON.stringify(mockVisits)) as Visit[]))
  persist()
}

/**
 * 从接口层刷新全部数据（页面 onShow 可调用）。
 * mock 模式下为 no-op（数据即演示数据，避免覆盖本地演示态）；
 * 接入真实后端后，这里是读接口的统一入口。
 */
async function hydrate(): Promise<void> {
  if (USE_MOCK) return
  const [u, fams, rems] = await Promise.all([fetchProfile(), fetchFamilies(), fetchReminders()])
  state.user = u
  state.families = fams
  state.reminders = rems
  const groups = await Promise.all(fams.map((f) => fetchVisits(f.id)))
  state.visits = groups.flat()
  persist()
}

/** 提醒列表（对应 BZ.reminders()） */
function reminders(): Reminder[] {
  return state.reminders
}

export const store = {
  state,
  currentVisit,
  family,
  visitsOf,
  permissionOf,
  ongoingAll,
  ongoingSelf,
  setCurrent,
  createVisit,
  cloneAsFollowup,
  shareVisit,
  setStage,
  markChief,
  finishVisit,
  updateUser,
  setLoggedIn,
  clearAll,
  resetToSeed,
  reminders,
  hydrate,
  persist
}

export type Store = typeof store
