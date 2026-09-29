<template>
  <view class="fl-screen">
    <view class="fl-nav">
      <view class="fl-back" hover-class="back-hover" @click="goHome">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="fl-brand">玉兔伴诊</text>
      <view class="fl-online">
        <text class="online-dot"></text><text class="online-txt">守护中</text>
      </view>
    </view>

    <scroll-view class="fl-scroll" scroll-y>
      <view class="fl-card">
        <view class="fl-hline">
          <view class="fl-hic"><SvgIcon :name="18" color="#FF8C69" /></view>
          <view class="fl-hbody">
            <text class="fl-htitle">先说给我听，我帮你理成就诊卡</text>
            <text class="fl-hsub">不用组织语言，想到什么说什么</text>
          </view>
        </view>

        <view class="fl-chat">
          <view class="fl-bub ai">你好，我是玉兔。这次是哪里不舒服？从多久前开始的呀？</view>
          <view v-for="(m, i) in msgs" :key="i" class="fl-bub me">{{ m }}</view>
        </view>

        <view class="fl-askbun">
          <view class="fl-ask ai" hover-class="ask-hover" @click="addPhrase('大概有两个星期了')">大概两个星期了</view>
          <view class="fl-ask ai" hover-class="ask-hover" @click="addPhrase('主要是晚上睡不好，心慌')">晚上睡不好，心慌</view>
          <view class="fl-ask ai" hover-class="ask-hover" @click="addPhrase('走路快了胸口有点闷')">走路快了胸闷</view>
        </view>

        <view class="fl-warn">
          <SvgIcon :name="6" color="#E8755A" />
          <text class="warn-txt">我不会替代医生诊断，只帮你把话理清楚，让医生听得更明白。</text>
        </view>

        <view class="fl-segs">
          <view class="fl-seg done"><text class="seg-no">✓</text><text class="seg-txt">主诉</text></view>
          <view class="fl-seg"><text class="seg-no">2</text><text class="seg-txt">就诊卡</text></view>
          <view class="fl-seg"><text class="seg-no">3</text><text class="seg-txt">就诊</text></view>
          <view class="fl-seg"><text class="seg-no">4</text><text class="seg-txt">摘要</text></view>
        </view>
      </view>
    </scroll-view>

    <view class="fl-composer">
      <view class="fl-typerow">
        <input v-model="text" class="fl-type" placeholder="说说哪里不舒服…" confirm-type="send" @confirm="send" />
        <view class="fl-send" hover-class="send-hover" @click="send">发送</view>
      </view>
      <view class="fl-modes">
        <view class="fl-mode main" :class="{ rec: recording }" @touchstart.stop.prevent="down" @touchend.stop.prevent="up">按住 说话</view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import SvgIcon from '@/components/SvgIcon.vue'

const text = ref('')
const msgs = ref<string[]>([])
const recording = ref(false)

onLoad((q) => {
  if (q && q.id) {
    // 继续已有就诊的主诉整理
  }
})

function send(): void {
  const t = text.value.trim()
  if (!t) return
  msgs.value.push(t)
  text.value = ''
}
function addPhrase(p: string): void {
  msgs.value.push(p)
}
function down(): void {
  recording.value = true
}
function up(): void {
  recording.value = false
}
function goHome(): void {
  uni.reLaunch({ url: '/pages/home/index' })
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
.fl-card {
  margin: 8rpx 28rpx 24rpx;
  background: #fff;
  border-radius: 26rpx;
  padding: 26rpx;
}
.fl-hline {
  display: flex;
  gap: 16rpx;
}
.fl-hic {
  width: 68rpx;
  height: 68rpx;
  border-radius: 20rpx;
  background: #fff0eb;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.fl-hic .svg-ic {
  width: 38rpx;
  height: 38rpx;
}
.fl-hbody {
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}
.fl-htitle {
  font-size: 29rpx;
  font-weight: 800;
  color: var(--ink);
}
.fl-hsub {
  font-size: 23rpx;
  color: var(--ink3);
}
.fl-chat {
  margin-top: 22rpx;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}
.fl-bub {
  max-width: 82%;
  padding: 20rpx 24rpx;
  border-radius: 22rpx;
  font-size: 27rpx;
  line-height: 1.55;
}
.fl-bub.ai {
  background: #f6f3ee;
  color: var(--ink);
  align-self: flex-start;
}
.fl-bub.me {
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
  align-self: flex-end;
}
.fl-askbun {
  margin-top: 20rpx;
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
}
.fl-ask {
  font-size: 24rpx;
  padding: 14rpx 22rpx;
  border-radius: 30rpx;
  border: 2rpx solid #ffd6cc;
  color: #e8755a;
  background: #fff8f5;
}
.ask-hover {
  background: #ffe7df;
}
.fl-warn {
  margin-top: 20rpx;
  display: flex;
  gap: 12rpx;
  background: #fff8f0;
  border-radius: 16rpx;
  padding: 18rpx 20rpx;
}
.fl-warn .svg-ic {
  width: 32rpx;
  height: 32rpx;
  flex-shrink: 0;
}
.warn-txt {
  font-size: 23rpx;
  color: #5c5c6d;
  line-height: 1.5;
}
.fl-segs {
  display: flex;
  margin-top: 24rpx;
}
.fl-seg {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}
.seg-no {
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
.fl-seg.done .seg-no {
  background: #ff8c69;
  color: #fff;
}
.seg-txt {
  font-size: 21rpx;
  color: var(--ink3);
}
.fl-composer {
  flex-shrink: 0;
  background: #fff;
  border-top: 2rpx solid #f4f1ec;
  padding: 16rpx 24rpx calc(14rpx + env(safe-area-inset-bottom));
}
.fl-typerow {
  display: flex;
  gap: 14rpx;
}
.fl-type {
  flex: 1;
  height: 78rpx;
  background: #f6f3ee;
  border-radius: 39rpx;
  padding: 0 26rpx;
  font-size: 26rpx;
}
.fl-send {
  width: 100rpx;
  height: 78rpx;
  border-radius: 39rpx;
  background: #ff8c69;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26rpx;
}
.send-hover {
  opacity: 0.8;
}
.fl-modes {
  margin-top: 12rpx;
}
.fl-mode {
  height: 80rpx;
  border-radius: 40rpx;
  border: 2rpx solid var(--border);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 27rpx;
  color: var(--ink2);
}
.fl-mode.main.rec {
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
}
</style>
