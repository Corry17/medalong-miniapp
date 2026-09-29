<template>
  <view class="me2-sub-page">
    <view class="me2-sub-nav">
      <view class="me2-sub-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="me2-sub-title">用药与复诊提醒</text>
      <view class="nav-placeholder"></view>
    </view>

    <scroll-view class="me2-sub-scroll" scroll-y>
      <view v-for="r in reminders" :key="r.id" class="rem-card">
        <view class="rem-ic" :class="r.kind">{{ r.kind === 'med' ? '💊' : '📅' }}</view>
        <view class="rem-body">
          <text class="rem-title">{{ r.title }}</text>
          <text class="rem-sub">{{ r.sub }}</text>
          <text class="rem-src">{{ r.src }}</text>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'

const reminders = computed(() => store.reminders())

function back(): void {
  uni.navigateBack({ fail: () => uni.reLaunch({ url: '/pages/profile/index' }) })
}
</script>

<style lang="scss" scoped>
.me2-sub-page { display: flex; flex-direction: column; height: 100vh; background: var(--warm); }
.me2-sub-nav { flex-shrink: 0; height: 92rpx; display: flex; align-items: center; justify-content: space-between; padding: 0 24rpx; }
.me2-sub-back { width: 64rpx; height: 64rpx; display: flex; align-items: center; justify-content: center; }
.me2-sub-back .svg-ic { width: 38rpx; height: 38rpx; }
.back-hover { opacity: 0.6; }
.me2-sub-title { font-size: 31rpx; font-weight: 800; color: var(--ink); }
.nav-placeholder { width: 64rpx; }
.me2-sub-scroll { flex: 1; min-height: 0; padding: 8rpx 0 40rpx; }
.rem-card { display: flex; gap: 18rpx; background: #fff; border-radius: 22rpx; margin: 10rpx 32rpx; padding: 24rpx 26rpx; }
.rem-ic { width: 72rpx; height: 72rpx; border-radius: 20rpx; background: #fff0eb; display: flex; align-items: center; justify-content: center; font-size: 36rpx; flex-shrink: 0; }
.rem-body { display: flex; flex-direction: column; gap: 6rpx; }
.rem-title { font-size: 28rpx; font-weight: 800; color: var(--ink); }
.rem-sub { font-size: 24rpx; color: var(--ink2); }
.rem-src { font-size: 21rpx; color: var(--ink3); }
</style>
