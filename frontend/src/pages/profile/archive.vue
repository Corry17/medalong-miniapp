<template>
  <view class="me2-sub-page">
    <view class="me2-sub-nav">
      <view class="me2-sub-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="me2-sub-title">我的就诊档案</text>
      <view class="nav-placeholder"></view>
    </view>

    <scroll-view class="me2-sub-scroll" scroll-y>
      <view v-for="v in doneList" :key="v.id" class="summary-card" hover-class="sum-hover" @click="openSummary(v)">
        <view class="sc-top">
          <text class="sc-dept">{{ v.dept }}</text>
          <text class="sc-date">{{ v.date }}</text>
        </view>
        <text class="sc-doctor">{{ v.doctor }} · {{ v.place }}</text>
        <view v-if="v.summary.length" class="sc-body">{{ v.summary[0] }}</view>
        <view class="me2-rm-src">来源：{{ v.date }} {{ v.doctor }}诊室</view>
      </view>
      <view v-if="doneList.length === 0" class="empty-state">还没有已结束的档案</view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'
import type { Visit } from '@/types/patient'

const doneList = computed<Visit[]>(() => store.state.visits.filter((v) => v.stage === 'done'))

function back(): void {
  uni.navigateBack({ fail: () => uni.reLaunch({ url: '/pages/profile/index' }) })
}
function openSummary(v: Visit): void {
  store.setCurrent(v.id)
  uni.navigateTo({ url: '/pages/summary/index?id=' + v.id })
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
.summary-card { background: #fff; border-radius: 22rpx; margin: 10rpx 32rpx; padding: 24rpx 26rpx; }
.sum-hover { opacity: 0.85; }
.sc-top { display: flex; align-items: center; justify-content: space-between; }
.sc-dept { font-size: 29rpx; font-weight: 800; color: var(--ink); }
.sc-date { font-size: 22rpx; color: var(--ink3); }
.sc-doctor { display: block; margin-top: 8rpx; font-size: 24rpx; color: var(--ink3); }
.sc-body { margin-top: 12rpx; font-size: 26rpx; color: var(--ink2); line-height: 1.6; }
.me2-rm-src { margin-top: 12rpx; font-size: 21rpx; color: var(--ink3); }
.empty-state { text-align: center; color: var(--ink3); padding: 80rpx; }
</style>
