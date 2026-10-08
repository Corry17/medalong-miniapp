<template>
  <view class="fl-screen">
    <view class="fl-nav">
      <view class="fl-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="fl-brand">就诊中</text>
      <view class="fl-online">
        <text class="online-dot"></text><text class="online-txt">家人在场</text>
      </view>
    </view>

    <scroll-view class="fl-scroll" scroll-y>
      <view class="fl-presence">
        <view class="presence-hero">
          <view class="presence-av">{{ user.avatarChar }}</view>
          <text class="presence-breathe">正在诊室里…</text>
        </view>
        <view class="fl-live-label">
          <text class="live-dot"></text><text class="live-txt">现场同步</text>
        </view>
        <view class="fl-liveflow">
          <view class="fl-li">你可以安心和医生说话，家人远程看着。</view>
          <view class="fl-li">关键的药和检查，我会单独标出来。</view>
          <view class="fl-li">没听清的地方，随时让我用大白话再说一遍。</view>
        </view>

        <view class="fl-whisper pinned">
          <text class="whisper-label">家人悄悄给你打气</text>
          <text class="whisper-txt">别紧张，我一直都在，出来给我打电话。</text>
        </view>

        <view class="fl-reconn">
          <SvgIcon :name="19" color="#10b981" />
          <text class="reconn-txt">连接稳定 · 内容加密同步</text>
        </view>
      </view>
    </scroll-view>

    <view class="fl-recbar">
      <view class="fl-btn g" hover-class="btn-hover" @click="goTranscribe">查看实时转写</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'

const user = computed(() => store.state.user)

function back(): void {
  uni.redirectTo({ url: '/pages/prepare/card' })
}
function goTranscribe(): void {
  store.setStage(store.state.currentId ?? '', 'intra')
  uni.redirectTo({ url: '/pages/visit/transcribe' })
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
.fl-presence {
  padding: 20rpx 28rpx 30rpx;
  /* 覆盖 global.scss 同名 flex 行布局（合并后的命名冲突），本页为纵向流式 */
  display: block;
}
.presence-hero {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 40rpx 0 20rpx;
}
.presence-av {
  width: 150rpx;
  height: 150rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
  font-size: 56rpx;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  animation: flbreath 3s ease-in-out infinite;
}
@keyframes flbreath {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(255, 140, 105, 0.3);
  }
  50% {
    box-shadow: 0 0 0 30rpx rgba(255, 140, 105, 0);
  }
}
.presence-breathe {
  margin-top: 24rpx;
  font-size: 28rpx;
  color: var(--ink2);
}
.fl-live-label {
  display: flex;
  align-items: center;
  gap: 10rpx;
  justify-content: center;
  margin: 10rpx 0 16rpx;
}
.live-dot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
  background: #ff4d4f;
  animation: flLivePulse 1.2s ease-in-out infinite;
}
@keyframes flLivePulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.3;
  }
}
.live-txt {
  font-size: 24rpx;
  color: #ff4d4f;
}
.fl-liveflow {
  background: #fff;
  border-radius: 24rpx;
  padding: 10rpx 26rpx;
}
.fl-li {
  padding: 20rpx 0;
  font-size: 26rpx;
  color: var(--ink2);
  line-height: 1.55;
  border-bottom: 2rpx solid #f6f3ee;
}
.fl-li:last-child {
  border-bottom: none;
}
.fl-whisper {
  margin-top: 20rpx;
  background: linear-gradient(135deg, #fff4f0, #ffe9e1);
  border-radius: 22rpx;
  padding: 24rpx 26rpx;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}
.whisper-label {
  font-size: 22rpx;
  color: #e8755a;
}
.whisper-txt {
  font-size: 27rpx;
  color: var(--ink);
  line-height: 1.5;
}
.fl-reconn {
  margin-top: 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
}
.fl-reconn .svg-ic {
  width: 32rpx;
  height: 32rpx;
}
.reconn-txt {
  font-size: 23rpx;
  color: #10b981;
}
.fl-recbar {
  flex-shrink: 0;
  padding: 14rpx 28rpx calc(20rpx + env(safe-area-inset-bottom));
  background: #fff;
  border-top: 2rpx solid #f4f1ec;
  /* 覆盖 global.scss 同名样式（inline-flex + margin-left:auto），恢复满宽 */
  display: block;
  margin-left: 0;
}
.fl-btn {
  height: 92rpx;
  border-radius: 46rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 29rpx;
  font-weight: 700;
}
.fl-btn.g {
  background: #10b981;
  color: #fff;
}
.btn-hover {
  opacity: 0.85;
}
</style>
