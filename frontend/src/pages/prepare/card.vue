<template>
  <view class="fl-screen">
    <view class="fl-nav">
      <view class="fl-back" hover-class="tap-dim" @click="exitFlow">‹</view>
      <text class="fl-brand">就诊卡</text>
      <view class="fl-nav-act" hover-class="tap-dim" @click="share">分享</view>
    </view>

    <scroll-view class="fl-scroll" scroll-y>
      <view class="fl-card">
        <view class="fl-sc-title"><SvgIconF name="icons/calendar-coral.svg" :size="11" /><text>就诊卡 · 出示给医生</text></view>

        <view class="fl-scr">
          <view class="fl-sclab">就诊原因</view>
          <view class="fl-scval">高血压 + 糖尿病复诊，血压控制不太好，想请医生评估要不要调药</view>
        </view>

        <view class="fl-scr">
          <view class="fl-sclab">症状记录</view>
          <view class="fl-scval">近两周头晕、晨起血压偏高（约 150）；降压药漏服过几次，二甲双胍吃了胃不舒服。</view>
        </view>

        <view class="fl-scr">
          <view class="fl-sclab">关键指标</view>
          <view class="fl-metrics">
            <view class="fl-metric">
              <text class="mv-ic">❤️</text>
              <view class="fl-mv">150/90</view>
              <view class="fl-ml">晨起血压</view>
            </view>
            <view class="fl-metric">
              <text class="mv-ic">💧</text>
              <view class="fl-mv">偏高</view>
              <view class="fl-ml">餐后血糖</view>
            </view>
            <view class="fl-metric">
              <text class="mv-ic">📈</text>
              <view class="fl-mv">72</view>
              <view class="fl-ml">心率</view>
            </view>
          </view>
        </view>

        <view class="fl-scr">
          <view class="fl-sclab">既往史</view>
          <view class="fl-scval">高血压 8 年，2 型糖尿病 5 年，无心脑血管事件史。</view>
        </view>

        <view class="fl-scr">
          <view class="fl-sclab">当前用药</view>
          <view class="fl-scval fl-med">
            <view><text class="b">氨氯地平</text> 10mg · 每日 1 次</view>
            <view><text class="b">二甲双胍</text> 500mg · 每日 2 次</view>
          </view>
        </view>

        <view class="fl-scr">
          <view class="fl-sclab">想问医生的问题</view>
          <view class="fl-scval fl-q">
            <view>① 要不要换药或加量</view>
            <view>② 漏服的药怎么办</view>
            <view>③ 吃饭上注意什么</view>
          </view>
        </view>

        <view class="fl-scr">
          <view class="fl-famnote">女儿小敏：最近早上忘吃药 3 次，睡眠变差、情绪有点低，想请医生一起看看。</view>
        </view>
      </view>

      <view class="fl-note-box">ℹ 本卡由玉兔AI根据对话整理，仅供就诊参考，不构成诊断或用药建议。</view>

      <view class="vs-btns">
        <view class="fl-btn g" hover-class="tap-dim" @click="exitFlow">返回伴诊</view>
        <view class="fl-btn p" hover-class="tap-dim" @click="goVisit">去开始就诊</view>
      </view>

      <view class="fl-note">把手机递给医生看就行 · 大字版</view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import SvgIconF from '@/components/SvgIconF.vue'

function exitFlow(): void {
  uni.reLaunch({ url: '/pages/visit/list' })
}

function share(): void {
  uni.showToast({ title: '已生成就诊卡图片，可微信发给女儿或出示给医生', icon: 'none' })
}

function goVisit(): void {
  uni.navigateTo({ url: '/pages/visit/visit' })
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
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
}
.fl-back {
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
.fl-brand {
  font-size: 36rpx;
  font-weight: 800;
  color: var(--ink);
}
.fl-nav-act {
  margin-left: auto;
  color: var(--coral, #ff8c69);
  font-size: 30rpx;
  font-weight: 800;
  display: flex;
  align-items: center;
  gap: 10rpx;
  padding: 12rpx;
}
.fl-scroll {
  flex: 1;
  min-height: 0;
  padding: 8rpx 32rpx 68rpx;
}
.fl-card {
  background: #fff;
  border: 4rpx solid #ffd6cc;
  border-radius: 32rpx;
  padding: 30rpx 32rpx;
  box-shadow: 0 4rpx 14rpx rgba(60, 40, 20, 0.05);
  margin-bottom: 24rpx;
}
.fl-sc-title {
  display: flex;
  align-items: center;
  gap: 14rpx;
  font-size: 34rpx;
  font-weight: 900;
  color: var(--ink);
  margin-bottom: 24rpx;
}
.fl-scr {
  padding: 22rpx 0;
  border-top: 2rpx dashed #f0e4de;
}
.fl-scr:first-of-type {
  border-top: none;
  padding-top: 0;
}
.fl-sclab {
  font-size: 26rpx;
  font-weight: 800;
  color: var(--ink3);
  margin-bottom: 10rpx;
}
.fl-scval {
  font-size: 30rpx;
  color: var(--ink);
  line-height: 1.6;
}
.fl-metrics {
  display: flex;
  gap: 18rpx;
  margin-top: 8rpx;
}
.fl-metric {
  flex: 1;
  background: #fff;
  border: 2rpx solid #f3e8e2;
  border-radius: 24rpx;
  padding: 22rpx 12rpx;
  text-align: center;
}
.mv-ic {
  font-size: 38rpx;
  display: block;
  margin-bottom: 10rpx;
}
.fl-mv {
  font-size: 36rpx;
  font-weight: 900;
  color: #e8755a;
}
.fl-ml {
  font-size: 22rpx;
  color: var(--ink3);
  margin-top: 4rpx;
}
.fl-med view,
.fl-q view {
  display: flex;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 6rpx;
  background: #fff;
  border-radius: 20rpx;
  padding: 18rpx 24rpx;
  margin-top: 14rpx;
  font-size: 29rpx;
  line-height: 1.5;
}
.fl-med .b {
  color: #e8755a;
  font-weight: 800;
}
.fl-famnote {
  background: #eaf7ef;
  border-radius: 24rpx;
  padding: 22rpx 26rpx;
  font-size: 27rpx;
  color: #1f6b46;
  line-height: 1.6;
}
.fl-note-box {
  text-align: left;
  background: #f8f9fa;
  border-radius: 24rpx;
  padding: 22rpx 28rpx;
  font-size: 25rpx;
  color: var(--ink3);
  line-height: 1.7;
}
.vs-btns {
  display: flex;
  gap: 20rpx;
  margin-top: 24rpx;
}
.fl-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16rpx;
  border-radius: 28rpx;
  padding: 30rpx;
  font-size: 33rpx;
  font-weight: 800;
  flex: 1;
}
.fl-btn.p {
  background: var(--coral, #ff8c69);
  color: #fff;
  box-shadow: 0 16rpx 40rpx rgba(255, 140, 105, 0.32);
}
.fl-btn.g {
  background: #f2efea;
  color: var(--ink2);
}
.fl-note {
  font-size: 25rpx;
  color: var(--ink3);
  line-height: 1.7;
  text-align: center;
  margin-top: 20rpx;
}
.tap-dim {
  opacity: 0.85;
}
</style>
