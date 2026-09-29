<template>
  <view class="fl-screen">
    <view class="fl-nav">
      <view class="fl-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="fl-brand">实时转写</text>
      <view class="fl-online">
        <text class="online-dot"></text><text class="online-txt">同步中</text>
      </view>
    </view>

    <scroll-view class="fl-scroll" scroll-y scroll-with-animation :scroll-into-view="scrollAnchor">
      <view class="fl-card">
        <view class="fl-metrics">
          <view class="fl-med"><text class="med-label">科室</text><text class="med-val">{{ dept }}</text></view>
          <view class="fl-q">
            <text class="med-label">家人</text>
            <view class="fam-chip">
              <SvgIcon :name="7" color="#FF8C69" />
              <text>在场</text>
            </view>
          </view>
        </view>

        <view class="fl-msg" v-for="(m, i) in msgs" :key="i" :id="'m' + i">
          <text class="fl-who" :class="m.who">{{ m.who === 'doc' ? '医生' : m.who === 'me' ? '我' : '家人' }}</text>
          <view class="fl-tbub" :class="m.who">{{ m.text }}</view>
        </view>

        <view v-if="pending" class="fl-pending">正在听…</view>
      </view>
    </scroll-view>

    <view class="fl-recbar">
      <view class="fl-optgrid">
        <view class="fl-opt" :class="{ picked: picked === 'ask' }" hover-class="opt-hover" @click="pick('ask')">没听清，问大白话</view>
        <view class="fl-opt" :class="{ picked: picked === 'end' }" hover-class="opt-hover" @click="pick('end')">结束就诊</view>
      </view>
      <view class="fl-btn p" hover-class="btn-hover" @click="goUnasked">看完后帮我查漏 →</view>
    </view>

    <!-- 紧急情况 -->
    <view v-if="emergency" class="fl-em">
      <view class="fl-em-card">
        <text class="em-b">需要紧急帮助吗？</text>
        <text class="em-span">如出现危急情况，请立即拨打急救电话</text>
        <view class="fl-btn red" @click="call120">拨打 120</view>
        <view class="fl-skip" @click="emergency = false">我没事</view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, nextTick } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import SvgIcon from '@/components/SvgIcon.vue'

interface Msg {
  who: 'doc' | 'me' | 'fam'
  text: string
}

const dept = ref('老年医学科')
const msgs = ref<Msg[]>([
  { who: 'doc', text: '您这次主要是哪里不舒服？' },
  { who: 'me', text: '晚上心慌、睡不着，有两个星期了；走路快了胸口有点闷。' },
  { who: 'doc', text: '血压平时控制得怎么样？药都按时吃吗？' },
  { who: 'me', text: '药一直在吃，就是最近睡得差，有时候忘。' },
  { who: 'fam', text: '（家人）妈，你上周有两天漏了，我看到提醒了。' },
  { who: 'doc', text: '我先把降压药调整一下，今天开个化验单，结果出来再看。' }
])
const pending = ref(false)
const picked = ref<string>('')
const scrollAnchor = ref('')
const emergency = ref(false)

onLoad(() => {
  nextTick(() => {
    scrollAnchor.value = 'm' + (msgs.value.length - 1)
  })
})

function pick(v: string): void {
  picked.value = v
  if (v === 'end') {
    goUnasked()
  }
}
function back(): void {
  uni.redirectTo({ url: '/pages/visit/presence' })
}
function goUnasked(): void {
  uni.redirectTo({ url: '/pages/visit/unasked' })
}
function call120(): void {
  uni.makePhoneCall({ phoneNumber: '120' })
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
  background: #ff4d4f;
}
.online-txt {
  font-size: 22rpx;
  color: #ff4d4f;
}
.fl-scroll {
  flex: 1;
  min-height: 0;
}
.fl-card {
  margin: 8rpx 28rpx 24rpx;
}
.fl-metrics {
  display: flex;
  background: #fff;
  border-radius: 22rpx;
  padding: 20rpx 24rpx;
  margin-bottom: 16rpx;
}
.fl-med {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}
.fl-q {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}
.med-label {
  font-size: 22rpx;
  color: var(--ink3);
}
.med-val {
  font-size: 27rpx;
  font-weight: 700;
  color: var(--ink);
}
.fam-chip {
  display: flex;
  align-items: center;
  gap: 8rpx;
  font-size: 25rpx;
  color: var(--ink2);
}
.fam-chip .svg-ic {
  width: 30rpx;
  height: 30rpx;
}
.fl-msg {
  display: flex;
  align-items: flex-start;
  gap: 14rpx;
  margin-bottom: 18rpx;
}
.fl-who {
  margin-top: 16rpx;
  font-size: 21rpx;
  width: 64rpx;
  text-align: center;
  flex-shrink: 0;
}
.fl-who.doc {
  color: #5c5c6d;
}
.fl-who.me {
  color: #ff8c69;
}
.fl-who.fam {
  color: #10b981;
}
.fl-tbub {
  max-width: 76%;
  padding: 20rpx 24rpx;
  border-radius: 22rpx;
  font-size: 27rpx;
  line-height: 1.55;
}
.fl-tbub.doc {
  background: #fff;
  color: var(--ink);
}
.fl-tbub.me {
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
}
.fl-tbub.fam {
  background: #e7f8f1;
  color: #0e7c5b;
}
.fl-pending {
  font-size: 24rpx;
  color: var(--ink3);
  padding: 10rpx 6rpx;
}
.fl-recbar {
  flex-shrink: 0;
  background: #fff;
  border-top: 2rpx solid #f4f1ec;
  padding: 16rpx 28rpx calc(20rpx + env(safe-area-inset-bottom));
}
.fl-optgrid {
  display: flex;
  gap: 16rpx;
  margin-bottom: 14rpx;
}
.fl-opt {
  flex: 1;
  height: 76rpx;
  border-radius: 38rpx;
  border: 2rpx solid var(--border);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 25rpx;
  color: var(--ink2);
}
.fl-opt.picked {
  background: #fff0eb;
  border-color: #ff8c69;
  color: #e8755a;
}
.opt-hover {
  opacity: 0.8;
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
.fl-btn.p {
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
}
.btn-hover {
  opacity: 0.85;
}
.fl-em {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 400;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48rpx;
}
.fl-em-card {
  background: #fff;
  border-radius: 28rpx;
  padding: 34rpx 32rpx 28rpx;
  width: 100%;
  display: flex;
  flex-direction: column;
}
.em-b {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
}
.em-span {
  margin: 12rpx 0 22rpx;
  font-size: 25rpx;
  color: var(--ink3);
}
.fl-btn.red {
  background: #ff4d4f;
  color: #fff;
}
.fl-skip {
  margin-top: 16rpx;
  text-align: center;
  font-size: 26rpx;
  color: var(--ink3);
}
</style>
