<template>
  <view class="me2-mb-page">
    <view class="me2-mb-nav">
      <view class="me2-mb-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#fff" />
      </view>
      <text class="me2-mb-title">会员中心</text>
      <view class="nav-placeholder"></view>
    </view>

    <scroll-view class="me2-mb-scroll" scroll-y>
      <view class="me2-mb-hero">
        <text class="mb-plan">当前套餐：体验会员</text>
        <text class="mb-expire">已解锁核心就诊陪伴能力</text>
      </view>

      <view class="me2-pcat">套餐权益</view>
      <view class="me2-pcard">
        <view class="me2-prow">
          <text class="prow-name">可加入家庭数</text>
          <text class="me2-val">10 个</text>
        </view>
        <view class="me2-prow">
          <text class="prow-name">诊中实时同步</text>
          <text class="me2-val">✓</text>
        </view>
        <view class="me2-prow">
          <text class="prow-name">大白话摘要</text>
          <text class="me2-val">✓</text>
        </view>
        <view class="me2-prow">
          <text class="prow-name">用药与复诊提醒</text>
          <text class="me2-val">✓</text>
        </view>
      </view>

      <view class="me2-upgrade">升级方案待上线 · 本页为高保真演示</view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import SvgIcon from '@/components/SvgIcon.vue'

function back(): void {
  uni.navigateBack({ fail: () => uni.reLaunch({ url: '/pages/profile/index' }) })
}
</script>

<style lang="scss" scoped>
.me2-mb-page { display: flex; flex-direction: column; height: 100vh; background: var(--warm); }
.me2-mb-nav { flex-shrink: 0; height: 92rpx; display: flex; align-items: center; justify-content: space-between; padding: 0 24rpx; background: #1a1a2e; }
.me2-mb-back { width: 64rpx; height: 64rpx; display: flex; align-items: center; justify-content: center; }
.me2-mb-back .svg-ic { width: 38rpx; height: 38rpx; }
.back-hover { opacity: 0.6; }
.me2-mb-title { font-size: 31rpx; font-weight: 800; color: #fff; }
.nav-placeholder { width: 64rpx; }
.me2-mb-scroll { flex: 1; min-height: 0; }
.me2-mb-hero { background: linear-gradient(150deg, #2d2d44, #1a1a2e); padding: 40rpx 32rpx 46rpx; display: flex; flex-direction: column; gap: 10rpx; }
.mb-plan { font-size: 36rpx; font-weight: 800; color: #fff; }
.mb-expire { font-size: 25rpx; color: rgba(255,255,255,.7); }
.me2-pcat { display: block; margin: 26rpx 32rpx 10rpx; font-size: 25rpx; font-weight: 800; color: var(--ink2); }
.me2-pcard { background: #fff; border-radius: 22rpx; margin: 0 32rpx; padding: 0 26rpx; }
.me2-prow { display: flex; align-items: center; justify-content: space-between; padding: 26rpx 0; border-bottom: 2rpx solid #f6f3ee; }
.me2-prow:last-child { border-bottom: none; }
.prow-name { font-size: 27rpx; color: var(--ink2); }
.me2-val { font-size: 27rpx; font-weight: 800; color: var(--ink); }
.me2-upgrade { text-align: center; padding: 34rpx; font-size: 23rpx; color: var(--ink3); }
</style>
