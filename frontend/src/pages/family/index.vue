<template>
  <view class="family-page">
    <scroll-view class="fm-scroll" scroll-y>
      <view class="fam-title">谁能看我的什么</view>

      <!-- 共享总开关卡 -->
      <view class="card">
        <view class="fam-head">
          <view class="ui-ic ic-box"><SvgIcon :name="13" color="#FF8C69" /></view>
          <view class="fh-info">
            <view class="fh-name">{{ primaryFamily ? primaryFamily.name : '我的家庭' }}（您是家长）</view>
            <view class="fh-sub">已绑定 <text class="b">{{ families.length }}</text> 位家人 · 1 个邀请待处理</view>
          </view>
          <text v-if="shareOn" class="badge badge-green">共享中</text>
        </view>
        <view class="share-btn" :class="{ off: !shareOn }" hover-class="tap-dim" @click="toggleShare">
          <view class="share-dot" :class="{ off: !shareOn }"></view>
          <text>{{ shareOn ? '正在共享 · 点一下全部暂停' : '已暂停 · 点一下恢复共享' }}</text>
        </view>
        <view class="small-note">总开关：暂停后所有家人立刻看不到您的新信息（授权不删除，可随时恢复）</view>
      </view>

      <!-- 邀请待处理卡 -->
      <view v-if="invitePending" class="card invite-card">
        <view class="invite-row">
          <view class="mem-avatar">勇</view>
          <view style="flex: 1; min-width: 0">
            <view class="invite-name">儿子 · 小勇 <text class="badge-orange">邀请中</text></view>
            <view class="fh-sub" style="margin-top: 6rpx">从微信发来邀请，想一起陪您看病</view>
          </view>
        </view>
        <view class="small-note" style="text-align: left; margin: 20rpx 0 0">
          接受后默认最小权限：能看就诊卡、诊中文字、就诊摘要，其余您可自己开关
        </view>
        <view class="invite-btns">
          <view class="fbtn fbtn-primary" hover-class="tap-dim" @click="acceptInvite">接受并绑定</view>
          <view class="fbtn fbtn-ghost" hover-class="tap-dim" @click="invitePending = false">先不了</view>
        </view>
      </view>

      <!-- 成员权限卡 -->
      <view class="card mem-card">
        <view class="mem-head">
          <view class="mem-avatar">敏</view>
          <view>
            <view class="mem-name">女儿 · 小敏 <text class="badge badge-green">在线</text></view>
            <view class="fh-sub" style="margin-top: 4rpx">点每一项，可切换 能看 / 能改 / 不分享</view>
          </view>
        </view>
        <view v-for="(row, i) in permRows" :key="row.t" class="perm-matrix">
          <view>
            <view class="pm-title">{{ row.t }}</view>
            <view class="pm-desc">{{ row.d }}</view>
          </view>
          <view class="pm-pill" :class="permCls(row.lv)" hover-class="tap-dim" @click="cyclePerm(i)">
            {{ permLabel(row.lv) }}
          </view>
        </view>
        <view class="perm-matrix">
          <view>
            <view class="pm-title">给她发通知</view>
            <view class="pm-desc">就诊开始 / 动态 / 摘要</view>
          </view>
          <view class="toggle" :class="{ on: notifyOn }" @click="notifyOn = !notifyOn"></view>
        </view>
      </view>

      <!-- 邀请入口 -->
      <view class="card invite-entry" hover-class="tap-dim" @click="inviteEntry">
        <view class="ui-ic ic-box ic-gray"><SvgIcon :name="14" color="#B2ABA0" /></view>
        <view class="ie-info">
          <view class="ie-title">邀请其他家人</view>
          <view class="ie-sub">微信发卡片，点开就绑定，不用下载</view>
        </view>
        <view class="ie-btn">邀请家人/朋友</view>
      </view>
      <view class="small-note">
        所有共享都以您的授权为准，随时可改、可撤回，撤回立刻生效；新增家人默认最小权限，需您同意。
      </view>

      <!-- ===== 家庭管理 ===== -->
      <view class="card fm-quota">
        <view class="fm-q-l">
          <view class="fm-q-t">
            免费版最多加入 <text class="b">5</text> 个家庭 · 已加入 <text class="b">{{ families.length }}</text>
          </view>
          <view class="fm-q-bar"><view class="fm-q-fill" :style="{ width: quotaPercent + '%' }"></view></view>
        </view>
        <view class="fm-add-mini" hover-class="tap-dim" @click="openAdd">＋ 新建</view>
      </view>

      <view v-if="ongoingList.length" class="fm-ongoing on" @click="goVisit(ongoingList[0].id)">
        <view class="fm-og-dot"></view>
        <view>
          <text class="b">{{ primaryFamily ? primaryFamily.name : '我的小家' }}</text>
          正在就诊中 · {{ ongoingList[0].dept }}<br />玉兔AI正在转写，家人同步可见
        </view>
        <text class="fm-og-arr">›</text>
      </view>

      <view
        v-for="f in families"
        :key="f.id"
        class="fm-card"
        :class="{ live: liveOf(f.id) }"
        hover-class="fm-hover"
        @click="goDetail(f.id)"
      >
        <view class="fm-c-top">
          <view class="fm-c-av">{{ f.avatar }}</view>
          <view class="fm-c-info">
            <view class="fm-c-name">
              {{ f.name }}
              <text class="fm-c-role">{{ f.isParent ? '您是家长' : '您是成员' }}</text>
              <text v-if="liveOf(f.id)" class="fm-live">进行中</text>
            </view>
            <view class="fm-c-sub">成员：{{ memberNames(f) }}</view>
          </view>
        </view>
        <view class="fm-c-stats">
          <view class="fm-c-stat">
            <text class="n">{{ f.members.length }}</text>
            <text class="l">成员（含您）</text>
          </view>
          <view class="fm-c-sline"></view>
          <view class="fm-c-stat">
            <text class="n">{{ visitCount(f.id) }}</text>
            <text class="l">就诊次数</text>
          </view>
          <view class="fm-c-sline"></view>
          <view class="fm-c-status" :class="{ islive: liveOf(f.id) }">
            <template v-if="liveOf(f.id)">
              <view class="fm-dot-live"></view><text>就诊中</text>
            </template>
            <text v-else class="fm-invite-btn" hover-class="inv-hover" @click.stop="openInvite(f)">+ 邀请家人/朋友</text>
          </view>
        </view>
        <view class="fm-c-foot">
          <text>{{ liveOf(f.id) ? '进行中 · ' + liveOf(f.id)!.dept : '最近 · ' + timeAgo(f.lastAct) }}</text>
          <text class="fm-go">›</text>
        </view>
      </view>

      <view class="fm-add" hover-class="add-hover" @click="openAdd">
        <text class="fm-add-ic">＋</text>新建一个家庭
      </view>
      <view class="small-note fm-note">
        家庭是就诊记录的归属单位：在哪个家庭发起的就诊，摘要、转写、提醒就只存在那个家庭里。
      </view>
    </scroll-view>

    <!-- 邀请家人底部弹层 -->
    <view v-if="inviteMask" class="fm-mask" @click="inviteMask = false">
      <view class="fm-sheet" @click.stop>
        <view class="fm-sheet-h">
          <text class="fm-sheet-b">邀请家人加入「{{ targetFamily ? targetFamily.name : '' }}」</text>
          <text class="fm-sheet-x" @click="inviteMask = false">✕</text>
        </view>
        <view class="fm-field">
          <text class="fm-field-label">对方身份</text>
          <view class="fm-roles">
            <view
              v-for="r in roleOptions"
              :key="r.v"
              class="fm-role"
              :class="{ on: inviteRole === r.v }"
              hover-class="role-hover"
              @click="inviteRole = r.v"
            >{{ r.label }}</view>
          </view>
        </view>
        <view class="fm-field">
          <text class="fm-field-label">对方将拥有的权限</text>
          <text class="fm-field-tip">{{ inviteRole === 'patient' ? '查看本人档案，家人协助管理' : '可查看与协助管理家庭档案' }}</text>
        </view>
        <view class="fm-pv">
          <text class="fm-pv-label">配额预览</text>
          <text class="fm-pv-txt">邀请不占用你的家庭数配额；对方接受后占其本人 1 个家庭名额。</text>
        </view>
        <view class="fm-sendbtn" hover-class="send-hover" @click="sendWxInvite">发送微信邀请</view>
        <view class="fm-full-note">系统生成含 token 的邀请链接，对方微信打开即进入对应流程。</view>
      </view>
    </view>

    <!-- 微信好友选择列表（模拟） -->
    <view v-if="wxListMask" class="fm-mask" @click="wxListMask = false">
      <view class="fm-sheet" @click.stop>
        <view class="fm-sheet-h">
          <text class="fm-sheet-b">选择微信好友</text>
          <text class="fm-sheet-x" @click="wxListMask = false">✕</text>
        </view>
        <scroll-view class="wx-invite-list" scroll-y>
          <view v-for="w in wxFriends" :key="w.id" class="wx-invite-item" hover-class="wxi-hover" @click="pickFriend(w)">
            <view class="wxi-av">{{ w.name.slice(0, 1) }}</view>
            <text class="wxi-name">{{ w.name }}</text>
          </view>
        </scroll-view>
      </view>
    </view>

    <!-- 创建/加入家庭弹层 -->
    <view v-if="addMask" class="fm-mask" @click="addMask = false">
      <view class="fm-sheet" @click.stop>
        <view class="fm-sheet-h">
          <text class="fm-sheet-b">创建 / 加入家庭</text>
          <text class="fm-sheet-x" @click="addMask = false">✕</text>
        </view>
        <view class="fm-addopt" hover-class="addopt-hover" @click="createFamily">创建新家庭（我做家长）</view>
        <view class="fm-addopt" hover-class="addopt-hover" @click="joinByLink">通过邀请链接加入</view>
        <view class="fm-full-note">加入家庭需对方邀请；本 Demo 中创建会立即生成一个示例家庭。</view>
      </view>
    </view>

    <AppTabBar :active="2" />
    <GlobalToast />
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import AppTabBar from '@/components/AppTabBar.vue'
import GlobalToast from '@/components/GlobalToast.vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'
import { toast } from '@/utils/toast'
import type { Family } from '@/types/patient'

const families = computed(() => store.state.families)
const maxFamilies = 10
const quotaPercent = computed<number>(() => Math.min(100, (families.value.length / maxFamilies) * 100))

const ongoingList = computed(() => store.ongoingAll())

const primaryFamily = computed(() => families.value[0] ?? null)

/** 某家庭当前是否有进行中就诊（返回该就诊） */
function liveOf(fid: string) {
  return ongoingList.value.find((v) => v.familyId === fid) ?? null
}

/** 成员名拼接 */
function memberNames(f: Family): string {
  const names = f.members.map((m) => m.name)
  return ['我', ...names].slice(0, 4).join('、')
}

/* ---------- 权限段状态 ---------- */
const shareOn = ref(true)
function toggleShare(): void {
  shareOn.value = !shareOn.value
  toast(shareOn.value ? '已恢复共享' : '已暂停全部共享，可随时恢复')
}
const notifyOn = ref(true)
const invitePending = ref(true)
function acceptInvite(): void {
  invitePending.value = false
  toast('已接受并绑定，默认最小权限')
}
function inviteEntry(): void {
  const f = primaryFamily.value
  if (f) openInvite(f)
  else toast('先创建一个家庭')
}

interface PermRow {
  t: string
  d: string
  lv: number
}
const permRows = ref<PermRow[]>([
  { t: '就诊卡 · 主诉', d: '看病原因、症状', lv: 1 },
  { t: '诊室转写文字', d: '诊中说的话（文字）', lv: 1 },
  { t: '就诊摘要', d: '看完病的大白话总结', lv: 2 },
  { t: '健康档案时间线', d: '血压血糖记录', lv: 1 },
  { t: '提醒和任务', d: '吃药、复诊提醒', lv: 2 },
])
function permLabel(lv: number): string {
  return lv === 2 ? '能改' : lv === 1 ? '能看' : '不分享'
}
function permCls(lv: number): string {
  return lv === 2 ? 'pm-edit' : lv === 1 ? 'pm-view' : 'pm-none'
}
function cyclePerm(i: number): void {
  const row = permRows.value[i]
  row.lv = (row.lv + 1) % 3
  toast('已更新：' + row.t + ' → ' + permLabel(row.lv))
}

function visitCount(fid: string): number {
  return store.visitsOf(fid).length
}

function timeAgo(ts: number): string {
  const diff = Date.now() - ts
  const h = Math.floor(diff / 3600000)
  if (h < 1) return '刚刚'
  if (h < 24) return h + ' 小时前'
  return Math.floor(h / 24) + ' 天前'
}

function goDetail(id: string): void {
  uni.navigateTo({ url: '/pages/family/detail?id=' + id })
}
function goVisit(id: string): void {
  store.setCurrent(id)
  const v = store.state.visits.find((x) => x.id === id)
  if (v) {
    if (v.stage === 'pre') uni.navigateTo({ url: '/pages/prepare/card?id=' + id })
    else uni.navigateTo({ url: '/pages/visit/transcribe?id=' + id })
  }
}

/* ---------- 邀请 ---------- */
const inviteMask = ref(false)
const targetFamily = ref<Family | null>(null)
const inviteRole = ref<'patient' | 'family'>('patient')
const roleOptions = [
  { label: '患者（本人）', v: 'patient' as const },
  { label: '家属', v: 'family' as const }
]
function openInvite(f: Family): void {
  targetFamily.value = f
  inviteRole.value = 'patient'
  inviteMask.value = true
}
function sendWxInvite(): void {
  inviteMask.value = false
  setTimeout(() => {
    wxListMask.value = true
  }, 150)
}

const wxListMask = ref(false)
const wxFriends = [
  { id: 'w1', name: '李秀兰' },
  { id: 'w2', name: '李小红' },
  { id: 'w3', name: '张叔' },
  { id: 'w4', name: '王姐' }
]
function pickFriend(w: { id: string; name: string }): void {
  wxListMask.value = false
  toast('邀请已发送给 ' + w.name)
}

/* ---------- 创建/加入 ---------- */
const addMask = ref(false)
function openAdd(): void {
  addMask.value = true
}
function createFamily(): void {
  addMask.value = false
  const id = 'f' + Date.now()
  store.state.families.push({
    id,
    name: '新的家庭',
    avatar: '🏡',
    role: '我是家长',
    isParent: true,
    joinedAt: Date.now(),
    lastAct: Date.now(),
    unread: 0,
    members: [
      { id: 'me', name: store.state.user.nick, role: '本人（家长）', avatar: store.state.user.nick.slice(0, 1), access: 'parent' }
    ]
  })
  store.persist()
  toast('已创建新家庭')
}
function joinByLink(): void {
  addMask.value = false
  uni.redirectTo({ url: '/pages/login/wxg-s3?flow=invite' })
}
</script>

<style lang="scss" scoped>
.family-page {
  width: 100%;
  padding: 0;
  overflow: hidden;
  min-height: 0;
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.fm-scroll {
  flex: 1;
  min-height: 0;
}
.fm-sub {
  padding: 30rpx 32rpx 10rpx;
}
.fm-title {
  font-size: 40rpx;
  font-weight: 800;
  color: var(--ink);
}
.fm-quota {
  margin-top: 12rpx;
  font-size: 24rpx;
  color: var(--ink3);
}
.quota-num {
  color: #ff8c69;
  font-weight: 800;
}
.fm-quota-bar {
  margin-top: 14rpx;
  height: 10rpx;
  border-radius: 5rpx;
  background: #ffe8e0;
  overflow: hidden;
}
.fm-qfill {
  height: 100%;
  background: linear-gradient(90deg, #ff8c69, #f56a44);
  border-radius: 5rpx;
}
.fm-ongoing {
  margin: 16rpx 32rpx 6rpx;
}
.ongoing-label {
  display: block;
  font-size: 25rpx;
  font-weight: 800;
  color: #e8755a;
  margin-bottom: 10rpx;
}
.fm-card {
  width: auto;
  background: #fff;
  border-radius: 24rpx;
  padding: 24rpx 26rpx;
  margin: 12rpx 32rpx;
}
.fm-card.live {
  border: 2rpx solid #ffd6cc;
  background: linear-gradient(150deg, #fff, #fff8f5);
}
.fm-hover {
  opacity: 0.85;
}
.fm-c-top {
  display: flex;
  align-items: center;
  gap: 18rpx;
}
.fm-c-av {
  width: 80rpx;
  height: 80rpx;
  border-radius: 22rpx;
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
  font-size: 32rpx;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.fm-c-av.fam {
  background: #fff0eb;
  font-size: 40rpx;
}
.fm-c-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}
.fm-c-name {
  font-size: 30rpx;
  font-weight: 800;
  color: var(--ink);
}
.fm-c-role {
  font-size: 23rpx;
  color: var(--ink3);
}
.fm-c-live {
  display: flex;
  align-items: center;
  gap: 8rpx;
}
.live-dot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
  background: #ff4d4f;
}
.live-txt {
  font-size: 22rpx;
  color: #ff4d4f;
}
.fm-c-badge {
  min-width: 36rpx;
  height: 36rpx;
  padding: 0 10rpx;
  border-radius: 18rpx;
  background: #ff8c69;
  color: #fff;
  font-size: 22rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.fm-c-stats {
  display: flex;
  margin: 20rpx 0;
}
.fm-stat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;
}
.fm-stat-num {
  font-size: 28rpx;
  font-weight: 800;
  color: var(--ink);
}
.fm-stat-label {
  font-size: 21rpx;
  color: var(--ink3);
}
.fm-c-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.fm-c-sub {
  font-size: 23rpx;
  color: var(--ink3);
}
.fm-invite-btn {
  font-size: 24rpx;
  color: #ff8c69;
  padding: 8rpx 20rpx;
  border: 2rpx solid #ffd6cc;
  border-radius: 28rpx;
}
.inv-hover {
  opacity: 0.7;
}
.fm-add {
  margin: 20rpx 32rpx 6rpx;
  height: 92rpx;
  border-radius: 20rpx;
  border: 2rpx dashed #ffb7a2;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ff8c69;
  font-size: 27rpx;
}
.add-hover {
  background: #fff0eb;
}
.fm-note {
  padding: 10rpx 32rpx 30rpx;
  font-size: 22rpx;
  color: var(--ink3);
  line-height: 1.6;
}
.fm-empty {
  text-align: center;
  color: var(--ink3);
  padding: 40rpx;
}

/* sheets */
.fm-mask {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  z-index: 300;
  display: flex;
  align-items: flex-end;
}
.fm-sheet {
  width: 100%;
  background: var(--warm);
  border-radius: 30rpx 30rpx 0 0;
  padding: 30rpx 32rpx calc(30rpx + env(safe-area-inset-bottom));
}
.fm-sheet-h {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20rpx;
}
.fm-sheet-b {
  font-size: 31rpx;
  font-weight: 800;
  color: var(--ink);
}
.fm-sheet-x {
  font-size: 30rpx;
  color: var(--ink3);
  padding: 6rpx;
}
.fm-field {
  margin-bottom: 20rpx;
}
.fm-field-label {
  display: block;
  font-size: 25rpx;
  font-weight: 700;
  color: var(--ink2);
  margin-bottom: 12rpx;
}
.fm-roles {
  display: flex;
  gap: 14rpx;
}
.fm-role {
  flex: 1;
  height: 76rpx;
  border-radius: 16rpx;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26rpx;
  color: var(--ink2);
  border: 3rpx solid transparent;
}
.fm-role.on {
  border-color: #ff8c69;
  color: #ff8c69;
  background: #fff8f5;
}
.role-hover {
  opacity: 0.8;
}
.fm-field-tip {
  font-size: 24rpx;
  color: var(--ink3);
  line-height: 1.5;
}
.fm-pv {
  background: #fff;
  border-radius: 18rpx;
  padding: 20rpx 22rpx;
  margin: 10rpx 0 20rpx;
}
.fm-pv-label {
  font-size: 25rpx;
  font-weight: 700;
  color: var(--ink);
}
.fm-pv-txt {
  display: block;
  margin-top: 8rpx;
  font-size: 23rpx;
  color: var(--ink3);
  line-height: 1.5;
}
.fm-sendbtn {
  height: 92rpx;
  border-radius: 46rpx;
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 29rpx;
  font-weight: 700;
}
.send-hover {
  opacity: 0.85;
}
.fm-full-note {
  margin-top: 16rpx;
  font-size: 22rpx;
  color: var(--ink3);
  line-height: 1.5;
  text-align: center;
}
.wx-invite-list {
  max-height: 600rpx;
}
.wx-invite-item {
  display: flex;
  align-items: center;
  gap: 18rpx;
  padding: 20rpx 6rpx;
}
.wxi-av {
  width: 70rpx;
  height: 70rpx;
  border-radius: 50%;
  background: #ffe0d6;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28rpx;
  color: #e8755a;
}
.wxi-name {
  font-size: 28rpx;
  color: var(--ink);
}
.wxi-hover {
  background: #fff0eb;
}
.fm-addopt {
  height: 96rpx;
  background: #fff;
  border-radius: 18rpx;
  display: flex;
  align-items: center;
  padding: 0 26rpx;
  font-size: 28rpx;
  color: var(--ink);
  margin-bottom: 14rpx;
}
.addopt-hover {
  background: #fff0eb;
}

/* =========================================================
 * 🔧 对齐线上 p3：权限段 + 家庭管理段（px×2 → rpx）
 * ========================================================= */
.fam-title {
  font-size: 48rpx;
  font-weight: 800;
  margin: 4rpx 4rpx 28rpx;
  color: var(--ink);
}
.fam-head {
  display: flex;
  align-items: center;
  gap: 24rpx;
  margin-bottom: 24rpx;
}
.fh-info {
  flex: 1;
  min-width: 0;
}
.fh-name {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
}
.fh-sub {
  font-size: 26rpx;
  color: var(--ink2);
  margin-top: 4rpx;
}
.badge {
  display: inline-flex;
  align-items: center;
  padding: 8rpx 20rpx;
  border-radius: 40rpx;
  font-size: 24rpx;
  font-weight: 700;
}
.badge-green {
  background: #ecfdf5;
  color: #10b981;
}
.badge-orange {
  background: #fff3e0;
  color: #e65100;
  font-size: 24rpx;
  font-weight: 700;
  padding: 6rpx 18rpx;
  border-radius: 16rpx;
}
.share-btn {
  width: 100%;
  border-radius: 24rpx;
  min-height: 104rpx;
  font-size: 32rpx;
  font-weight: 800;
  background: #e8f5e9;
  color: #2e7d32;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16rpx;
}
.share-btn.off {
  background: #f2efea;
  color: #8c857b;
}
.share-dot {
  width: 28rpx;
  height: 28rpx;
  border-radius: 50%;
  background: #4caf50;
  box-shadow: 0 0 0 6rpx rgba(76, 175, 80, 0.18);
}
.share-dot.off {
  background: #bdbdbd;
  box-shadow: 0 0 0 6rpx rgba(189, 189, 189, 0.18);
}
.small-note {
  font-size: 25rpx;
  color: var(--ink3);
  line-height: 1.7;
  margin-top: 16rpx;
}
.invite-card {
  border: 4rpx solid var(--coral, #ff8c69);
}
.invite-row {
  display: flex;
  align-items: center;
  gap: 24rpx;
}
.mem-avatar {
  width: 92rpx;
  height: 92rpx;
  border-radius: 50%;
  background: var(--coral-bg, #fff0eb);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 40rpx;
  color: var(--coral, #ff8c69);
  font-weight: 800;
  flex-shrink: 0;
}
.invite-name {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
  display: flex;
  align-items: center;
  gap: 16rpx;
  flex-wrap: wrap;
}
.invite-btns {
  display: flex;
  gap: 20rpx;
  margin-top: 24rpx;
}
.fbtn {
  flex: 1;
  border-radius: 24rpx;
  min-height: 96rpx;
  font-size: 32rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}
.fbtn-primary {
  background: var(--coral, #ff8c69);
  color: #fff;
}
.fbtn-ghost {
  background: #f2efea;
  color: var(--ink2);
}
.mem-card {
  padding: 0;
  overflow: hidden;
}
.mem-head {
  display: flex;
  align-items: center;
  gap: 24rpx;
  padding: 28rpx 28rpx 12rpx;
}
.mem-name {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
  display: flex;
  align-items: center;
  gap: 16rpx;
}
.perm-matrix {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24rpx;
  padding: 22rpx 28rpx;
  border-bottom: 2rpx solid #f0ece6;
}
.perm-matrix:last-child {
  border-bottom: none;
}
.pm-title {
  font-size: 30rpx;
  font-weight: 600;
  color: var(--ink);
}
.pm-desc {
  font-size: 24rpx;
  color: var(--ink3);
  margin-top: 4rpx;
}
.pm-pill {
  min-width: 160rpx;
  padding: 18rpx 24rpx;
  border-radius: 48rpx;
  border: 4rpx solid var(--border, #ffe0d6);
  background: #f2efea;
  color: var(--ink3);
  font-size: 30rpx;
  font-weight: 700;
  flex-shrink: 0;
  text-align: center;
}
.pm-pill.pm-view {
  background: #e3f2fd;
  border-color: #90caf9;
  color: #1565c0;
}
.pm-pill.pm-edit {
  background: #e8f5e9;
  border-color: #a5d6a7;
  color: #2e7d32;
}
.pm-pill.pm-none {
  background: #f2efea;
  border-color: var(--border, #ffe0d6);
  color: var(--ink3);
}
.toggle {
  width: 96rpx;
  height: 56rpx;
  border-radius: 28rpx;
  background: #ddd;
  position: relative;
  flex-shrink: 0;
}
.toggle::after {
  content: '';
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  background: #fff;
  position: absolute;
  top: 6rpx;
  left: 6rpx;
  transition: transform 0.2s;
  box-shadow: 0 2rpx 6rpx rgba(0, 0, 0, 0.15);
}
.toggle.on {
  background: var(--coral, #ff8c69);
}
.toggle.on::after {
  transform: translateX(40rpx);
}
.invite-entry {
  display: flex;
  align-items: center;
  gap: 24rpx;
  padding: 28rpx;
}
.ui-ic {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.ic-box {
  width: 88rpx;
  height: 88rpx;
  border-radius: 24rpx;
  background: var(--coral-bg, #fff0eb);
}
.ic-box .svg-ic {
  width: 44rpx;
  height: 44rpx;
}
.ic-gray {
  background: #f0ece6;
  color: var(--ink2);
}
.ie-info {
  flex: 1;
  min-width: 0;
}
.ie-title {
  font-size: 32rpx;
  font-weight: 700;
  color: var(--ink);
}
.ie-sub {
  font-size: 26rpx;
  color: var(--ink3);
  margin-top: 4rpx;
}
.ie-btn {
  flex-shrink: 0;
  background: var(--coral-bg, #fff0eb);
  color: var(--coral, #ff8c69);
  font-size: 30rpx;
  font-weight: 700;
  padding: 18rpx 44rpx;
  border-radius: 44rpx;
}
.fm-quota {
  display: flex;
  align-items: center;
  gap: 28rpx;
  padding: 28rpx 32rpx;
  margin-bottom: 24rpx;
}
.fm-q-l {
  flex: 1;
  min-width: 0;
}
.fm-q-t {
  font-size: 28rpx;
  color: var(--ink2);
  margin-bottom: 16rpx;
}
.fm-q-t .b {
  color: #e8755a;
  font-size: 32rpx;
  font-weight: 800;
}
.fm-q-bar {
  height: 16rpx;
  border-radius: 12rpx;
  background: #f0ece6;
  overflow: hidden;
}
.fm-q-fill {
  display: block;
  height: 100%;
  border-radius: 12rpx;
  background: linear-gradient(90deg, #ff9b7a, #f5603d);
}
.fm-add-mini {
  flex-shrink: 0;
  border: 3rpx solid var(--coral, #ff8c69);
  background: var(--coral-bg, #fff0eb);
  color: #e8755a;
  font-size: 28rpx;
  font-weight: 800;
  border-radius: 44rpx;
  padding: 18rpx 32rpx;
}
.fm-ongoing {
  display: flex;
  align-items: center;
  gap: 20rpx;
  background: linear-gradient(135deg, #fff3ee, #ffe7de);
  border: 3rpx solid #ffd6cc;
  border-radius: 28rpx;
  padding: 24rpx 28rpx;
  margin-bottom: 24rpx;
}
.fm-og-dot {
  width: 20rpx;
  height: 20rpx;
  border-radius: 50%;
  background: #f5603d;
  flex-shrink: 0;
  animation: fmPulse 1.3s infinite;
}
.fm-ongoing .b {
  color: #e8755a;
  font-weight: 800;
}
.fm-ongoing view {
  flex: 1;
  font-size: 27rpx;
  color: var(--ink2);
  line-height: 1.4;
}
.fm-og-arr {
  color: var(--coral, #ff8c69);
  font-size: 40rpx;
  font-weight: 300;
}
@keyframes fmPulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.3;
  }
}
.fm-card {
  /* 上方已声明 margin:12rpx 32rpx，width:100% 会导致横向溢出 */
  width: auto;
  background: #fff;
  border: 3rpx solid #f3eee8;
  border-radius: 36rpx;
  padding: 32rpx;
  margin-bottom: 24rpx;
  position: relative;
  overflow: hidden;
}
.fm-card.live {
  border-color: var(--coral, #ff8c69);
}
.fm-card.live::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 8rpx;
  background: linear-gradient(180deg, #ff9b7a, #f5603d);
}
.fm-c-top {
  display: flex;
  align-items: center;
  gap: 24rpx;
  margin-bottom: 28rpx;
}
.fm-c-av {
  width: 96rpx;
  height: 96rpx;
  border-radius: 28rpx;
  background: var(--coral-bg, #fff0eb);
  color: #e8755a;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 42rpx;
  font-weight: 800;
  flex-shrink: 0;
}
.fm-c-info {
  flex: 1;
  min-width: 0;
}
.fm-c-name {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
  display: flex;
  align-items: center;
  gap: 14rpx;
  flex-wrap: wrap;
}
.fm-c-role {
  font-size: 22rpx;
  font-weight: 700;
  color: var(--ink3);
  background: #f2efea;
  border-radius: 12rpx;
  padding: 4rpx 14rpx;
}
.fm-live {
  display: inline-flex;
  align-items: center;
  gap: 8rpx;
  font-size: 22rpx;
  font-weight: 800;
  color: #f5603d;
  background: #ffede7;
  border-radius: 40rpx;
  padding: 4rpx 16rpx;
}
.fm-live::before {
  content: '';
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
  background: #f5603d;
  animation: fmPulse 1.3s infinite;
}
.fm-c-sub {
  font-size: 25rpx;
  color: var(--ink3);
  margin-top: 6rpx;
}
.fm-c-stats {
  display: flex;
  align-items: center;
  gap: 16rpx;
  background: #fbf8f4;
  border-radius: 26rpx;
  padding: 22rpx 24rpx;
}
.fm-c-stat {
  flex: 1;
  text-align: center;
}
.fm-c-stat .n {
  display: block;
  font-size: 38rpx;
  font-weight: 800;
  color: var(--ink);
  line-height: 1.1;
}
.fm-c-stat .l {
  font-size: 23rpx;
  color: var(--ink3);
  margin-top: 6rpx;
  display: block;
}
.fm-c-status {
  flex: 1.4;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  font-size: 25rpx;
  font-weight: 700;
  color: var(--ink3);
}
.fm-c-status.islive {
  color: #10b981;
}
.fm-dot-live {
  width: 16rpx;
  height: 16rpx;
  border-radius: 50%;
  background: #10b981;
  animation: fmPulse 1.3s infinite;
}
.fm-c-sline {
  width: 2rpx;
  height: 52rpx;
  background: #eae4dc;
}
.fm-invite-btn {
  border: 3rpx solid var(--coral, #ff8c69);
  color: var(--coral, #ff8c69);
  font-size: 24rpx;
  font-weight: 800;
  border-radius: 40rpx;
  padding: 8rpx 24rpx;
  white-space: nowrap;
}
.fm-c-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 24rpx;
  padding-top: 22rpx;
  border-top: 2rpx dashed #efe9e2;
  font-size: 25rpx;
  color: var(--ink2);
}
.fm-go {
  color: var(--ink3);
  font-size: 36rpx;
  font-weight: 300;
}
.fm-add {
  /* 上方已有 margin:20rpx 32rpx，width:100% 会横向溢出 */
  width: auto;
  border: 4rpx dashed #ffd6cc;
  background: var(--coral-bg, #fff0eb);
  border-radius: 32rpx;
  padding: 34rpx;
  font-size: 31rpx;
  font-weight: 800;
  color: #e8755a;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 18rpx;
}
.fm-add-ic {
  width: 48rpx;
  height: 48rpx;
  border-radius: 50%;
  background: var(--coral, #ff8c69);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 36rpx;
  font-weight: 400;
}
.fm-note {
  margin-bottom: 20rpx;
}
.tap-dim {
  opacity: 0.85;
}
</style>
