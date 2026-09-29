<template>
  <view class="me2-sub-page">
    <view class="me2-sub-nav">
      <view class="me2-sub-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="me2-sub-title">就诊历史</text>
      <view class="nav-placeholder"></view>
    </view>

    <scroll-view class="me2-sub-scroll" scroll-y>
      <view v-for="v in visits" :key="v.id" class="hist-card" hover-class="hist-hover" @click="openVisit(v)">
        <view class="hist-top">
          <text class="hist-dept">{{ v.dept }}</text>
          <text class="hist-stage" :class="v.stage">{{ v.stage === 'done' ? '已结束' : v.stage === 'pre' ? '候诊' : '就诊中' }}</text>
        </view>
        <text class="hist-meta">{{ v.date }} · {{ v.doctor }}</text>
        <text v-if="v.summary[0]" class="hist-sum">{{ v.summary[0] }}</text>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'
import type { Visit } from '@/types/patient'

const visits = computed<Visit[]>(() => store.state.visits)

function back(): void {
  uni.navigateBack({ fail: () => uni.reLaunch({ url: '/pages/profile/index' }) })
}
function openVisit(v: Visit): void {
  store.setCurrent(v.id)
  uni.navigateTo({ url: v.stage === 'done' ? '/pages/summary/index' : '/pages/visit/transcribe' })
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
.hist-card { background: #fff; border-radius: 22rpx; margin: 10rpx 32rpx; padding: 24rpx 26rpx; }
.hist-hover { opacity: 0.85; }
.hist-top { display: flex; align-items: center; justify-content: space-between; }
.hist-dept { font-size: 29rpx; font-weight: 800; color: var(--ink); }
.hist-stage { font-size: 21rpx; padding: 5rpx 14rpx; border-radius: 16rpx; }
.hist-stage.done { background: #f0f0f4; color: #9a9aab; }
.hist-stage.pre { background: #fff0eb; color: #e8755a; }
.hist-stage.intra { background: #e7f8f1; color: #10b981; }
.hist-meta { display: block; margin-top: 10rpx; font-size: 24rpx; color: var(--ink3); }
.hist-sum { display: block; margin-top: 10rpx; font-size: 25rpx; color: var(--ink2); line-height: 1.5; }
</style>
