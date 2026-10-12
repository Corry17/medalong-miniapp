<script setup lang="ts">
/**
 * 伴诊（对应线上 #page-consult，注册版 0929）。
 * 页内视图（ref 状态，不拆路由）：
 *   main    主视图：日期条 / 家庭·就诊人 / 三模块
 *   remote  远程陪诊：就诊卡 / 进度节点 / 实时转写流 / 悄悄话
 *   pre     诊前协同整理：主诉 + 观察勾选 + 主诉草稿
 *   summary 就诊摘要
 *   reminds 吃药/复诊提醒
 * “同步给家人/好友”弹层（微信好友多选）也在页内 ref 控制。
 */
import { computed, ref } from 'vue'
import { onShow, onHide } from '@dcloudio/uni-app'
import SvgIcon from '@/components/SvgIconF.vue'
import NotifCenter from '@/components/NotifCenter.vue'
import SupplementSheet from '@/components/SupplementSheet.vue'
import { familyContext, ensureFamily, setDate, setVisit } from '@/store/family'
import {
  fetchArchiveRows,
  fetchChatMsgs,
  fetchConsultFamilyCard,
  fetchDateOptions,
  fetchNotifications,
  fetchObservationGroups,
  fetchReminds,
  fetchSaidComplaint,
  fetchSummaryMedications,
  fetchSupplementFriends,
  fetchVisitStages,
} from '@/utils/api-family'
import type {
  AppNotification,
  ArchiveRow,
  ChatMsg,
  ConsultFamilyCard,
  DateOption,
  ObservationGroup,
  PersonOption,
  RemindItem,
  SummaryMedication,
  SupplementFriend,
  VisitStage,
} from '@/types/family'

type ConsultView = 'main' | 'remote' | 'pre' | 'summary' | 'reminds'

const view = ref<ConsultView>('main')
const showNotif = ref(false)

/* ---------- 主视图数据 ---------- */
const dates = ref<DateOption[]>([])
const familyCard = ref<ConsultFamilyCard | null>(null)
const stages = ref<VisitStage[]>([])
const archives = ref<ArchiveRow[]>([])
const notifications = ref<AppNotification[]>([])
const hasUnreadNotif = computed(() => notifications.value.some((n) => n.dot))

/* ---------- 远程陪伴 ---------- */
const chatMsgs = ref<ChatMsg[]>([])

/* ---------- 诊前协同 ---------- */
const saidComplaint = ref('')
const obsGroups = ref<ObservationGroup[]>([])
const customObs = ref('')
const showDraft = ref(false)
const draftAddText = ref('睡眠变差、情绪偏低')

/* ---------- 摘要 ---------- */
const summaryMeds = ref<SummaryMedication[]>([])

/* ---------- 提醒 ---------- */
const reminds = ref<RemindItem[]>([])

/* ---------- 微信好友多选弹层 ---------- */
const showScs = ref(false)
const scsFriends = ref<SupplementFriend[]>([])
const scsCount = computed(() => scsFriends.value.filter((f) => f.picked).length)

/* ---------- 选中态（日期/就诊人）----------
   存在全局家庭上下文里，页面切换后回来仍停在原来那次就诊上 */
const selectedDateId = computed(() => familyContext.dateId)
const selectedPersonId = computed(() => familyContext.visitId)

onShow(async () => {
  if (!(await ensureFamily())) return
  const fid = familyContext.familyId

  notifications.value = await fetchNotifications()

  dates.value = await fetchDateOptions(fid)
  // 缓存里的日期可能已经不在列表里（跨天了），以列表为准重新选
  if (!dates.value.some((d) => d.id === familyContext.dateId)) {
    setDate(dates.value.find((d) => d.selected)?.id ?? dates.value[0]?.id ?? '')
  }

  familyCard.value = await fetchConsultFamilyCard(fid, familyContext.dateId)
  const persons = familyCard.value?.persons ?? []
  // 就诊人换成别的了，之前那次就诊就不该继续用
  if (!persons.some((x) => x.id === familyContext.visitId)) {
    setVisit(persons.find((x) => x.selected)?.id ?? persons[0]?.id ?? '')
  }
  await loadVisitScoped()

  archives.value = await fetchArchiveRows(fid, familyContext.dateId)
  reminds.value = (await fetchReminds(fid)).map((r) => ({ ...r }))

  // 支持从首页大卡/通知/通知中心带参进入指定视图
  const app = getApp<{ globalData?: Record<string, unknown> }>()
  const target = app.globalData?.consultView
  if (
    target === 'remote' ||
    target === 'pre' ||
    target === 'summary' ||
    target === 'reminds'
  ) {
    goView(target)
    app.globalData = { ...(app.globalData || {}), consultView: '' }
  }
})

/** 依赖「哪次就诊」的那几块；切换就诊人或进入 remote/pre/summary 视图时重拉 */
async function loadVisitScoped(): Promise<void> {
  const vid = familyContext.visitId
  if (!vid) return
  const [msgs, meds, st, said, obs, friends] = await Promise.all([
    fetchChatMsgs(vid),
    fetchSummaryMedications(vid),
    fetchVisitStages(vid),
    fetchSaidComplaint(vid),
    fetchObservationGroups(vid),
    fetchSupplementFriends(vid)
  ])
  chatMsgs.value = msgs
  summaryMeds.value = meds
  stages.value = st
  saidComplaint.value = said
  obsGroups.value = obs
  scsFriends.value = friends.map((f) => ({ ...f }))
}


onHide(() => {
  resetPre()
})

/* ============ 视图切换 ============ */
function goView(v: ConsultView) {
  if (v === 'pre') resetPre()
  view.value = v
}
function backMain() {
  resetPre()
  view.value = 'main'
}

/* ============ 日期 / 就诊人 ============ */
function pickDate(d: DateOption) {
  setDate(d.id)
  void loadVisitScoped()
}
function pickPerson(p: PersonOption) {
  setVisit(p.id)
  void loadVisitScoped()
}

/* ============ 诊前观察 ============ */
const pickedObs = computed(() => {
  const set = new Set<string>()
  obsGroups.value.forEach((g) => g.items.forEach((i) => i.picked && set.add(i.id)))
  return set
})
function isPicked(id: string) {
  return pickedObs.value.has(id)
}
function toggleObs(id: string) {
  for (const g of obsGroups.value) {
    for (const i of g.items) {
      if (i.id === id) i.picked = !i.picked
    }
  }
}
const collectedObs = computed(() => {
  const parts: string[] = []
  obsGroups.value.forEach((g) => g.items.forEach((i) => i.picked && parts.push(i.label)))
  if (customObs.value.trim()) parts.push(customObs.value.trim())
  return parts
})
const addCountText = computed(() =>
  collectedObs.value.length ? `已选 ${collectedObs.value.length}` : '未选',
)
function resetPre() {
  obsGroups.value.forEach((g) => g.items.forEach((i) => (i.picked = false)))
  customObs.value = ''
  showDraft.value = false
  draftAddText.value = '睡眠变差、情绪偏低'
}
function generateDraft() {
  if (collectedObs.value.length === 0) return
  draftAddText.value = collectedObs.value.join('、')
  showDraft.value = true
}

/* ============ 微信好友多选弹层 ============ */
function openScs() {
  generateDraft()
  showScs.value = true
}
function toggleScsFriend(i: number) {
  scsFriends.value[i].picked = !scsFriends.value[i].picked
}
function onScsConfirm(count: number) {
  if (!count) return
  showScs.value = false
  uni.showToast({ title: `主诉补充已同步给 ${count} 位家人/好友`, icon: 'none' })
}

/* ============ 提醒 ============ */
function confirmRemind(i: number) {
  reminds.value[i].confirmed = true
  setTimeout(() => {
    reminds.value.splice(i, 1)
  }, 600)
}

/* ============ 悄悄话 ============ */
const whisperInput = ref('')
function quickWhisper(text: string) {
  whisperInput.value = text
}
function sendWhisper() {
  if (whisperInput.value.trim()) whisperInput.value = ''
}
function onNotifGo(target: string) {
  showNotif.value = false
  goView(target as ConsultView)
}
</script>

<template>
  <view class="page-root">
    <!-- ================= 主视图 ================= -->
    <scroll-view v-if="view === 'main'" scroll-y class="page-scroll">
      <view class="page-body consult-body">
        <view class="navbar">
          <view class="sub-back" @click="backMain">
            <SvgIcon name="icons/back-ink.svg" :size="18" />
          </view>
          <text class="brand nav-center">就诊</text>
          <view class="bell-plain" @click="showNotif = true">
            <SvgIcon name="icons/bell-ink.svg" :size="20" />
            <view v-if="hasUnreadNotif" class="plain-bell-dot"></view>
          </view>
        </view>

        <!-- 日期条 -->
        <scroll-view scroll-x class="date-bar" :show-scrollbar="false">
          <view
            v-for="d in dates"
            :key="d.id"
            class="date-pill"
            :class="selectedDateId === d.id ? 'is-on' : ''"
            @click="pickDate(d)"
          >
            <view class="dp-label">{{ d.label }}</view>
            <view class="dp-sub">{{ d.sub }}</view>
          </view>
        </scroll-view>

        <!-- 家庭 · 就诊人 -->
        <view v-if="familyCard" class="card family-pick">
          <view class="fp-row">
            <view class="fp-ava">
              <SvgIcon name="icons/users-coral.svg" :size="18" />
            </view>
            <view class="fp-info">
              <view class="fp-name">{{ familyCard.familyName }}</view>
              <view class="fp-sub">{{ familyCard.familySub }}</view>
            </view>
            <SvgIcon name="icons/chevron-gray.svg" :size="18" />
          </view>

          <view class="person-select">
            <view
              v-for="p in familyCard.persons"
              :key="p.id"
              class="person-pill"
              :class="selectedPersonId === p.id ? 'is-on' : ''"
              @click="pickPerson(p)"
            >
              <view class="pp-label">{{ p.label }}</view>
              <view class="pp-sub">{{ p.sub }}</view>
            </view>
          </view>
        </view>

        <!-- 三模块 -->
        <template v-for="s in stages" :key="s.id">
          <view class="stage-label">
            <view class="stage-index" :class="`is-${s.kind}`">{{ s.index }}</view>
            <text class="stage-name">{{ s.title }}</text>
            <text class="stage-desc-text">{{ s.desc }}</text>
          </view>

          <view
            v-for="r in s.rows"
            :key="r.id"
            class="card stage-card"
            @click="goView(r.target)"
          >
            <view class="sc-time">
              <view class="sc-t">{{ r.time }}</view>
              <view
                class="sc-tag"
                :class="r.timeTagKind === 'green' ? 'is-green' : 'is-ink'"
              >
                {{ r.timeTag }}
              </view>
            </view>
            <view class="sc-sep"></view>
            <view class="sc-body">
              <view class="sc-title">{{ r.title }}</view>
              <view class="sc-sub">{{ r.sub }}</view>
            </view>
            <view v-if="r.target === 'pre'" class="sc-status">待开始</view>
            <view v-else class="sc-enter">
              <view class="sc-enter-dot"></view>进入远程陪诊
            </view>
            <SvgIcon name="icons/chevron-gray.svg" :size="16" />
          </view>
        </template>

        <!-- 模块③ 就诊后 -->
        <view class="stage-label">
          <view class="stage-index is-yellow">3</view>
          <text class="stage-name">诊后归档</text>
          <text class="stage-desc-text">摘要 · 提醒 · 归档</text>
        </view>

        <view class="card archive-card">
          <view
            v-for="(a, i) in archives"
            :key="a.id"
            class="archive-line"
            :class="i < archives.length - 1 ? 'has-border' : ''"
            @click="goView(a.target)"
          >
            <view class="ar-ic" :style="{ background: a.iconBg, color: a.iconColor }">
              <SvgIcon
                :name="
                  a.id === 'a1'
                    ? 'icons/file-coral.svg'
                    : a.id === 'a2'
                      ? 'icons/bell-ink.svg'
                      : 'icons/clock-coral.svg'
                "
                :size="18"
              />
            </view>
            <view class="ar-body">
              <view class="ar-title">{{ a.title }}</view>
              <view class="ar-sub">{{ a.sub }}</view>
            </view>
            <view v-if="a.badge" class="ar-badge">{{ a.badge }}</view>
            <SvgIcon name="icons/chevron-gray.svg" :size="16" />
          </view>
        </view>

        <view class="disclaimer">主诉由 AI 整理，仅供就诊参考，不做诊断</view>
      </view>
    </scroll-view>

    <!-- ================= 远程陪诊 ================= -->
    <scroll-view v-if="view === 'remote'" scroll-y class="page-scroll">
      <view style="padding: 4rpx 26rpx 12rpx">
        <view class="sub-navbar">
          <view class="sub-back" @click="backMain">
            <SvgIcon name="icons/back-ink.svg" :size="18" />
          </view>
          <text class="sub-title">远程陪诊</text>
          <view class="sub-side">
            <view
              style="display: flex; align-items: center; gap: 8rpx; background: #E8F8F1; color: #10B981; padding: 6rpx 18rpx; border-radius: 22rpx"
            >
              <text style="width: 10rpx; height: 10rpx; border-radius: 50%; background: #10B981"></text>
              <text style="font-size: 22rpx; font-weight: 600">剩余 20:00</text>
            </view>
          </view>
        </view>

        <!-- 当前就诊卡 -->
        <view
          style="background: #fff; border-radius: 24rpx; padding: 20rpx 26rpx; margin-bottom: 16rpx; border: 4rpx solid #FF8C69; display: flex; align-items: center; gap: 22rpx"
        >
          <view
            style="width: 76rpx; height: 76rpx; border-radius: 22rpx; background: #FFF0EB; display: flex; align-items: center; justify-content: center; flex-shrink: 0"
          >
            <SvgIcon name="icons/heart-coral.svg" :size="19" />
          </view>
          <view style="flex: 1; min-width: 0">
            <view style="display: flex; align-items: center; gap: 12rpx; margin-bottom: 4rpx">
              <text style="font-size: 28rpx; font-weight: 800; color: #1A1A2E">老年医学科</text>
              <view style="display: flex; align-items: center; gap: 6rpx">
                <text style="width: 10rpx; height: 10rpx; border-radius: 50%; background: #10B981"></text>
                <text style="font-size: 20rpx; color: #10B981; font-weight: 700">陪诊中</text>
              </view>
            </view>
            <view style="font-size: 22rpx; color: #5C5C6D">妈 王秀兰 · 张明主任 · 09:30</view>
          </view>
        </view>

        <!-- 实时转写头部 -->
        <view style="display: flex; align-items: center; gap: 14rpx; margin-bottom: 12rpx">
          <text style="font-size: 28rpx; font-weight: 700; color: #1A1A2E">实时转写</text>
          <text style="background: #E8F8F1; color: #10B981; padding: 4rpx 16rpx; border-radius: 20rpx; font-size: 20rpx; font-weight: 600">转写正常</text>
          <text
            style="margin-left: auto; background: #FF8C69; color: #fff; padding: 10rpx 20rpx; border-radius: 20rpx; font-size: 22rpx; font-weight: 600"
          >帮AI确认谁是谁</text>
        </view>

        <!-- 会话流卡片：消息滚动 + 底部悄悄话输入 -->
        <view
          style="background: #FAF7F3; border-radius: 28rpx; border: 3rpx solid #FFE0D6; height: 860rpx; display: flex; flex-direction: column; overflow: hidden"
        >
          <scroll-view scroll-y style="flex: 1; padding: 20rpx 24rpx">
            <template v-for="m in chatMsgs" :key="m.id">
              <!-- 左：诊室内说话人 -->
              <view v-if="m.side === 'left'" style="margin-bottom: 20rpx">
                <view style="display: flex; align-items: center; gap: 10rpx; margin-bottom: 6rpx">
                  <text style="background: #FFF0EB; color: #FF8C69; padding: 2rpx 12rpx; border-radius: 12rpx; font-size: 18rpx; font-weight: 600">{{ m.speaker }}</text>
                  <text style="font-size: 20rpx; color: #9A9AAB">{{ m.voice }}</text>
                </view>
                <view style="background: #fff; border-radius: 8rpx 24rpx 24rpx 24rpx; padding: 18rpx 24rpx; font-size: 26rpx; color: #1A1A2E; line-height: 1.55">
                  {{ m.text }}
                </view>
              </view>

              <!-- 右：家属悄悄话 / AI 提醒 -->
              <view v-else style="display: flex; justify-content: flex-end; margin-bottom: 20rpx">
                <view style="max-width: 78%">
                  <view style="font-size: 20rpx; color: #9A9AAB; margin-bottom: 6rpx; text-align: right">{{ m.head }}</view>
                  <view
                    v-if="m.bubble === 'ai'"
                    style="background: #FFF5EB; border: 3rpx solid #ffd9c8; border-radius: 24rpx 8rpx 24rpx 24rpx; padding: 18rpx 24rpx; font-size: 26rpx; color: #1A1A2E; line-height: 1.55"
                  >
                    {{ m.text }}
                  </view>
                  <view
                    v-else
                    style="background: #FFF0EB; border-radius: 24rpx 8rpx 24rpx 24rpx; padding: 18rpx 24rpx; font-size: 26rpx; color: #1A1A2E; line-height: 1.55"
                  >
                    {{ m.text }}
                  </view>
                </view>
              </view>
            </template>
          </scroll-view>

          <!-- 底部悄悄话输入区 -->
          <view
            style="border-top: 2rpx dashed #FFE0D6; padding: 16rpx 24rpx 20rpx; background: #FAF7F3; flex-shrink: 0"
          >
            <view style="font-size: 20rpx; color: #FF8C69; font-weight: 700; margin-bottom: 12rpx; display: flex; align-items: center; gap: 8rpx">
              <SvgIcon name="icons/chat-coral.svg" :size="12" />
              <text>悄悄给妈妈递一句（仅她可见，不发声）</text>
            </view>
            <view style="display: flex; gap: 12rpx; margin-bottom: 12rpx">
              <button class="rc-q" @click="quickWhisper('要不要改药')">要不要改药</button>
              <button class="rc-q" @click="quickWhisper('下次何时复诊')">下次何时复诊</button>
              <button class="rc-q" @click="quickWhisper('还需注意什么')">还需注意什么</button>
            </view>
            <view style="display: flex; gap: 14rpx">
              <input
                v-model="whisperInput"
                placeholder="自己写一句…"
                placeholder-class="rc-input-ph"
                style="flex: 1; padding: 18rpx 24rpx; border: 3rpx solid #FFE0D6; border-radius: 20rpx; font-size: 24rpx; background: #fff"
              />
              <button
                style="padding: 18rpx 36rpx; background: #FF8C69; color: #fff; border: none; border-radius: 20rpx; font-size: 26rpx; font-weight: 700"
                @click="sendWhisper"
              >发送</button>
            </view>
          </view>
        </view>

        <!-- 合规说明：不录音、不保存音频，仅文字可删除 -->
        <view style="margin-top: 14rpx; font-size: 21rpx; color: #9A9AAB; line-height: 1.6">
          陪伴过程不录音、不保存音频，仅以文字转写协助沟通，文字记录可随时删除。
        </view>

        <view
          style="width: 100%; margin-top: 16rpx; padding: 24rpx; border: 3rpx solid #FF8C69; background: #fff; border-radius: 26rpx; font-size: 28rpx; font-weight: 700; color: #e85a34; display: flex; align-items: center; justify-content: center"
          @click="goView('summary')"
        >结束陪伴并生成摘要</view>
      </view>
    </scroll-view>

    <!-- ================= 诊前协同整理 ================= -->
    <scroll-view v-if="view === 'pre'" scroll-y class="page-scroll">
      <view style="padding: 12rpx 28rpx 20rpx">
        <view class="sub-navbar">
          <view class="sub-back" @click="backMain">
            <SvgIcon name="icons/back-ink.svg" :size="18" />
          </view>
          <text class="sub-title">诊前协同整理</text>
          <view class="sub-side" style="width: 60rpx"></view>
        </view>

        <!-- 就诊信息条 -->
        <view
          style="background: linear-gradient(135deg, #FFF1EA, #FFE7DB); border-radius: 24rpx; padding: 20rpx 26rpx; margin-bottom: 18rpx; display: flex; align-items: center; gap: 18rpx"
        >
          <SvgIcon name="icons/clock-coral.svg" :size="17" />
          <view style="font-size: 24rpx; line-height: 1.45">
            <text style="font-weight: 700; color: #1A1A2E">明早 09:30 老年医学科复诊</text>
            <text style="color: #5C5C6D"> · 张明主任。玉兔AI正和妈妈语音整理主诉，您可补充观察。</text>
          </view>
        </view>

        <!-- 妈妈已说出的主诉 -->
        <view class="card" style="padding: 22rpx 26rpx; margin-bottom: 18rpx">
          <view style="display: flex; align-items: center; gap: 14rpx; margin-bottom: 16rpx">
            <SvgIcon name="icons/chat-coral.svg" :size="17" />
            <text style="font-size: 28rpx; font-weight: 700; color: #1A1A2E">妈妈已说出的主诉</text>
          </view>
          <view style="background: #FAF7F3; border-radius: 20rpx; padding: 20rpx 24rpx; font-size: 24rpx; line-height: 1.7; color: #FF8C69; font-weight: 600">
            {{ saidComplaint }}
          </view>
        </view>

        <!-- 勾选观察 -->
        <view class="card" style="padding: 8rpx 8rpx 12rpx; margin-bottom: 20rpx">
          <view style="display: flex; align-items: center; gap: 14rpx; padding: 22rpx 20rpx 14rpx">
            <SvgIcon name="icons/users-coral.svg" :size="17" />
            <text style="font-size: 28rpx; font-weight: 700; color: #1A1A2E">勾选您观察到的情况</text>
            <text style="margin-left: auto; font-size: 22rpx; font-weight: 700; color: #9A9AAB">{{ addCountText }}</text>
          </view>

          <template v-for="g in obsGroups" :key="g.title">
            <view class="obs-cat">{{ g.title }}</view>
            <view
              v-for="i in g.items"
              :key="i.id"
              class="obs-row"
              :class="isPicked(i.id) ? 'on' : ''"
              @click="toggleObs(i.id)"
            >
              <view class="obs-box"></view>
              <text class="obs-label">{{ i.label }}</text>
              <text class="obs-val">{{ i.value }}</text>
            </view>
          </template>

          <!-- 自定义一句 -->
          <view style="padding: 22rpx 20rpx 8rpx">
            <input
              v-model="customObs"
              placeholder="或自己写一句其他观察…"
              placeholder-class="rc-input-ph"
              style="width: 100%; box-sizing: border-box; background: #FAF7F3; padding: 20rpx 26rpx; border-radius: 20rpx; font-size: 24rpx"
            />
          </view>
        </view>

        <!-- 同步给家人/好友（对齐线上：本视图仅此一个入口按钮） -->
        <view
          style="width: 100%; padding: 28rpx; background: #fff; color: #FF8C69; border: 3rpx solid #FF8C69; border-radius: 28rpx; font-size: 28rpx; font-weight: 700; display: flex; align-items: center; justify-content: center; gap: 16rpx; margin-bottom: 20rpx"
          @click="openScs"
        >
          <SvgIcon name="icons/userplus-coral.svg" :size="18" />
          同步给家人/好友 · 作为主诉补充
        </view>

        <!-- 主诉草稿（生成后显示） -->
        <view v-if="showDraft" class="pre-draft reveal">
          <view class="pre-draft-head">
            <SvgIcon name="icons/file-coral.svg" :size="17" />
            <text>就诊卡 · 主诉草稿</text>
            <view style="margin-left: auto; display: flex; align-items: center; gap: 8rpx">
              <text style="width: 10rpx; height: 10rpx; border-radius: 50%; background: #7fd6b2"></text>
              <text style="font-size: 20rpx; font-weight: 600; color: #7fd6b2">已汇总</text>
            </view>
          </view>
          <view style="font-size: 24rpx; line-height: 1.85; margin-top: 14rpx; color: #e9e6f0">
            <view>① 近期头晕、晨起血压偏高（约150）</view>
            <view>② 降压药漏服数次，降糖药致胃部不适</view>
            <view>
              ③ 家属补充：{{ draftAddText }}
              <text style="color: #8b87a3"> → 想请医生评估是否调药</text>
            </view>
          </view>
          <view
            style="width: 100%; margin-top: 20rpx; padding: 24rpx; background: #FF8C69; border-radius: 24rpx; font-size: 28rpx; font-weight: 700; display: flex; align-items: center; justify-content: center"
          >同步给妈妈 · 作为就诊卡主诉</view>
        </view>
      </view>
    </scroll-view>

    <!-- ================= 就诊摘要 ================= -->
    <scroll-view v-if="view === 'summary'" scroll-y class="page-scroll">
      <view style="padding: 4rpx 26rpx 12rpx">
        <view class="sub-navbar">
          <view class="sub-back" @click="backMain">
            <SvgIcon name="icons/back-ink.svg" :size="18" />
          </view>
          <text class="sub-title">就诊摘要</text>
          <view class="sub-side" style="width: 60rpx"></view>
        </view>

        <!-- 就诊头卡 -->
        <view class="card" style="padding: 30rpx 32rpx; margin-bottom: 20rpx">
          <view style="font-size: 34rpx; font-weight: 800; color: #1A1A2E">老年医学科</view>
          <view style="font-size: 24rpx; color: #5C5C6D; margin-top: 8rpx">妈 王秀兰 · 张明主任 · 8月15日 09:30</view>
          <view style="display: flex; gap: 12rpx; margin-top: 20rpx">
            <text style="background: #FFF0EB; color: #FF8C69; padding: 6rpx 18rpx; border-radius: 18rpx; font-size: 20rpx; font-weight: 700">高血压2级</text>
            <text style="background: #EBF5FF; color: #3B82F6; padding: 6rpx 18rpx; border-radius: 18rpx; font-size: 20rpx; font-weight: 700">已调整用药</text>
          </view>
        </view>

        <!-- 医嘱大白话 -->
        <view class="card" style="padding: 30rpx 32rpx; margin-bottom: 20rpx">
          <view style="font-size: 26rpx; font-weight: 800; color: #1A1A2E; display: flex; align-items: center; gap: 14rpx; margin-bottom: 18rpx">
            <SvgIcon name="icons/info-coral.svg" :size="17" />
            医嘱大白话
          </view>
          <view style="font-size: 26rpx; color: #1A1A2E; line-height: 1.7">
            降压药从原来的换成<text style="font-weight: 800">氨氯地平</text>，每天早上吃一次。血压最近控制得还行，先吃一个月看看。如果出现<text style="font-weight: 800">头晕、胸闷、说话不清楚</text>，别等，马上来医院或打 <text style="font-weight: 800">120</text>。
          </view>
        </view>

        <!-- 用药安排 -->
        <view class="card" style="padding: 30rpx 32rpx; margin-bottom: 20rpx">
          <view style="font-size: 26rpx; font-weight: 800; color: #1A1A2E; display: flex; align-items: center; gap: 14rpx; margin-bottom: 20rpx">
            <SvgIcon name="icons/edit-coral.svg" :size="17" />
            用药安排
          </view>
          <view
            v-for="(med, i) in summaryMeds"
            :key="med.id"
            style="display: flex; gap: 20rpx; align-items: flex-start; padding: 18rpx 0"
            :class="i < summaryMeds.length - 1 ? 'has-border' : ''"
          >
            <view
              class="ar-ic"
              :style="{ background: med.iconBg, color: med.iconColor }"
              style="width: 68rpx; height: 68rpx; border-radius: 20rpx; display: flex; align-items: center; justify-content: center; flex-shrink: 0"
            >
              <SvgIcon
                :name="med.status === 'ok' ? 'icons/edit-coral.svg' : 'icons/xclose-gray.svg'"
                :size="17"
              />
            </view>
            <view style="flex: 1">
              <view style="font-size: 26rpx; font-weight: 700; color: #1A1A2E">{{ med.name }}</view>
              <view style="font-size: 22rpx; color: #5C5C6D; margin-top: 4rpx">{{ med.usage }}</view>
            </view>
            <text
              :style="
                med.status === 'ok'
                  ? 'background:#E8F8F1;color:#10B981'
                  : 'background:#FEE2E2;color:#EF4444'
              "
              style="padding: 6rpx 16rpx; border-radius: 16rpx; font-size: 20rpx; font-weight: 700"
            >{{ med.statusText }}</text>
          </view>
        </view>

        <!-- 下次复诊 -->
        <view class="card" style="padding: 30rpx 32rpx; margin-bottom: 20rpx">
          <view style="font-size: 26rpx; font-weight: 800; color: #1A1A2E; display: flex; align-items: center; gap: 14rpx; margin-bottom: 16rpx">
            <SvgIcon name="icons/calendar-amber.svg" :size="17" />
            下次复诊
          </view>
          <view style="font-size: 28rpx; font-weight: 700; color: #1A1A2E">9月15日 09:30 · 老年医学科</view>
          <view style="font-size: 22rpx; color: #5C5C6D; margin-top: 6rpx">已同步到家庭日历 · 提前 1 天提醒</view>
        </view>

        <!-- 底部操作 -->
        <view style="display: flex; gap: 18rpx; margin-bottom: 28rpx">
          <view
            style="flex: 1; background: #fff; border: 3rpx solid #FFE0D6; border-radius: 26rpx; padding: 24rpx; font-size: 26rpx; font-weight: 700; color: #5C5C6D; text-align: center"
          >转发给家人</view>
          <view
            style="flex: 1; background: #FF8C69; border-radius: 26rpx; padding: 24rpx; font-size: 26rpx; font-weight: 700; color: #fff; text-align: center"
            @click="goView('reminds')"
          >查看全部提醒</view>
        </view>
        <view style="text-align: center; padding: 12rpx 40rpx 32rpx; color: #9A9AAB; font-size: 22rpx">
          摘要由 AI 根据诊中记录整理，仅供参考，不做诊断
        </view>
      </view>
    </scroll-view>

    <!-- ================= 吃药 / 复诊提醒 ================= -->
    <scroll-view v-if="view === 'reminds'" scroll-y class="page-scroll">
      <view style="padding: 4rpx 26rpx 12rpx">
        <view class="sub-navbar">
          <view class="sub-back" @click="backMain">
            <SvgIcon name="icons/back-ink.svg" :size="18" />
          </view>
          <text class="sub-title">吃药 / 复诊提醒</text>
          <view class="sub-side" style="width: 60rpx"></view>
        </view>

        <view style="font-size: 22rpx; font-weight: 700; color: #9A9AAB; padding: 4rpx 4rpx 14rpx">
          今日 · {{ reminds.length }} 项待确认
        </view>

        <view
          v-for="(r, i) in reminds"
          :key="r.id"
          class="card"
          :style="{
            padding: '26rpx 30rpx',
            marginBottom: '18rpx',
            borderLeft: `6rpx solid ${r.kind === 'yellow' ? '#F59E0B' : '#FF8C69'}`,
            opacity: r.confirmed ? 0.5 : 1,
          }"
        >
          <view style="display: flex; align-items: center; gap: 18rpx">
            <view
              :style="{ background: r.kind === 'yellow' ? '#FFF8E1' : '#FFF0EB' }"
              style="width: 72rpx; height: 72rpx; border-radius: 20rpx; display: flex; align-items: center; justify-content: center; flex-shrink: 0"
            >
              <SvgIcon
                :name="r.kind === 'yellow' ? 'icons/calendar-amber.svg' : 'icons/edit-coral.svg'"
                :size="18"
              />
            </view>
            <view style="flex: 1">
              <view style="font-size: 26rpx; font-weight: 700; color: #1A1A2E">{{ r.title }}</view>
              <view style="font-size: 22rpx; color: #5C5C6D; margin-top: 4rpx">{{ r.sub }}</view>
            </view>
          </view>
          <view v-if="r.actionable" style="display: flex; gap: 14rpx; margin-top: 20rpx">
            <view
              :style="{ background: r.confirmed ? '#10B981' : '#FF8C69' }"
              style="flex: 1; color: #fff; border-radius: 20rpx; padding: 18rpx; font-size: 24rpx; font-weight: 700; text-align: center"
              @click="confirmRemind(i)"
            >{{ r.confirmed ? '✓ 已确认' : '确认已吃' }}</view>
            <view
              style="flex: 1; background: #fff; border: 3rpx solid #FFE0D6; border-radius: 20rpx; padding: 18rpx; font-size: 24rpx; font-weight: 700; color: #5C5C6D; text-align: center"
            >稍后提醒</view>
          </view>
        </view>

        <!-- 升级通知说明 -->
        <view
          style="background: #fff; border-radius: 24rpx; padding: 24rpx 28rpx; margin-top: 24rpx; display: flex; gap: 18rpx; align-items: flex-start"
        >
          <SvgIcon name="icons/info-coral.svg" :size="17" />
          <view style="font-size: 22rpx; color: #5C5C6D; line-height: 1.6">
            如果家人到点没确认，玉兔AI 会先再提醒一次；连续漏确认会自动通知你和其他家属。
          </view>
        </view>
      </view>
    </scroll-view>

    <!-- ================= 通知中心 ================= -->
    <NotifCenter v-if="showNotif" @close="showNotif = false" @go="onNotifGo" />

    <!-- 同步给家人/好友：选择微信好友 → 发送（对应线上 #scs-mask） -->
    <SupplementSheet
      v-if="showScs"
      :friends="scsFriends"
      :observation-count="collectedObs.length"
      @cancel="showScs = false"
      @confirm="onScsConfirm"
    />
  </view>
</template>
