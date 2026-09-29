<template>
  <view class="family-page">
    <scroll-view class="fm-scroll" scroll-y>
      <view class="fm-sub">
        <view class="fm-title">我的家庭</view>
        <view class="fm-quota">
          可加入 <text class="quota-num">{{ maxFamilies }}</text> 个家庭，已加入
          <text class="quota-num">{{ families.length }}</text> 个
        </view>
        <view class="fm-quota-bar">
          <view class="fm-qfill" :style="{ width: quotaPercent + '%' }"></view>
        </view>
      </view>

      <!-- 进行中就诊提醒（家庭维度） -->
      <view v-if="ongoingList.length" class="fm-ongoing on">
        <text class="ongoing-label">家人正在就诊</text>
        <view v-for="v in ongoingList" :key="v.id" class="fm-card live" hover-class="fm-hover" @click="goVisit(v.id)">
          <view class="fm-c-top">
            <view class="fm-c-av">{{ v.patientName.slice(0, 1) }}</view>
            <view class="fm-c-info">
              <text class="fm-c-name">{{ v.patientName }}</text>
              <text class="fm-c-role">{{ v.dept }} · {{ v.date }}</text>
            </view>
            <view class="fm-c-live">
              <text class="live-dot"></text><text class="live-txt">{{ v.stage === 'pre' ? '候诊中' : '就诊中' }}</text>
            </view>
          </view>
          <view class="fm-c-foot">
            <text class="fm-c-sub">家人已在同步，点进去看现场</text>
          </view>
        </view>
      </view>

      <!-- 家庭卡片列表 -->
      <view v-for="f in families" :key="f.id" class="fm-card" hover-class="fm-hover" @click="goDetail(f.id)">
        <view class="fm-c-top">
          <view class="fm-c-av fam">{{ f.avatar }}</view>
          <view class="fm-c-info">
            <text class="fm-c-name">{{ f.name }}</text>
            <text class="fm-c-role">{{ f.role }}</text>
          </view>
          <view v-if="f.unread" class="fm-c-badge">{{ f.unread }}</view>
        </view>
        <view class="fm-c-stats">
          <view class="fm-stat">
            <text class="fm-stat-num">{{ f.members.length }}</text>
            <text class="fm-stat-label">位家人</text>
          </view>
          <view class="fm-stat">
            <text class="fm-stat-num">{{ visitCount(f.id) }}</text>
            <text class="fm-stat-label">份档案</text>
          </view>
          <view class="fm-stat">
            <text class="fm-stat-num">{{ f.isParent ? '家长' : '成员' }}</text>
            <text class="fm-stat-label">我的角色</text>
          </view>
        </view>
        <view class="fm-c-foot">
          <text class="fm-c-sub">最近更新：{{ timeAgo(f.lastAct) }}</text>
          <text class="fm-invite-btn" hover-class="inv-hover" @click.stop="openInvite(f)">邀请家人</text>
        </view>
      </view>

      <!-- 新建/加入家庭 -->
      <view class="fm-add" hover-class="add-hover" @click="openAdd">＋ 创建 / 加入新家庭</view>
      <view class="fm-note">家庭数受套餐配额限制；退出家庭后档案保留在原家庭中。</view>
      <view class="fm-empty" v-if="families.length === 0">还没有加入任何家庭</view>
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
import { store } from '@/store/patient'
import { toast } from '@/utils/toast'
import type { Family } from '@/types/patient'

const families = computed(() => store.state.families)
const maxFamilies = 10
const quotaPercent = computed<number>(() => Math.min(100, (families.value.length / maxFamilies) * 100))

const ongoingList = computed(() => store.ongoingAll())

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
</style>
