// 全局响应式数据 store。
//
// 服务端是唯一事实来源：启动/回前台时 hydrate() 拉取，写操作 await 接口并采用
// 服务端回传的实体（id、stage、派生字段都由服务端定）。本地 storage 只当冷启动缓存，
// 用来在接口回来前先把上次的画面铺出来，不作为数据依据。
import { reactive, computed } from 'vue'
import type { Family, Visit, UserProfile, Reminder } from '@/types/patient'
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
  putUser,
  putDefaultView as apiPutDefaultView,
  type CreateVisitPayload
} from '@/api/patient'

/** 还没拉到 /users/me 之前的占位，避免每个页面都写空值判断 */
const EMPTY_USER: UserProfile = {
  nick: '',
  avatarChar: '',
  avatarColor: 0,
  identity: 'patient',
  boundPhone: ''
}

interface StoreState {
  families: Family[]
  visits: Visit[]
  user: UserProfile
  reminders: Reminder[]
  /** 当前就诊 ID */
  currentId: string | null
  /** 是否已完成登录 */
  loggedIn: boolean
  /** hydrate 正在进行，避免页面 onShow 重复拉 */
  loading: boolean
}

const STORAGE_KEY = 'yutu_banzhen_state_v1'

function loadCached(): Partial<StoreState> | null {
  try {
    const raw = uni.getStorageSync(STORAGE_KEY)
    if (!raw) return null
    return JSON.parse(raw as string) as Partial<StoreState>
  } catch {
    return null
  }
}

const cached = loadCached()

const state = reactive<StoreState>({
  families: cached?.families ?? [],
  visits: cached?.visits ?? [],
  user: cached?.user ?? EMPTY_USER,
  reminders: cached?.reminders ?? [],
  currentId: cached?.currentId ?? null,
  loggedIn: cached?.loggedIn ?? false,
  loading: false
})

function persist(): void {
  uni.setStorageSync(STORAGE_KEY, JSON.stringify(state))
}

/* ---------- 查询方法 ---------- */

function family(id: string | null): Family | null {
  if (!id) return null
  return state.families.find((f) => f.id === id) ?? null
}

/** 某家庭的全部档案（服务端已按日期倒序） */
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

/** 用服务端回传的档案替换本地同 id 条目；不存在则插到最前 */
function upsertVisit(v: Visit): void {
  const i = state.visits.findIndex((x) => x.id === v.id)
  if (i >= 0) state.visits.splice(i, 1, v)
  else state.visits.unshift(v)
}

/* ---------- 变更方法（全部 await，以服务端返回为准） ---------- */

/** 发起新就诊，返回服务端生成的档案（含 id） */
async function createVisit(input: CreateVisitPayload): Promise<Visit> {
  const v = await postVisit(input)
  upsertVisit(v)
  state.currentId = v.id
  persist()
  return v
}

/** 复制为复诊草稿 */
async function cloneAsFollowup(id: string): Promise<Visit | null> {
  const v = await cloneVisit(id)
  upsertVisit(v)
  state.currentId = v.id
  persist()
  return v
}

/** 分享档案到指定家庭 */
async function shareVisit(id: string, fid: string): Promise<Visit | null> {
  const v = await shareVisitApi(id, fid)
  upsertVisit(v)
  persist()
  return v
}

async function setStage(id: string, stage: Visit['stage']): Promise<void> {
  upsertVisit(await putVisit(id, { stage }))
  persist()
}

/** 标记主诉已整理 */
async function markChief(id: string): Promise<void> {
  upsertVisit(await putVisit(id, { chief: true }))
  persist()
}

/** 结束就诊；服务端顺带生成摘要与提醒，所以完成后重拉这两块 */
async function finishVisit(id: string): Promise<void> {
  upsertVisit(await finishVisitApi(id))
  state.reminders = await fetchReminders()
  persist()
}

async function updateUser(patch: Partial<UserProfile>): Promise<void> {
  state.user = await putUser(patch)
  persist()
}

/** 写界面视角（后端已实现的那条） */
async function putDefaultView(view: 'self' | 'family'): Promise<void> {
  state.user = await apiPutDefaultView(view)
  persist()
}

function setLoggedIn(value: boolean): void {
  state.loggedIn = value
  persist()
}

/** 清空全部数据（登出 / 冷启动态） */
function clearAll(): void {
  state.families.splice(0)
  state.visits.splice(0)
  state.reminders.splice(0)
  state.user = EMPTY_USER
  state.currentId = null
  persist()
}

/**
 * 拉取全部数据。页面 onShow 调用；失败时保留上次的缓存画面，
 * 由调用方决定是否提示——冷启动断网不该把用户挡在空白页外。
 */
async function hydrate(): Promise<void> {
  if (state.loading) return
  state.loading = true
  try {
    const [u, fams, rems] = await Promise.all([
      fetchProfile(),
      fetchFamilies(),
      fetchReminders()
    ])
    state.user = u
    state.families = fams
    state.reminders = rems
    const groups = await Promise.all(fams.map((f) => fetchVisits(f.id)))
    state.visits = groups.flat()
    persist()
  } finally {
    state.loading = false
  }
}

/** 提醒列表 */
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
  putDefaultView,
  setLoggedIn,
  clearAll,
  reminders,
  hydrate,
  persist
}

export type Store = typeof store
