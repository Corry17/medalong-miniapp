<template>
  <view class="fb-page">
    <view class="fb-nav">
      <view class="fb-back" hover-class="tap-dim" @click="back">‹</view>
      <text class="fb-brand">纠正玉兔AI</text>
    </view>

    <scroll-view class="fb-scroll" scroll-y>
      <view class="fb-title">玉兔AI哪里说得不对？</view>
      <view class="fb-sub">说一句、打几个字都行。您的每一次纠正，玉兔AI都会记住，下次不再弄错。</view>

      <textarea
        v-model="text"
        class="fb-text"
        placeholder="比如：药的次数好像记错了，我一天只吃一次，不是两次……"
        :maxlength="300"
      />

      <view class="fb-mic" :class="{ rec: recording }" @click="toggleRec">
        <text class="mic-ic">🎤</text>
        <text class="mic-tx">{{ recording ? '正在听…再点结束' : '按住说话也行' }}</text>
      </view>

      <view class="fb-submit" hover-class="tap-dim" @click="submit">提交给玉兔AI</view>

      <view class="fb-done-tip" v-if="submitted">✓ 已提交，玉兔AI会在后续摘要里按您说的改。</view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const text = ref('')
const recording = ref(false)
const submitted = ref(false)

function toggleRec(): void {
  recording.value = !recording.value
  if (!recording.value && !text.value) {
    text.value = '药的次数好像记错了，我一天只吃一次，不是两次。'
  }
}

function submit(): void {
  const v = text.value.trim()
  if (!v) {
    uni.showToast({ title: '先说说哪里不对吧', icon: 'none' })
    return
  }
  submitted.value = true
  uni.showToast({ title: '已提交给玉兔AI', icon: 'none' })
  text.value = ''
  recording.value = false
}

function back(): void {
  uni.navigateBack({ delta: 1 })
}
</script>

<style lang="scss" scoped>
.fb-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.fb-nav {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
}
.fb-back {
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
.fb-brand {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
}
.fb-scroll {
  flex: 1;
  min-height: 0;
  padding: 8rpx 32rpx 56rpx;
}
.fb-title {
  font-size: 46rpx;
  font-weight: 800;
  color: var(--ink);
  margin: 16rpx 4rpx 16rpx;
}
.fb-sub {
  font-size: 28rpx;
  color: var(--ink2);
  line-height: 1.7;
  margin: 0 4rpx 36rpx;
}
.fb-text {
  width: 100%;
  min-height: 300rpx;
  border: 3rpx solid #ece6de;
  border-radius: 36rpx;
  padding: 32rpx;
  font-size: 32rpx;
  line-height: 1.7;
  background: #fff;
  color: var(--ink);
  box-sizing: border-box;
}
.fb-mic {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  margin: 32rpx auto 8rpx;
  width: 176rpx;
  height: 176rpx;
  border-radius: 50%;
  border: 4rpx solid #ffd6cc;
  background: var(--coral-bg, #fff0eb);
  color: #e8755a;
}
.fb-mic.rec {
  background: linear-gradient(135deg, #ff9b7a, #f5603d);
  color: #fff;
  border-color: transparent;
  animation: fbPulse 1.2s infinite;
}
@keyframes fbPulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.05);
  }
}
.mic-ic {
  font-size: 56rpx;
}
.mic-tx {
  font-size: 24rpx;
  font-weight: 700;
}
.fb-submit {
  width: 100%;
  height: 104rpx;
  margin-top: 36rpx;
  border-radius: 30rpx;
  background: linear-gradient(135deg, #ff9b7a, #f5603d);
  color: #fff;
  font-size: 34rpx;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 14rpx 36rpx rgba(245, 96, 61, 0.28);
}
.fb-done-tip {
  margin-top: 28rpx;
  text-align: center;
  font-size: 26rpx;
  color: #2e9e66;
  font-weight: 700;
}
.tap-dim {
  opacity: 0.85;
}
</style>
