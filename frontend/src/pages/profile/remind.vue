<template>
  <view class="rm-page">
    <view class="rm-nav">
      <view class="rm-back" hover-class="tap-dim" @click="back">‹</view>
      <text class="rm-brand">我的提醒</text>
    </view>

    <scroll-view class="rm-scroll" scroll-y>
      <!-- 用药提醒 -->
      <view class="rm-seg">💊 用药提醒 · 今天 · 1 项</view>
      <view class="rm-card">
        <view class="rm-row">
          <view class="rm-l">
            <text class="b">氨氯地平 5mg</text>
            <text class="s">每天早上 1 次，饭后吃</text>
            <text class="src">来自 9月6日 老年医学科</text>
          </view>
          <view class="rm-btn green" :class="{ done: done.med }" @click="confirmMed">{{ done.med ? '✓ 已服药' : '已服药' }}</view>
        </view>
      </view>

      <!-- 检查复查 -->
      <view class="rm-seg">📋 检查复查 · 1 项</view>
      <view class="rm-card">
        <view class="rm-row">
          <view class="rm-l">
            <text class="b">复查血糖 · 糖化血红蛋白</text>
            <text class="s">下周一 空腹到门诊 2 楼检验科</text>
            <text class="src">来自 9月6日 老年医学科</text>
          </view>
          <view class="rm-btn blue" :class="{ done: done.check }" @click="confirmCheck">{{ done.check ? '✓ 已知晓' : '已知晓' }}</view>
        </view>
      </view>

      <!-- 复诊提醒 -->
      <view class="rm-seg">📅 复诊提醒 · 1 项</view>
      <view class="rm-card three">
        <view class="rm-l wide">
          <text class="b">老年医学科复诊</text>
          <text class="s">9月15日 09:30 · 张明主任</text>
          <text class="src">来自 9月6日 就诊摘要</text>
        </view>
        <view class="rm-step"><text class="tag">提前 3 天</text><text class="tx">玉兔AI已帮您想好要问的问题</text></view>
        <view class="rm-step"><text class="tag">提前 1 天</text><text class="tx">整理好医保卡、既往病历和正在吃的药</text></view>
        <view class="rm-step"><text class="tag">就诊当天</text><text class="tx">提前 1 小时提醒出发</text></view>
        <view class="rm-btn orange wide" :class="{ done: done.follow }" @click="confirmFollow">
          {{ done.follow ? '✓ 已电话预约门诊' : '已电话预约门诊' }}
        </view>
      </view>

      <view class="rm-note coral">
        <text class="nb">🏥 就医前准备提醒</text>
        复诊前一天，玉兔AI会自动整理好<text class="b">就诊卡、近期血压血糖记录、用药清单</text>，并同步一份给女儿，您人到就行。
      </view>
      <view class="rm-note yellow">
        <text class="nb">漏确认升级规则</text>
        提醒后 24 小时没确认，玉兔AI会把情况告诉<text class="b">女儿小敏</text>；48 小时仍无回应，会标记为「需要关注」并再次提醒家人。
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { reactive } from 'vue'

const done = reactive({ med: false, check: false, follow: false })

function confirmMed(): void {
  if (done.med) return
  done.med = true
  uni.showToast({ title: '已服药，已记录', icon: 'none' })
}
function confirmCheck(): void {
  if (done.check) return
  done.check = true
  uni.showToast({ title: '已知晓，已记录', icon: 'none' })
}
function confirmFollow(): void {
  if (done.follow) return
  done.follow = true
  uni.showToast({ title: '已预约，已记录', icon: 'none' })
}

function back(): void {
  uni.navigateBack({ delta: 1 })
}
</script>

<style lang="scss" scoped>
.rm-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.rm-nav {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
}
.rm-back {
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
.rm-brand {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
}
.rm-scroll {
  flex: 1;
  min-height: 0;
  padding: 8rpx 32rpx 56rpx;
}
.rm-seg {
  font-size: 26rpx;
  font-weight: 800;
  color: var(--ink3);
  margin: 28rpx 8rpx 18rpx;
}
.rm-card {
  background: #fff;
  border-radius: 36rpx;
  box-shadow: 0 4rpx 14rpx rgba(60, 40, 20, 0.05);
  overflow: hidden;
}
.rm-card.three {
  padding: 32rpx;
}
.rm-row {
  display: flex;
  align-items: center;
  gap: 24rpx;
  padding: 30rpx 32rpx;
}
.rm-l {
  flex: 1;
  min-width: 0;
}
.rm-l.wide {
  margin-bottom: 16rpx;
}
.rm-l .b {
  display: block;
  font-size: 30rpx;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.35;
}
.rm-l .s {
  display: block;
  font-size: 25rpx;
  color: var(--ink3);
  margin-top: 6rpx;
  line-height: 1.45;
}
.rm-l .src {
  display: block;
  font-size: 22rpx;
  color: #b0a89c;
  margin-top: 4rpx;
  font-weight: 600;
}
.rm-btn {
  flex-shrink: 0;
  border-radius: 40rpx;
  padding: 18rpx 32rpx;
  font-size: 27rpx;
  font-weight: 800;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
}
.rm-btn.green {
  background: #2e9e66;
}
.rm-btn.blue {
  background: #3e7cc9;
}
.rm-btn.orange {
  background: linear-gradient(135deg, #ff9b7a, #f5603d);
}
.rm-btn.done {
  background: #d9d4cd;
  color: #8a857c;
}
.rm-btn.wide {
  width: 100%;
  margin-top: 12rpx;
  height: 90rpx;
  border-radius: 26rpx;
  box-sizing: border-box;
}
.rm-step {
  display: flex;
  align-items: flex-start;
  gap: 20rpx;
  margin-bottom: 22rpx;
}
.rm-step .tag {
  font-size: 23rpx;
  font-weight: 800;
  color: #e8755a;
  background: var(--coral-bg, #fff0eb);
  border-radius: 14rpx;
  padding: 6rpx 16rpx;
  flex-shrink: 0;
}
.rm-step .tx {
  font-size: 27rpx;
  color: var(--ink2);
  line-height: 1.5;
}
.rm-note {
  border-radius: 30rpx;
  padding: 28rpx 32rpx;
  margin-top: 26rpx;
  font-size: 26rpx;
  line-height: 1.7;
  color: var(--ink2);
}
.rm-note .nb {
  display: block;
  margin-bottom: 10rpx;
  font-size: 28rpx;
  font-weight: 800;
}
.rm-note.coral {
  background: linear-gradient(135deg, #fff3ee, #ffe7de);
  border: 2rpx solid #ffd6cc;
}
.rm-note.coral .nb {
  color: var(--ink);
}
.rm-note.yellow {
  background: #fff8e8;
  border: 2rpx solid #f3e0a8;
  color: #7a5f1e;
}
.rm-note.yellow .nb {
  color: #9a7a22;
}
.rm-note .b {
  font-weight: 800;
}
.tap-dim {
  opacity: 0.85;
}
</style>
