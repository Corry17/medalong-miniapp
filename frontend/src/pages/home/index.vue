<template>
  <view class="yutu-page">
    <scroll-view class="yutu-scroll" scroll-y>
      <view class="yt-bg"></view>
      <view class="yt-wrap">
        <view class="yt-hello">
          <text class="hello-b">{{ greeting }}，{{ user.nick }}</text>
          <text class="hello-span">{{ todayText }} · 我是玉兔，今天陪你</text>
        </view>
        <image class="yt-rabbit" src="/static/rabbit.jpg" mode="aspectFill" />

        <!-- 未开始：点此开始新就诊 -->
        <view v-if="!hasOngoing" class="yt-state yt-cold">
          <text class="yt-cold-span">还没有进行中的就诊</text>
          <view class="mic" @click="startVisit"></view>
          <text class="yt-cold-b">按住说话，开始一次就诊</text>
          <text class="yt-cold-tip">先聊聊「哪里不舒服」，我会帮你整理</text>
        </view>

        <!-- 进行中：继续本次就诊 -->
        <view v-else class="yt-main is-cont">
          <view class="cont-top">
            <view class="cont-dot"></view>
            <text class="cont-stage">{{ ongoingText }}</text>
          </view>
          <text class="cont-h1">{{ contVisit ? contVisit.dept : '' }} · 就诊进行中</text>
          <text class="cont-sub">{{ contVisit ? contVisit.date + ' · ' + contVisit.doctor : '' }}</text>
          <view class="yt-cta" hover-class="cta-hover" @click="continueFlow">继续本次就诊 →</view>
          <text class="cont-foot">已整理主诉{{ contVisit && contVisit.chief ? ' ✓' : '' }}，进去可继续与家人同步</text>
        </view>

        <view class="yt-actions">
          <text class="yt-act" :class="{ disabled: !hasOngoing }" hover-class="act-hover" @click="endVisit">结束本次就诊</text>
          <text class="yt-act" hover-class="act-hover" @click="loadDemo">看看示例</text>
        </view>
      </view>
    </scroll-view>

    <!-- 底部输入栏：未开始时语音开始，进行中可继续输入 -->
    <view class="hm-input">
      <view v-if="!hasOngoing" class="hm-voice" :class="{ rec: recording }" @touchstart.stop.prevent="voiceDown" @touchend.stop.prevent="voiceUp">
        按住 说话
      </view>
      <view v-else class="hm-typer">
        <input v-model="inputText" class="hm-bar" placeholder="和玉兔说说现在的情况…" confirm-type="send" @confirm="sendText" />
        <view class="hm-send" hover-class="send-hover" @click="sendText">发送</view>
      </view>
    </view>
    <view class="hm-hint">内容仅用于为你整理就诊信息</view>

    <AppTabBar :active="0" />
    <GlobalToast />
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import AppTabBar from '@/components/AppTabBar.vue'
import GlobalToast from '@/components/GlobalToast.vue'
import { store } from '@/store/patient'
import { toast } from '@/utils/toast'

const inputText = ref('')
const recording = ref(false)

const user = computed(() => store.state.user)
const hasOngoing = computed<boolean>(() => store.ongoingAll().length > 0)
const contVisit = computed(() => store.ongoingAll()[0] ?? null)
const ongoingText = computed<string>(() => {
  const v = contVisit.value
  if (!v) return ''
  if (v.stage === 'pre') return '候诊中'
  if (v.stage === 'intra') return '就诊中'
  return '已结束'
})

const greeting = computed<string>(() => {
  const h = new Date().getHours()
  if (h < 6) return '夜深了'
  if (h < 11) return '早上好'
  if (h < 14) return '中午好'
  if (h < 18) return '下午好'
  return '晚上好'
})

const todayText = computed<string>(() => {
  const d = new Date()
  const week = ['日', '一', '二', '三', '四', '五', '六'][d.getDay()]
  return `${d.getMonth() + 1}月${d.getDate()}日 星期${week}`
})

function startVisit(): void {
  uni.navigateTo({ url: '/pages/prepare/chief' })
}

function continueFlow(): void {
  const v = contVisit.value
  if (!v) return
  store.setCurrent(v.id)
  if (!v.chief) {
    uni.navigateTo({ url: '/pages/prepare/chief' })
  } else if (v.stage === 'pre') {
    uni.navigateTo({ url: '/pages/prepare/card?id=' + v.id })
  } else if (v.stage === 'intra') {
    uni.navigateTo({ url: '/pages/visit/transcribe?id=' + v.id })
  } else {
    uni.navigateTo({ url: '/pages/summary/index?id=' + v.id })
  }
}

function voiceDown(): void {
  recording.value = true
}
function voiceUp(): void {
  if (!recording.value) return
  recording.value = false
  startVisit()
}

function sendText(): void {
  const text = inputText.value.trim()
  if (!text) return
  inputText.value = ''
  startVisit()
  void text
}

function endVisit(): void {
  if (!hasOngoing.value) {
    toast('当前没有进行中的就诊')
    return
  }
  const v = contVisit.value
  if (v) {
    store.finishVisit(v.id)
    toast('本次就诊已结束')
  }
}

function loadDemo(): void {
  store.resetToSeed()
  toast('已载入示例档案，可在「伴诊」查看')
}
</script>

<style lang="scss" scoped>
.yutu-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.yutu-scroll {
  flex: 1;
  min-height: 0;
}
.yt-bg {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 620rpx;
  background: radial-gradient(circle at 20% 0%, #ffe7df 0%, transparent 60%),
    radial-gradient(circle at 90% 10%, #fff2ec 0%, transparent 55%);
  pointer-events: none;
}
.yt-wrap {
  position: relative;
  display: flex;
  flex-direction: column;
  padding: 30rpx 36rpx 60rpx;
}
.yt-hello {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}
.hello-b {
  font-size: 38rpx;
  font-weight: 800;
  color: var(--ink);
}
.hello-span {
  font-size: 25rpx;
  color: var(--ink3);
}
.yt-rabbit {
  align-self: center;
  width: 192rpx;
  height: 192rpx;
  border-radius: 50%;
  margin: 26rpx 0 18rpx;
}
.yt-state {
  display: flex;
  flex-direction: column;
  align-items: center;
}
.yt-cold-span {
  font-size: 26rpx;
  color: var(--ink3);
  margin-bottom: 20rpx;
}
.mic {
  width: 130rpx;
  height: 130rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}
.mic::before {
  content: '';
  width: 36rpx;
  height: 52rpx;
  border-radius: 18rpx;
  background: #fff;
}
.mic::after {
  content: '';
  position: absolute;
  inset: -16rpx;
  border-radius: 50%;
  border: 3rpx solid rgba(255, 140, 105, 0.4);
  animation: pulse 1.8s ease-out infinite;
}
@keyframes pulse {
  0% {
    transform: scale(0.9);
    opacity: 0.9;
  }
  100% {
    transform: scale(1.25);
    opacity: 0;
  }
}
.yt-cold-b {
  margin-top: 28rpx;
  font-size: 30rpx;
  font-weight: 800;
  color: var(--ink);
}
.yt-cold-tip {
  margin-top: 8rpx;
  font-size: 24rpx;
  color: var(--ink3);
}
.yt-main {
  background: linear-gradient(140deg, #ff9a7c, #f56a44);
  border-radius: 28rpx;
  padding: 30rpx 30rpx 28rpx;
  display: flex;
  flex-direction: column;
  color: #fff;
}
.cont-top {
  display: flex;
  align-items: center;
  gap: 12rpx;
}
.cont-dot {
  width: 14rpx;
  height: 14rpx;
  border-radius: 50%;
  background: #fff;
}
.cont-stage {
  font-size: 23rpx;
  opacity: 0.9;
}
.cont-h1 {
  margin-top: 18rpx;
  font-size: 36rpx;
  font-weight: 800;
}
.cont-sub {
  margin-top: 8rpx;
  font-size: 25rpx;
  opacity: 0.92;
}
.yt-main.is-cont .yt-cta {
  margin-top: 26rpx;
  height: 86rpx;
  border-radius: 43rpx;
  background: #fff;
  color: #f56a44;
  font-size: 29rpx;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
}
.cta-hover {
  opacity: 0.85;
}
.cont-foot {
  margin-top: 16rpx;
  font-size: 23rpx;
  opacity: 0.9;
  text-align: center;
}
.yt-actions {
  margin-top: 30rpx;
  display: flex;
  justify-content: center;
  gap: 40rpx;
}
.yt-act {
  font-size: 26rpx;
  color: var(--coral);
}
.yt-act.disabled {
  color: var(--ink3);
}
.act-hover {
  opacity: 0.7;
}
.hm-input {
  flex-shrink: 0;
  padding: 16rpx 24rpx 8rpx;
  background: var(--warm);
}
.hm-voice {
  height: 88rpx;
  border-radius: 44rpx;
  border: 2rpx solid var(--border);
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--ink2);
  font-size: 28rpx;
}
.hm-voice.rec {
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
  animation: hmPulse 1.2s ease-in-out infinite;
}
@keyframes hmPulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(255, 140, 105, 0.4);
  }
  50% {
    box-shadow: 0 0 0 14rpx rgba(255, 140, 105, 0);
  }
}
.hm-typer {
  display: flex;
  align-items: center;
  gap: 16rpx;
}
.hm-bar {
  flex: 1;
  min-width: 0;
  height: 80rpx;
  background: #fff;
  border-radius: 40rpx;
  padding: 0 30rpx;
  font-size: 27rpx;
}
.hm-send {
  flex-shrink: 0;
  white-space: nowrap;
  width: 104rpx;
  height: 80rpx;
  border-radius: 40rpx;
  background: var(--coral);
  color: #fff;
  font-size: 27rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.send-hover {
  opacity: 0.8;
}
.hm-hint {
  flex-shrink: 0;
  text-align: center;
  font-size: 21rpx;
  color: var(--ink3);
  padding-bottom: 10rpx;
}
</style>
