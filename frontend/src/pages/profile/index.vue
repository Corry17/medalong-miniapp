<template>
  <view class="me-page">
    <scroll-view class="me2-scroll" scroll-y>
      <view class="me2-bg"></view>
      <view class="user-card hero">
        <view class="avatar" :class="'avc' + user.avatarColor">{{ user.avatarChar }}</view>
        <view class="user-info">
          <text class="me2-nick">{{ user.nick }}</text>
          <view class="me2-idline">
            <text class="me2-idtag">{{ user.identity === 'patient' ? '患者' : '家属' }}</text>
            <text class="me2-phone">{{ user.boundPhone }}</text>
          </view>
        </view>
        <view class="me2-vip" hover-class="vip-hover" @click="goMember">
          <text class="vip-txt">会员中心</text>
          <SvgIcon :name="9" color="#fff" />
        </view>
      </view>

      <view class="me2-ucarr">
        <view class="me2-ucard" hover-class="uc-hover" @click="goVisits">
          <text class="uc-num">{{ visitTotal }}</text>
          <text class="uc-label">份就诊档案</text>
        </view>
        <view class="me2-ucard" hover-class="uc-hover" @click="goRemind">
          <text class="uc-num">{{ remindTotal }}</text>
          <text class="uc-label">条进行提醒</text>
        </view>
        <view class="me2-ucard" hover-class="uc-hover" @click="goFamily">
          <text class="uc-num">{{ familyTotal }}</text>
          <text class="uc-label">个家庭</text>
        </view>
      </view>

      <text class="me2-gtitle">健康服务</text>
      <view class="me-section">
        <view class="me2-card">
          <view class="me2-row" hover-class="row-hover" @click="goArchive">
            <view class="me-icon"><SvgIcon :name="10" color="#FF8C69" /></view>
            <text class="me2-row-name">我的就诊档案</text>
            <SvgIcon class="me2-arrow" :name="11" color="#c9c9d4" />
          </view>
          <view class="me2-row" hover-class="row-hover" @click="goRemind">
            <view class="me-icon"><SvgIcon :name="12" color="#FF8C69" /></view>
            <text class="me2-row-name">用药与复诊提醒</text>
            <SvgIcon class="me2-arrow" :name="11" color="#c9c9d4" />
          </view>
          <view class="me2-row" hover-class="row-hover" @click="goVisits">
            <view class="me-icon"><SvgIcon :name="13" color="#FF8C69" /></view>
            <text class="me2-row-name">就诊历史</text>
            <SvgIcon class="me2-arrow" :name="11" color="#c9c9d4" />
          </view>
        </view>
      </view>

      <text class="me2-gtitle">账号与设置</text>
      <view class="me-section">
        <view class="me2-card">
          <view class="me2-row" hover-class="row-hover" @click="goMember">
            <view class="me-icon"><SvgIcon :name="15" color="#FF8C69" /></view>
            <text class="me2-row-name">会员与套餐</text>
            <SvgIcon class="me2-arrow" :name="11" color="#c9c9d4" />
          </view>
          <view class="me2-row" hover-class="row-hover" @click="goSettings">
            <view class="me-icon"><SvgIcon :name="16" color="#FF8C69" /></view>
            <text class="me2-row-name">设置</text>
            <SvgIcon class="me2-arrow" :name="11" color="#c9c9d4" />
          </view>
          <view class="me2-row" hover-class="row-hover" @click="goFeedback">
            <view class="me-icon"><SvgIcon :name="17" color="#FF8C69" /></view>
            <text class="me2-row-name">意见反馈</text>
            <SvgIcon class="me2-arrow" :name="11" color="#c9c9d4" />
          </view>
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
  width: 36rpx;
  height: 36rpx;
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
</style>
