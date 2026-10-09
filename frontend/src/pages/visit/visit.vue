<template>
  <view class="fl-screen">
    <view class="fl-nav">
      <view class="fl-back" hover-class="tap-dim" @click="back">‹</view>
      <text class="fl-brand">就诊</text>
    </view>

    <scroll-view class="fl-scroll" scroll-y>
      <view class="vs-hero">
        <view class="vs-h">今天的就诊</view>
        <view class="vs-line">🏠 老年医学科 · 复诊 · <text class="tag gray">待开始</text></view>
        <view class="vs-line">🕐 今天 09:42 · 张明主任</view>
        <view class="vs-line">📍 三甲医院 · 门诊 3 楼</view>
        <view class="famchip"><view class="dot"></view>女儿小敏会同步收到摘要</view>
      </view>

      <view class="fl-btn p" hover-class="tap-dim" @click="startVisit">⊙ 就诊开始，玉兔AI帮我记</view>

      <view class="sec-label">开始前，可再确认一下</view>
      <view class="li" hover-class="li-hover" @click="goChief">
        <view class="li-ic">✏️</view>
        <view class="li-body">
          <view class="li-t">主诉已整理好</view>
          <view class="li-s">血压血糖、在吃的药、想问的，都能再改</view>
        </view>
        <text class="li-arr">›</text>
      </view>
      <view class="li" hover-class="li-hover" @click="askQ">
        <view class="li-ic">❓</view>
        <view class="li-body">
          <view class="li-t">3 个想问医生的问题</view>
          <view class="li-s">二甲双胍胃不舒服能不能换、新药冲不冲突…</view>
        </view>
        <text class="li-arr">›</text>
      </view>

      <view class="sec-label">就诊结束后再看</view>
      <view class="li" hover-class="li-hover" @click="goHistory">
        <view class="li-ic">🕐</view>
        <view class="li-body">
          <view class="li-t">历史就诊摘要</view>
          <view class="li-s">9月6日等 3 次，都有大白话摘要</view>
        </view>
        <text class="tag green">有摘要</text>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { store } from '@/store/patient'

function back(): void {
  uni.navigateBack({ delta: 1 })
}

/** 就诊开始：推进状态并进入就诊中（presence） */
function startVisit(): void {
  const id = store.state.currentId
  if (id) store.setStage(id, 'intra')
  uni.navigateTo({ url: '/pages/visit/presence' })
}

function goChief(): void {
  uni.navigateTo({ url: '/pages/prepare/chief' })
}

function askQ(): void {
  uni.showToast({ title: '已为您准备好 3 个问题，就诊中会提醒您逐个问医生', icon: 'none' })
}

function goHistory(): void {
  uni.reLaunch({ url: '/pages/visit/list' })
}
</script>

<style lang="scss" scoped>
.fl-screen {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.fl-nav {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
}
.fl-back {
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
.fl-brand {
  font-size: 36rpx;
  font-weight: 800;
  color: var(--ink);
}
.fl-scroll {
  flex: 1;
  min-height: 0;
  padding: 8rpx 32rpx 68rpx;
}
.vs-hero {
  background: linear-gradient(135deg, #fff3ee, #ffe7de);
  border-radius: 36rpx;
  padding: 36rpx 34rpx;
  margin-bottom: 28rpx;
}
.vs-h {
  font-size: 44rpx;
  font-weight: 900;
  color: var(--ink);
  margin-bottom: 24rpx;
}
.vs-line {
  display: flex;
  align-items: center;
  gap: 18rpx;
  font-size: 29rpx;
  color: var(--ink2);
  line-height: 1.5;
  margin-top: 16rpx;
}
.famchip {
  display: inline-flex;
  align-items: center;
  gap: 12rpx;
  background: #eaf7ef;
  color: #1f6b46;
  font-size: 25rpx;
  font-weight: 700;
  padding: 12rpx 24rpx;
  border-radius: 40rpx;
  margin-top: 24rpx;
}
.dot {
  width: 14rpx;
  height: 14rpx;
  border-radius: 50%;
  background: #10b981;
}
.fl-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16rpx;
  width: 100%;
  border-radius: 28rpx;
  padding: 30rpx;
  font-size: 33rpx;
  font-weight: 800;
}
.fl-btn.p {
  background: var(--coral, #ff8c69);
  color: #fff;
  box-shadow: 0 16rpx 40rpx rgba(255, 140, 105, 0.32);
}
.sec-label {
  font-size: 26rpx;
  font-weight: 800;
  color: var(--ink2);
  margin: 32rpx 8rpx 18rpx;
}
.li {
  display: flex;
  align-items: center;
  gap: 24rpx;
  width: 100%;
  background: #fff;
  border-radius: 28rpx;
  padding: 26rpx 30rpx;
  box-shadow: 0 4rpx 14rpx rgba(60, 40, 20, 0.05);
  margin-bottom: 20rpx;
}
.li-hover {
  background: #faf6f2;
}
.li-ic {
  width: 84rpx;
  height: 84rpx;
  border-radius: 24rpx;
  background: var(--coral-bg, #fff0eb);
  color: var(--coral, #ff8c69);
  font-size: 38rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.li-body {
  flex: 1;
  min-width: 0;
}
.li-t {
  font-size: 32rpx;
  font-weight: 800;
  color: var(--ink);
}
.li-s {
  font-size: 26rpx;
  color: var(--ink3);
  margin-top: 4rpx;
  line-height: 1.5;
}
.li-arr {
  color: var(--ink3);
  font-size: 36rpx;
  font-weight: 300;
  flex-shrink: 0;
}
.tag {
  display: inline-block;
  font-size: 22rpx;
  font-weight: 800;
  padding: 6rpx 18rpx;
  border-radius: 40rpx;
  flex-shrink: 0;
}
.tag.gray {
  background: #f0ece6;
  color: var(--ink3);
}
.tag.green {
  background: #e7f7f0;
  color: #0a8f68;
}
.tap-dim {
  opacity: 0.85;
}
</style>
