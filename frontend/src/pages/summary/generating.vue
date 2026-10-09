<template>
  <view class="fl-screen gn-screen">
    <view class="gn-gen">
      <view class="gn-genbun"><text class="gn-bun">🐰</text></view>
      <view class="gn-h2">玉兔AI在整理…</view>
      <view class="gn-p">帮您把今天医生说的话，变成看得懂的大白话</view>
      <view class="gn-pbar"><view class="gn-pfill" :style="{ width: progress + '%' }"></view></view>
      <view class="gn-note">女儿小敏也会同步收到这份摘要</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { onLoad, onUnload } from '@dcloudio/uni-app'
import { ref } from 'vue'
import { store } from '@/store/patient'

const progress = ref(0)
let timer: ReturnType<typeof setInterval> | null = null

onLoad(() => {
  timer = setInterval(() => {
    progress.value = Math.min(100, progress.value + 6)
    if (progress.value >= 100 && timer) {
      clearInterval(timer)
      timer = null
      // 生成完成：就诊收尾并进入摘要
      const id = store.state.currentId
      if (id) store.finishVisit(id)
      setTimeout(() => {
        uni.redirectTo({ url: '/pages/summary/index' })
      }, 400)
    }
  }, 120)
})

onUnload(() => {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
})
</script>

<style lang="scss" scoped>
.gn-screen {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.gn-gen {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 52rpx;
}
.gn-genbun {
  width: 192rpx;
  height: 192rpx;
  border-radius: 50%;
  background: var(--coral-bg, #fff0eb);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 48rpx;
  animation: gnBreath 2s ease-in-out infinite;
}
.gn-bun {
  font-size: 96rpx;
}
@keyframes gnBreath {
  0%, 100% {
    transform: scale(1);
    opacity: 1;
  }
  50% {
    transform: scale(1.08);
    opacity: 0.85;
  }
}
.gn-h2 {
  font-size: 42rpx;
  font-weight: 900;
  color: var(--ink);
  margin-bottom: 16rpx;
}
.gn-p {
  font-size: 29rpx;
  color: var(--ink2);
  line-height: 1.6;
  margin-bottom: 40rpx;
}
.gn-pbar {
  width: 100%;
  max-width: 560rpx;
  height: 18rpx;
  border-radius: 12rpx;
  background: #f2eae4;
  overflow: hidden;
}
.gn-pfill {
  height: 100%;
  background: linear-gradient(90deg, #ff8c69, #ffa98f);
  border-radius: 12rpx;
  transition: width 0.4s ease;
}
.gn-note {
  font-size: 24rpx;
  color: var(--ink3);
  margin-top: 24rpx;
}
</style>
