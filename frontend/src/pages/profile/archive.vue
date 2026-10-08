<template>
  <view class="ar-page">
    <view class="ar-nav">
      <view class="ar-back" hover-class="tap-dim" @click="back">‹</view>
      <text class="ar-brand">就诊摘要</text>
    </view>

    <scroll-view class="ar-scroll" scroll-y>
      <view class="arh">
        <text class="arh-b">9月6日 · 老年医学科复诊</text>
        <text class="arh-s">张明主任 · 爸妈家 · 已生成摘要</text>
        <text class="arh-fam">🔒 只同步给「爸妈家」· 女儿小敏已收到</text>
      </view>

      <view class="ar-sec">大白话摘要</view>
      <view v-for="(l, i) in lines" :key="i" class="ar-li">
        <view class="ar-ic">{{ icons[i % 3] }}</view>
        <text class="ar-p">{{ l }}</text>
      </view>

      <view class="ar-sec">看完之后</view>
      <view class="ar-note">
        <text class="nb">📌 玉兔AI已经帮您记下</text>
        复诊时间、要复查的项目和吃药的变化，到点会提前提醒您，也会同步一份给女儿。
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
const icons = ['✓', '✎', '🔔']

const lines = [
  '这次复诊主要看血压、血糖控制情况。医生认为指标偏高主要是用药不太规律，需要调整。',
  '降压药更换为氨氯地平 10mg，每天早上一次长期吃，不能自己停；二甲双胍 500mg 跟着早晚饭吃。',
  '下个月同一天回老年医学科复诊，复查血糖和糖化血红蛋白。玉兔AI已建好提醒，会提前通知您和小敏。'
]

function back(): void {
  uni.navigateBack({ delta: 1 })
}
</script>

<style lang="scss" scoped>
.ar-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.ar-nav {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
}
.ar-back {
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
.ar-brand {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
}
.ar-scroll {
  flex: 1;
  min-height: 0;
  padding: 8rpx 32rpx 56rpx;
}
.arh {
  background: linear-gradient(135deg, #fff6f2, #ffede6);
  border-radius: 36rpx;
  padding: 34rpx 36rpx;
  margin-bottom: 28rpx;
}
.arh-b {
  display: block;
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
  margin-bottom: 14rpx;
}
.arh-s {
  display: block;
  font-size: 26rpx;
  color: var(--ink2);
  line-height: 1.6;
}
.arh-fam {
  display: inline-block;
  margin-top: 20rpx;
  font-size: 24rpx;
  color: #2e8a5c;
  background: #e7f8ef;
  border-radius: 18rpx;
  padding: 12rpx 22rpx;
}
.ar-sec {
  font-size: 27rpx;
  font-weight: 800;
  color: #e8755a;
  margin: 32rpx 8rpx 18rpx;
}
.ar-li {
  display: flex;
  gap: 22rpx;
  background: #fff;
  border-radius: 28rpx;
  padding: 28rpx 30rpx;
  margin-bottom: 18rpx;
  box-shadow: 0 4rpx 14rpx rgba(60, 40, 20, 0.05);
}
.ar-ic {
  width: 60rpx;
  height: 60rpx;
  border-radius: 18rpx;
  background: var(--coral-bg, #ffede8);
  color: #e8755a;
  font-size: 30rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.ar-p {
  flex: 1;
  font-size: 29rpx;
  line-height: 1.62;
  color: var(--ink);
}
.ar-note {
  background: linear-gradient(135deg, #fff3ee, #ffe7de);
  border: 2rpx solid #ffd6cc;
  border-radius: 30rpx;
  padding: 28rpx 32rpx;
  font-size: 26rpx;
  line-height: 1.7;
  color: var(--ink2);
}
.ar-note .nb {
  display: block;
  margin-bottom: 10rpx;
  font-size: 28rpx;
  font-weight: 800;
  color: var(--ink);
}
.tap-dim {
  opacity: 0.85;
}
</style>
