<template>
  <view class="subpage">
    <view class="sub-navbar">
      <view class="sub-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="sub-title">历史就诊</text>
      <view class="nav-placeholder"></view>
    </view>

    <scroll-view class="sub-scroll" scroll-y>
      <view v-for="v in visits" :key="v.id" class="history-entry" hover-class="entry-hover" @click="openVisit(v)">
        <view class="he-top">
          <text class="he-dept">{{ v.dept }}</text>
          <text class="he-date">{{ v.date }}</text>
        </view>
        <text class="he-meta">{{ v.doctor }} · {{ v.place }}</text>
      </view>
      <view v-if="visits.length === 0" class="empty-state">暂无历史就诊</view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'
import type { Visit } from '@/types/patient'

const visits = computed<Visit[]>(() => store.state.visits.filter((v) => v.stage === 'done'))

function back(): void {
  uni.navigateBack({ fail: () => uni.reLaunch({ url: '/pages/home/index' }) })
}
function openVisit(v: Visit): void {
  store.setCurrent(v.id)
  uni.navigateTo({ url: '/pages/summary/index?id=' + v.id })
}
</script>

<style lang="scss" scoped>
.subpage { display: flex; flex-direction: column; height: 100vh; background: var(--warm); }
.sub-navbar { flex-shrink: 0; height: 92rpx; display: flex; align-items: center; justify-content: space-between; padding: 0 24rpx; }
.sub-back { width: 64rpx; height: 64rpx; display: flex; align-items: center; justify-content: center; }
.sub-back .svg-ic { width: 38rpx; height: 38rpx; }
.back-hover { opacity: 0.6; }
.sub-title { font-size: 31rpx; font-weight: 800; color: var(--ink); }
.nav-placeholder { width: 64rpx; }
.sub-scroll { flex: 1; min-height: 0; padding: 8rpx 0 40rpx; }
.history-entry { background: #fff; border-radius: 22rpx; margin: 10rpx 32rpx; padding: 24rpx 26rpx; }
.entry-hover { opacity: 0.85; }
.he-top { display: flex; align-items: center; justify-content: space-between; }
.he-dept { font-size: 29rpx; font-weight: 800; color: var(--ink); }
.he-date { font-size: 22rpx; color: var(--ink3); }
.he-meta { display: block; margin-top: 8rpx; font-size: 24rpx; color: var(--ink3); }
.empty-state { text-align: center; color: var(--ink3); padding: 80rpx; }
</style>
