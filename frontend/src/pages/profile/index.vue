<template>
  <view class="me-page">
    <scroll-view class="me2-scroll" scroll-y>
      <view class="me2-bg"></view>
      <view class="user-card" hover-class="ucard-hover" @click="editProfile">
        <view class="avatar" :class="'avc' + user.avatarColor">{{ user.avatarChar }}</view>
        <view class="user-info">
          <view class="u-name">{{ user.nick }}</view>
          <view class="u-sub">点头像或名字，可修改照片和称呼</view>
        </view>
      </view>

      <view class="me-section">
        <view class="me-item" hover-class="mrow-hover" @click="goFamily">
          <view class="me-icon"><SvgIcon :name="13" color="#FF8C69" /></view>
          <view class="me-content">
            <view class="title">我的家庭</view>
            <view class="desc">查看家庭成员 · 邀请家人朋友</view>
          </view>
          <SvgIcon class="me-arrow" :name="18" color="#D2C8BE" />
        </view>
        <view class="me-item" hover-class="mrow-hover" @click="goMember">
          <view class="me-icon"><SvgIcon :name="19" color="#FF8C69" /></view>
          <view class="me-content">
            <view class="title">会员中心</view>
            <view class="desc">查看套餐 · 升级权益</view>
          </view>
          <SvgIcon class="me-arrow" :name="18" color="#D2C8BE" />
        </view>
        <view class="me-item" hover-class="mrow-hover" @click="goSettings">
          <view class="me-icon"><SvgIcon :name="20" color="#FF8C69" /></view>
          <view class="me-content">
            <view class="title">设置</view>
            <view class="desc">隐私 · 通知 · 账户 · 关于</view>
          </view>
          <SvgIcon class="me-arrow" :name="18" color="#D2C8BE" />
        </view>
      </view>

      <view class="me-section">
        <view class="me-item" hover-class="mrow-hover" @click="goVisits">
          <view class="me-icon"><SvgIcon :name="21" color="#FF8C69" /></view>
          <view class="me-content">
            <view class="title">就诊记录</view>
            <view class="desc">{{ visitTotal }} 条记录</view>
          </view>
          <SvgIcon class="me-arrow" :name="18" color="#D2C8BE" />
        </view>
        <view class="me-item" hover-class="mrow-hover" @click="goRemind">
          <view class="me-icon"><SvgIcon :name="22" color="#FF8C69" /></view>
          <view class="me-content">
            <view class="title">我的提醒</view>
            <view class="desc">吃药 · 检查 · 复诊 · 就医前准备</view>
          </view>
          <SvgIcon class="me-arrow" :name="18" color="#D2C8BE" />
        </view>
      </view>

      <view class="me-section">
        <view class="me-item" hover-class="mrow-hover" @click="goFeedback">
          <view class="me-icon"><SvgIcon :name="23" color="#FF8C69" /></view>
          <view class="me-content">
            <view class="title">玉兔AI说得不对？</view>
            <view class="desc">点这里告诉它，一键纠正 · 说一句也行</view>
          </view>
          <SvgIcon class="me-arrow" :name="18" color="#D2C8BE" />
        </view>
      </view>

      <view class="me2-foot">玉兔伴诊 v1.0.0 · 让家人独自就医也安心</view>
    </scroll-view>

    <AppTabBar :active="3" />
    <GlobalToast />
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import AppTabBar from '@/components/AppTabBar.vue'
import GlobalToast from '@/components/GlobalToast.vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'

const user = computed(() => store.state.user)
const visitTotal = computed(() => store.state.visits.length)
const remindTotal = computed(() => store.state.reminders.length)
const familyTotal = computed(() => store.state.families.length)

function editProfile(): void {
  uni.navigateTo({ url: '/pages/profile/settings' })
}
function goMember(): void {
  uni.navigateTo({ url: '/pages/profile/member' })
}
function goSettings(): void {
  uni.navigateTo({ url: '/pages/profile/settings' })
}
function goVisits(): void {
  uni.navigateTo({ url: '/pages/profile/visits' })
}
function goArchive(): void {
  uni.navigateTo({ url: '/pages/profile/archive' })
}
function goRemind(): void {
  uni.navigateTo({ url: '/pages/profile/remind' })
}
function goFeedback(): void {
  uni.navigateTo({ url: '/pages/profile/feedback' })
}
function goFamily(): void {
  uni.reLaunch({ url: '/pages/family/index' })
}
</script>

<style lang="scss" scoped>
.me-page {
  width: 100%;
  padding: 0;
  overflow: hidden;
  min-height: 0;
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.me2-scroll {
  flex: 1;
  min-height: 0;
}
.me2-bg {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 480rpx;
  background: radial-gradient(circle at 15% 0%, #ffe3d9 0%, transparent 60%),
    radial-gradient(circle at 90% 10%, #ffefe8 0%, transparent 55%);
}
.user-card {
  margin: 32rpx 0 0;
  position: relative;
  display: flex;
  align-items: center;
  gap: 22rpx;
  padding: 50rpx 32rpx 20rpx;
}
.avatar {
  width: 110rpx;
  height: 110rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 44rpx;
  font-weight: 800;
  flex-shrink: 0;
}
.avc1 {
  background: linear-gradient(135deg, #ff8c69, #f56a44);
}
.user-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}
.me2-nick {
  font-size: 36rpx;
  font-weight: 800;
  color: var(--ink);
}
.me2-idline {
  display: flex;
  align-items: center;
  gap: 12rpx;
}
.me2-idtag {
  font-size: 21rpx;
  color: #ff8c69;
  background: #fff0eb;
  border-radius: 16rpx;
  padding: 4rpx 14rpx;
}
.me2-phone {
  font-size: 23rpx;
  color: var(--ink3);
}
.me2-vip {
  display: flex;
  align-items: center;
  gap: 6rpx;
  padding: 12rpx 20rpx;
  border-radius: 30rpx;
  background: linear-gradient(135deg, #2d2d44, #1a1a2e);
}
.vip-txt {
  font-size: 22rpx;
  color: #fff;
}
.me2-vip .svg-ic {
  width: 26rpx;
  height: 26rpx;
}
.vip-hover {
  opacity: 0.8;
}
.me2-ucarr {
  width: 100%;
  height: auto;
  display: flex;
  gap: 18rpx;
  padding: 8rpx 32rpx 6rpx;
}
.me2-ucard {
  min-width: 0;
  flex: 1;
  background: #fff;
  border-radius: 20rpx;
  padding: 24rpx 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}
.uc-num {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
}
.uc-label {
  font-size: 22rpx;
  color: var(--ink3);
}
.uc-hover {
  opacity: 0.8;
}
.me2-gtitle {
  display: block;
  margin: 26rpx 32rpx 8rpx;
  font-size: 25rpx;
  font-weight: 800;
  color: var(--ink2);
}
.me-section {
  padding: 0 32rpx;
}
.me2-card {
  background: #fff;
  border-radius: 22rpx;
  padding: 0 24rpx;
}
.me2-row {
  display: flex;
  align-items: center;
  gap: 18rpx;
  padding: 26rpx 0;
  border-bottom: 2rpx solid #f6f3ee;
}
.me2-row:last-child {
  border-bottom: none;
}
.me-icon {
  width: 64rpx;
  height: 64rpx;
  border-radius: 18rpx;
  background: #fff0eb;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.me-icon .svg-ic {
  width: 44rpx;
  height: 44rpx;
}
.me2-row-name {
  flex: 1;
  font-size: 28rpx;
  color: var(--ink);
}
.me2-arrow.svg-ic {
  width: 30rpx;
  height: 30rpx;
}
.row-hover {
  opacity: 0.7;
}
.me2-foot {
  text-align: center;
  padding: 36rpx 0 50rpx;
  font-size: 22rpx;
  color: var(--ink3);
}

/* =========================================================
 * 🔧 对齐线上 p4：user-card + 菜单（px×2 → rpx）
 * ========================================================= */
.user-card {
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  gap: 30rpx;
  background: linear-gradient(135deg, #ffffff 0%, #fff8f4 100%);
  border: 2rpx solid #fbe3d8;
  border-radius: 44rpx;
  padding: 36rpx 32rpx;
  margin: 32rpx 0 36rpx;
  box-shadow: 0 20rpx 52rpx rgba(214, 110, 70, 0.1);
}
.user-card::after {
  content: '';
  position: absolute;
  right: -52rpx;
  top: -60rpx;
  width: 236rpx;
  height: 236rpx;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(255, 140, 105, 0.16), rgba(255, 140, 105, 0) 70%);
}
.ucard-hover {
  opacity: 0.92;
}
.user-card .avatar {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #ff9b7a, #f5603d);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 50rpx;
  font-weight: 700;
  flex-shrink: 0;
  box-shadow: 0 12rpx 28rpx rgba(245, 96, 61, 0.32);
}
.user-info {
  flex: 1;
  min-width: 0;
  position: relative;
  z-index: 1;
}
.u-name {
  font-size: 42rpx;
  font-weight: 800;
  color: var(--ink);
  margin-bottom: 12rpx;
  letter-spacing: 0.6rpx;
}
.u-sub {
  font-size: 24rpx;
  color: var(--ink3);
  margin-top: 12rpx;
  line-height: 1.4;
}
.me-section {
  background: #fff;
  border-radius: 40rpx;
  margin: 0 0 32rpx;
  border: 2rpx solid #f5efe9;
  box-shadow: 0 12rpx 40rpx rgba(120, 80, 50, 0.05);
  overflow: hidden;
}
.me-item {
  display: flex;
  align-items: center;
  gap: 28rpx;
  padding: 30rpx 32rpx;
  min-height: 148rpx;
  border-bottom: 2rpx solid #f8f3ee;
}
.me-item:last-child {
  border-bottom: none;
}
.mrow-hover {
  background: #fff8f4;
}
.me-icon {
  width: 88rpx;
  height: 88rpx;
  border-radius: 28rpx;
  flex-shrink: 0;
  background: linear-gradient(135deg, #fff1eb, #ffe7dd);
  box-shadow: inset 0 0 0 2rpx #fce0d3;
  display: flex;
  align-items: center;
  justify-content: center;
}
.me-content {
  flex: 1;
  min-width: 0;
}
.me-content .title {
  font-size: 33rpx;
  font-weight: 700;
  color: var(--ink);
  margin-bottom: 8rpx;
  line-height: 1.25;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.me-content .desc {
  font-size: 25rpx;
  color: var(--ink3);
  line-height: 1.35;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
/* 提高一级选择器权重，压过 SvgIcon 组件自带的 .svg-ic 默认 40rpx */
.me-item .me-arrow {
  width: 36rpx;
  height: 36rpx;
  flex-shrink: 0;
}
</style>
