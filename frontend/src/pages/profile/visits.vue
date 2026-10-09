<template>
  <view class="vs-page">
    <view class="vs-nav">
      <view class="vs-back" hover-class="tap-dim" @click="back">‹</view>
      <text class="vs-brand">就诊记录</text>
    </view>

    <scroll-view class="vs-scroll" scroll-y>
      <view class="vs-count">共 {{ visits.length }} 次就诊 · 每次都有大白话摘要</view>

      <view
        v-for="v in visits"
        :key="v.id"
        class="vi"
        hover-class="vi-hover"
        @click="openArchive(v)"
      >
        <view class="vi-date"><text class="b">{{ v.big }}</text><text class="y">{{ v.year }}</text></view>
        <view class="vi-main">
          <text class="b">{{ v.dept }}</text>
          <text class="s">{{ v.meta }}</text>
        </view>
        <text class="vi-tag" :class="{ live: v.live }">{{ v.live ? '进行中' : '有摘要' }}</text>
        <text class="vi-arr">›</text>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
interface VisitRow {
  id: string
  big: string
  year: string
  dept: string
  meta: string
  live?: boolean
}

const visits: VisitRow[] = [
  { id: 'v1', big: '9/6', year: '2026', dept: '老年医学科', meta: '张明主任 · 爸妈家 · 09:30' },
  { id: 'v2', big: '8/2', year: '2026', dept: '心内科', meta: '李芳主任 · 爸妈家 · 14:00' },
  { id: 'v3', big: '7/5', year: '2026', dept: '老年医学科', meta: '张明主任 · 爸妈家 · 10:30' }
]

function openArchive(v: VisitRow): void {
  if (v.live) {
    uni.showToast({ title: '这次就诊还在进行中，结束后才有摘要', icon: 'none' })
    return
  }
  uni.navigateTo({ url: '/pages/profile/archive' })
}

function back(): void {
  uni.navigateBack({ delta: 1 })
}
</script>

<style lang="scss" scoped>
.vs-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.vs-nav {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
}
.vs-back {
  width: 76rpx;
  height: 76rpx;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 4rpx 12rpx rgba(60, 40, 20, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--ink);
  font-size: 44rpx;
  font-weight: 300;
  flex-shrink: 0;
}
.vs-brand {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
}
.vs-scroll {
  flex: 1;
  min-height: 0;
  padding: 8rpx 32rpx 56rpx;
}
.vs-count {
  font-size: 26rpx;
  font-weight: 800;
  color: var(--ink3);
  margin: 8rpx 8rpx 22rpx;
}
.vi {
  display: flex;
  align-items: center;
  gap: 26rpx;
  background: #fff;
  border-radius: 32rpx;
  padding: 30rpx 32rpx;
  margin-bottom: 22rpx;
  box-shadow: 0 4rpx 14rpx rgba(60, 40, 20, 0.05);
}
.vi-hover {
  transform: scale(0.985);
}
.vi-date {
  width: 104rpx;
  flex-shrink: 0;
  text-align: center;
  background: var(--coral-bg, #fff0eb);
  border-radius: 26rpx;
  padding: 18rpx 8rpx;
}
.vi-date .b {
  display: block;
  font-size: 36rpx;
  color: #e8755a;
  font-weight: 800;
  line-height: 1.1;
}
.vi-date .y {
  display: block;
  font-size: 21rpx;
  color: var(--ink3);
  margin-top: 6rpx;
}
.vi-main {
  flex: 1;
  min-width: 0;
}
.vi-main .b {
  display: block;
  font-size: 31rpx;
  font-weight: 700;
  color: var(--ink);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.vi-main .s {
  display: block;
  font-size: 25rpx;
  color: var(--ink3);
  margin-top: 8rpx;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.vi-tag {
  font-size: 21rpx;
  font-weight: 700;
  color: #2e9e66;
  background: #e7f8ef;
  border-radius: 14rpx;
  padding: 6rpx 16rpx;
  flex-shrink: 0;
}
.vi-tag.live {
  color: #e8633f;
  background: #ffede7;
}
.vi-arr {
  color: var(--ink3);
  font-size: 38rpx;
  font-weight: 300;
  flex-shrink: 0;
}
.tap-dim {
  opacity: 0.85;
}
</style>
