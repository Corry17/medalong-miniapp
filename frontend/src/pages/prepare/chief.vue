<template>
  <view class="fl-screen">
    <view class="cf-nav">
      <view class="cf-back" hover-class="tap-dim" @click="goHome">‹</view>
      <text class="cf-brand">和玉兔AI聊聊</text>
      <view class="cf-online"><view class="cf-dot"></view><text>在线</text></view>
    </view>

    <scroll-view class="cf-chat" scroll-y :scroll-top="scrollTop" :scroll-with-animation="true">
      <view class="cf-bub ai">
        <view class="cf-lab">玉兔AI</view>
        王阿姨您好，我是玉兔AI。咱们慢慢来，我把您的情况整理成几句话，等会儿直接给医生看，您就不用紧张记不住啦。
      </view>

      <view class="cf-bub fam">
        <view class="cf-lab">女儿小敏（在看）</view>
        妈最近早上忘吃药有 3 次了，晚上也睡不太好，麻烦帮我也记一下。
      </view>

      <view class="cf-bub ai">最近身体哪里不舒服？最想跟医生说什么呀？</view>

      <view v-for="(m, i) in msgs" :key="i" class="cf-bub me">{{ m }}</view>

      <view class="cf-disclaim">玉兔AI只帮您整理，不做诊断 · 说的话加密保存，随时可删</view>
    </scroll-view>

    <view class="cf-composer">
      <view v-if="typing" class="cf-typerow">
        <input
          v-model="text"
          placeholder="也可以直接打字告诉玉兔AI…"
          confirm-type="send"
          @confirm="send"
        />
        <view class="cf-sendbtn" hover-class="tap-dim" @click="send">➤</view>
      </view>
      <view class="cf-modes">
        <view
          class="cf-mode main"
          :class="{ rec: recording }"
          @touchstart.stop.prevent="down"
          @touchend.stop.prevent="up"
          @touchcancel.stop.prevent="up"
        >
          🎤 按住说话
        </view>
        <view class="cf-mode" hover-class="tap-dim" @click="typing = !typing">⌨ 打字</view>
        <view class="cf-mode" hover-class="tap-dim" @click="handwrite">✍ 手写</view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { toast } from '@/utils/toast'

const text = ref('')
const msgs = ref<string[]>([])
const recording = ref(false)
const typing = ref(false)
const scrollTop = ref(0)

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
  scrollTop.value += 9999
}

function down(): void {
  recording.value = true
}
function up(): void {
  if (!recording.value) return
  recording.value = false
  msgs.value.push('（语音）刚才说的这些先记下来，等会儿帮我整理给医生')
  scrollTop.value += 9999
}
function handwrite(): void {
  toast('手写输入演示：可在真实版本接入画板')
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
.cf-nav {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
  background: var(--warm);
}
.cf-back {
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
.cf-brand {
  font-size: 36rpx;
  font-weight: 800;
  color: var(--ink);
}
.cf-online {
  display: inline-flex;
  align-items: center;
  gap: 10rpx;
  font-size: 24rpx;
  color: var(--ink3);
  font-weight: 600;
  margin-left: 4rpx;
}
.cf-dot {
  width: 14rpx;
  height: 14rpx;
  border-radius: 50%;
  background: #10b981;
}
.cf-chat {
  flex: 1;
  min-height: 0;
  padding: 12rpx 28rpx 24rpx;
}
.cf-bub {
  max-width: 84%;
  padding: 24rpx 28rpx;
  font-size: 31rpx;
  line-height: 1.55;
  border-radius: 32rpx;
  margin-bottom: 26rpx;
}
.cf-bub.ai {
  background: #fff;
  color: var(--ink);
  border-bottom-left-radius: 10rpx;
  box-shadow: 0 4rpx 12rpx rgba(60, 40, 20, 0.06);
  margin-right: auto;
}
.cf-bub.fam {
  background: #eaf7ef;
  color: #1f6b46;
  border-bottom-left-radius: 10rpx;
  margin-right: auto;
  font-size: 28rpx;
}
.cf-bub.me {
  background: var(--coral, #ff8c69);
  color: #fff;
  border-bottom-right-radius: 10rpx;
  margin-left: auto;
  text-align: left;
}
.cf-lab {
  font-size: 24rpx;
  font-weight: 800;
  margin-bottom: 8rpx;
  opacity: 0.75;
}
.cf-disclaim {
  font-size: 23rpx;
  color: var(--ink3);
  text-align: center;
  line-height: 1.6;
  margin: 8rpx auto 0;
}
.cf-composer {
  flex-shrink: 0;
  background: #fff;
  border-top: 2rpx solid #f0ece8;
  padding: 20rpx 24rpx calc(env(safe-area-inset-bottom) + 20rpx);
}
.cf-typerow {
  display: flex;
  gap: 16rpx;
  margin-bottom: 18rpx;
}
.cf-typerow input {
  flex: 1;
  border: 3rpx solid var(--border, #ffe0d6);
  border-radius: 44rpx;
  padding: 22rpx 32rpx;
  font-size: 30rpx;
  background: var(--warm);
}
.cf-sendbtn {
  width: 84rpx;
  height: 84rpx;
  border-radius: 50%;
  background: var(--coral, #ff8c69);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 34rpx;
  flex-shrink: 0;
}
.cf-modes {
  display: flex;
  gap: 18rpx;
}
.cf-mode {
  flex: 1;
  border-radius: 24rpx;
  padding: 22rpx 8rpx;
  font-size: 27rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
  background: #f5f0eb;
  color: var(--ink2);
}
.cf-mode.main {
  background: var(--coral, #ff8c69);
  color: #fff;
}
.cf-mode.main.rec {
  animation: recPulse 1.2s ease-in-out infinite;
}
@keyframes recPulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(255, 140, 105, 0.4);
  }
  50% {
    box-shadow: 0 0 0 14rpx rgba(255, 140, 105, 0);
  }
}
.tap-dim {
  opacity: 0.8;
}
</style>
