<template>
  <view class="st-page">
    <view class="st-nav">
      <view class="st-back" hover-class="tap-dim" @click="back">‹</view>
      <text class="st-brand">设置</text>
    </view>

    <scroll-view class="st-scroll" scroll-y>
      <!-- 隐私 -->
      <view class="st-seg">隐私 · 谁能看到我的就诊信息</view>
      <view class="st-card">
        <view
          v-for="(r, ri) in privacyRows"
          :key="ri"
          class="st-row"
          hover-class="row-hover"
          @click="cycleVis(ri)"
        >
          <view class="st-row-l">
            <text class="st-b">{{ r.name }}</text>
            <text class="st-s">{{ r.sub }}</text>
          </view>
          <text class="st-val">{{ r.val }}</text>
        </view>
      </view>

      <!-- 通知提醒 -->
      <view class="st-seg">通知提醒</view>
      <view class="st-card">
        <view v-for="(n, ni) in notices" :key="ni" class="st-row">
          <view class="st-row-l">
            <text class="st-b">{{ n.name }}</text>
            <text class="st-s">{{ n.sub }}</text>
          </view>
          <view class="st-switch" :class="{ on: n.on }" @click="n.on = !n.on"></view>
        </view>
      </view>

      <!-- 账户 -->
      <view class="st-seg">账户</view>
      <view class="st-card">
        <view class="st-row" @click="phoneTip">
          <view class="st-row-l"><text class="st-b">绑定手机</text><text class="st-s">用于登录和家人联系</text></view>
          <text class="st-val">138****6677</text>
        </view>
        <view class="st-row" hover-class="row-hover" @click="logout">
          <view class="st-row-l"><text class="st-b">退出登录</text><text class="st-s">退出后需要重新登录</text></view>
          <text class="st-val gray">›</text>
        </view>
      </view>

      <!-- 关于 -->
      <view class="st-seg">关于</view>
      <view class="st-card">
        <view class="st-row" @click="verTip">
          <view class="st-row-l"><text class="st-b">版本信息</text><text class="st-s">广州 AI+ 软件应用赛演示原型</text></view>
          <text class="st-val">v2.0.0</text>
        </view>
        <view class="st-row" @click="agreeTip">
          <view class="st-row-l"><text class="st-b">用户协议 · 隐私政策</text><text class="st-s">不录音不保存音频 · 文本可删</text></view>
          <text class="st-val gray">›</text>
        </view>
      </view>

      <view class="st-pad"></view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const VIS = ['家人可见', '仅自己']

const privacyRows = ref([
  { name: '就诊卡 · 主诉', sub: '看病原因、症状，进诊室前给医生看', val: '家人可见' },
  { name: '诊室转写文字', sub: '诊中说的话（只有文字，不存录音）', val: '家人可见' },
  { name: '就诊摘要', sub: '看完病的大白话总结', val: '家人可见' }
])

function cycleVis(i: number): void {
  const r = privacyRows.value[i]
  const idx = VIS.indexOf(r.val)
  r.val = VIS[(idx + 1) % VIS.length]
}

const notices = ref([
  { name: '吃药提醒', sub: '到点提醒，没确认会通知家人', on: true },
  { name: '检查 · 复诊提醒', sub: '提前 3 天 / 1 天 / 当天三次', on: true },
  { name: '紧急情况联系家人', sub: '提到危险信号时提醒女儿', on: true }
])

function phoneTip(): void {
  uni.showToast({ title: '已绑定：138****6677', icon: 'none' })
}

function verTip(): void {
  uni.showToast({ title: '玉兔AI伴诊 v2.0.0 · 演示版', icon: 'none' })
}

function agreeTip(): void {
  uni.showToast({ title: '用户协议与隐私政策（演示）', icon: 'none' })
}

function logout(): void {
  uni.showModal({
    title: '退出登录',
    content: '退出后需要重新登录，确定退出吗？',
    success: (r) => {
      if (r.confirm) {
        uni.reLaunch({ url: '/pages/login/wxg-s1' })
      }
    }
  })
}

function back(): void {
  uni.navigateBack({ delta: 1 })
}
</script>

<style lang="scss" scoped>
.st-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.st-nav {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
}
.st-back {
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
.st-brand {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
}
.st-scroll {
  flex: 1;
  min-height: 0;
  padding: 8rpx 32rpx 56rpx;
}
.st-seg {
  font-size: 26rpx;
  font-weight: 800;
  color: var(--ink3);
  margin: 32rpx 8rpx 18rpx;
}
.st-card {
  background: #fff;
  border-radius: 36rpx;
  box-shadow: 0 4rpx 14rpx rgba(60, 40, 20, 0.05);
  overflow: hidden;
}
.st-row {
  display: flex;
  align-items: center;
  gap: 24rpx;
  padding: 30rpx 32rpx;
  border-bottom: 2rpx solid #f6f1ec;
}
.st-row:last-child {
  border-bottom: none;
}
.row-hover {
  background: #faf7f3;
}
.st-row-l {
  flex: 1;
  min-width: 0;
}
.st-b {
  display: block;
  font-size: 31rpx;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.3;
}
.st-s {
  display: block;
  font-size: 25rpx;
  color: var(--ink3);
  margin-top: 6rpx;
  line-height: 1.4;
}
.st-val {
  font-size: 26rpx;
  font-weight: 700;
  color: #e8755a;
  background: var(--coral-bg, #fff0eb);
  border-radius: 18rpx;
  padding: 10rpx 20rpx;
  flex-shrink: 0;
}
.st-val.gray {
  color: var(--ink3);
  background: #f2efea;
}
.st-switch {
  width: 92rpx;
  height: 54rpx;
  border-radius: 40rpx;
  background: #ddd7d0;
  position: relative;
  flex-shrink: 0;
  transition: background 0.2s ease;
}
.st-switch::after {
  content: '';
  position: absolute;
  top: 6rpx;
  left: 6rpx;
  width: 42rpx;
  height: 42rpx;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 2rpx 6rpx rgba(0, 0, 0, 0.2);
  transition: left 0.2s ease;
}
.st-switch.on {
  background: linear-gradient(135deg, #ff9b7a, #f5603d);
}
.st-switch.on::after {
  left: 44rpx;
}
.st-pad {
  height: 40rpx;
}
.tap-dim {
  opacity: 0.85;
}
</style>
