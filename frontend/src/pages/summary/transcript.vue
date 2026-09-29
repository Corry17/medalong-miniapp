<template>
  <view class="fl-screen">
    <view class="fl-nav">
      <view class="fl-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="fl-brand">转写原文</text>
      <view class="fl-nav-act">
        <text class="live-label">● 已停止</text>
      </view>
    </view>

    <scroll-view class="fl-scroll" scroll-y>
      <view class="fl-card">
        <view class="transcript-h">
          <text class="tr-dept">{{ visit ? visit.dept : '' }}</text>
          <text class="tr-meta">{{ visit ? visit.date + ' · ' + visit.doctor : '' }}</text>
        </view>
        <view class="tr-day">今天 · 门诊3楼</view>

        <view v-for="(m, i) in msgs" :key="i" class="fl-msg">
          <text class="fl-who" :class="m.who">{{ m.who === 'doc' ? '医生' : m.who === 'me' ? '我' : '家人' }}</text>
          <view class="fl-tbub" :class="m.who">{{ m.text }}</view>
        </view>

        <view class="tr-foot">原文仅作为摘要依据，保存于你的健康档案，可随时删除。</view>
      </view>
    </scroll-view>

    <view class="fl-recbar">
      <view class="fl-btn p" hover-class="btn-hover" @click="back">返回摘要</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'

interface Msg {
  who: 'doc' | 'me' | 'fam'
  text: string
}

const visit = computed(() => store.currentVisit.value)

const msgs = computed<Msg[]>(() => [
  { who: 'doc', text: '您这次主要是哪里不舒服？' },
  { who: 'me', text: '晚上心慌、睡不着，有两个星期了；走路快了胸口有点闷。' },
  { who: 'doc', text: '血压平时控制得怎么样？药都按时吃吗？' },
  { who: 'me', text: '药一直在吃，就是最近睡得差，有时候忘。' },
  { who: 'fam', text: '妈，你上周有两天漏了，我看到提醒了。' },
  { who: 'doc', text: '我先把氨氯地平调到 10 毫克，二甲双胍还是饭后吃。' },
  { who: 'doc', text: '今天开个化验单，下月同一天空腹来，查血糖和糖化血红蛋白。' },
  { who: 'me', text: '好，谢谢医生。' }
])

function back(): void {
  uni.redirectTo({ url: '/pages/summary/index' })
}
</script>

<style lang="scss" scoped>
.fl-screen { display: flex; flex-direction: column; height: 100vh; background: var(--warm); }
.fl-nav { flex-shrink: 0; height: 92rpx; display: flex; align-items: center; padding: 0 24rpx; gap: 16rpx; }
.fl-back { width: 60rpx; height: 60rpx; display: flex; align-items: center; justify-content: center; }
.fl-back .svg-ic { width: 38rpx; height: 38rpx; }
.back-hover { opacity: 0.6; }
.fl-brand { font-size: 30rpx; font-weight: 800; color: var(--ink); }
.fl-nav-act { margin-left: auto; }
.live-label { font-size: 23rpx; color: var(--ink3); }
.fl-scroll { flex: 1; min-height: 0; }
.fl-card { margin: 8rpx 28rpx 24rpx; background: #fff; border-radius: 26rpx; padding: 26rpx; }
.transcript-h { }
.tr-dept { font-size: 32rpx; font-weight: 800; color: var(--ink); }
.tr-meta { display: block; margin-top: 8rpx; font-size: 24rpx; color: var(--ink3); }
.tr-day { margin: 16rpx 0; font-size: 23rpx; color: var(--ink3); }
.fl-msg { display: flex; align-items: flex-start; gap: 14rpx; margin-bottom: 18rpx; }
.fl-who { margin-top: 16rpx; font-size: 21rpx; width: 64rpx; text-align: center; flex-shrink: 0; }
.fl-who.doc { color: #5c5c6d; }
.fl-who.me { color: #ff8c69; }
.fl-who.fam { color: #10b981; }
.fl-tbub { max-width: 76%; padding: 20rpx 24rpx; border-radius: 22rpx; font-size: 27rpx; line-height: 1.55; }
.fl-tbub.doc { background: #f6f3ee; color: var(--ink); }
.fl-tbub.me { background: linear-gradient(135deg, #ff8c69, #f56a44); color: #fff; }
.fl-tbub.fam { background: #e7f8f1; color: #0e7c5b; }
.tr-foot { margin-top: 14rpx; font-size: 22rpx; color: var(--ink3); line-height: 1.5; }
.fl-recbar { flex-shrink: 0; background: #fff; border-top: 2rpx solid #f4f1ec; padding: 14rpx 28rpx calc(20rpx + env(safe-area-inset-bottom)); }
.fl-btn { height: 92rpx; border-radius: 46rpx; display: flex; align-items: center; justify-content: center; font-size: 29rpx; font-weight: 700; }
.fl-btn.p { background: linear-gradient(135deg, #ff8c69, #f56a44); color: #fff; }
.btn-hover { opacity: 0.85; }
</style>
