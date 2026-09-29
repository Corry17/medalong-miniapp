<template>
  <view class="fl-screen">
    <view class="fl-nav">
      <view class="fl-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="fl-brand">正在整理</text>
      <view class="fl-online">
        <text class="online-dot"></text><text class="online-txt">加密处理</text>
      </view>
    </view>

    <scroll-view class="fl-scroll" scroll-y>
      <view class="fl-card gen-card">
        <view class="fl-gen">
          <view class="gen-av">🐰</view>
          <text class="gen-b">玉兔正在把诊室里的话，翻成大白话</text>
          <text class="gen-sub">分清「药怎么吃、检查做什么、什么时候复诊」</text>
        </view>

        <view class="fl-pbar">
          <view class="fl-pfill" :style="{ width: progress + '%' }"></view>
        </view>
        <view class="gen-steps">
          <view v-for="(s, i) in steps" :key="i" class="gen-step" :class="{ done: progress > s.at }">
            <text class="gen-step-no">{{ progress > s.at ? '✓' : i + 1 }}</text>
            <text class="gen-step-txt">{{ s.label }}</text>
          </view>
        </view>

        <view class="fl-src">
          <text class="src-label">信息来源</text>
          <text class="src-txt">本次就诊实时转写 · 你的健康档案</text>
        </view>
        <view class="fl-fact">凡是听不准的地方，都会如实标出，不会替医生编话。</view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, onUnmounted } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'

const progress = ref(8)
const steps = [
  { label: '梳理用药与剂量', at: 30 },
  { label: '整理检查与安排', at: 60 },
  { label: '生成大白话摘要', at: 90 }
]

const timer = setInterval(() => {
  progress.value += 4
  if (progress.value >= 100) {
    clearInterval(timer)
    finish()
  }
}, 90)

function finish(): void {
  const id = ''
  void id
  uni.redirectTo({ url: '/pages/summary/index' })
}

function back(): void {
  uni.redirectTo({ url: '/pages/visit/unasked' })
}

onUnmounted(() => clearInterval(timer))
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
  height: 92rpx;
  display: flex;
  align-items: center;
  padding: 0 24rpx;
  gap: 18rpx;
}
.fl-back {
  width: 60rpx;
  height: 60rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.fl-back .svg-ic {
  width: 38rpx;
  height: 38rpx;
}
.back-hover {
  opacity: 0.6;
}
.fl-brand {
  font-size: 30rpx;
  font-weight: 800;
  color: var(--ink);
}
.fl-online {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 8rpx;
}
.online-dot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
  background: #10b981;
}
.online-txt {
  font-size: 22rpx;
  color: #10b981;
}
.fl-scroll {
  flex: 1;
  min-height: 0;
}
.fl-card {
  margin: 8rpx 28rpx 24rpx;
  background: #fff;
  border-radius: 26rpx;
  padding: 30rpx 28rpx;
}
.fl-gen {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}
.gen-av {
  font-size: 70rpx;
}
.gen-b {
  margin-top: 16rpx;
  font-size: 31rpx;
  font-weight: 800;
  color: var(--ink);
}
.gen-sub {
  margin-top: 10rpx;
  font-size: 24rpx;
  color: var(--ink3);
}
.fl-pbar {
  margin: 30rpx 0 24rpx;
  height: 14rpx;
  border-radius: 7rpx;
  background: #ffe8e0;
  overflow: hidden;
}
.fl-pfill {
  height: 100%;
  background: linear-gradient(90deg, #ff8c69, #f56a44);
  border-radius: 7rpx;
  transition: width 0.12s linear;
}
.gen-steps {
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}
.gen-step {
  display: flex;
  align-items: center;
  gap: 14rpx;
}
.gen-step-no {
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  background: #f0ece6;
  color: #9a9aab;
  font-size: 23rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.gen-step.done .gen-step-no {
  background: #ff8c69;
  color: #fff;
}
.gen-step-txt {
  font-size: 26rpx;
  color: var(--ink2);
}
.fl-src {
  margin-top: 26rpx;
  padding-top: 20rpx;
  border-top: 2rpx solid #f6f3ee;
}
.src-label {
  font-size: 23rpx;
  color: var(--ink3);
}
.src-txt {
  display: block;
  margin-top: 6rpx;
  font-size: 25rpx;
  color: var(--ink2);
}
.fl-fact {
  margin-top: 14rpx;
  font-size: 23rpx;
  color: var(--ink3);
  line-height: 1.5;
}
</style>
