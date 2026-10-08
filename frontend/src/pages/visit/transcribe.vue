<template>
  <view class="fl-screen">
    <view class="tx-nav">
      <view class="tx-back" hover-class="tap-dim" @click="back">‹</view>
      <text class="tx-brand">陪诊中</text>
      <view class="tx-recbadge"><view class="tx-recdot"></view><text>转写中</text></view>
    </view>

    <scroll-view class="tx-scroll" scroll-y>
      <!-- 家人在场感 -->
      <view class="tx-presence">
        <view class="tx-pr-l">
          <view class="tx-pr-av">敏</view>
          <view class="tx-pr-info">
            <view class="tx-pr-name"><view class="tx-pr-dot"></view>女儿小敏在线陪着</view>
            <view class="tx-pr-sub">已陪伴 0 分钟 · 她看到的是转写文字，听不到诊室声音</view>
          </view>
        </view>
        <view class="tx-pr-btn" hover-class="tap-dim" @click="showWhisper = true">悄悄递话</view>
      </view>

      <!-- 我的主诉 -->
      <view class="tx-chiefcard">
        <view class="tx-cc-title">📋 我的主诉</view>
        <view class="tx-ccrow"><text class="b">血压</text>近期 150 左右，早上偏高，有点头晕</view>
        <view class="tx-ccrow"><text class="b">血糖</text>饭后偏高，波动比较大</view>
        <view v-if="expandChief">
          <view class="tx-ccrow"><text class="b">用药</text>在吃氨氯地平和二甲双胍，有时候忘吃</view>
          <view class="tx-ccrow"><text class="b">想解决</text>想请医生看看要不要调药、药怎么吃</view>
        </view>
        <view class="tx-cctoggle" hover-class="tap-dim" @click="expandChief = !expandChief">
          <text>{{ expandChief ? '收起' : '展开全部' }}</text>
          <text class="chev" :class="{ up: expandChief }">⌄</text>
        </view>
      </view>

      <!-- 女儿悄悄话（点击"悄悄递话"显示） -->
      <view v-if="showWhisper" class="tx-whisper">
        <view class="tx-wsp-top">📌 女儿小敏悄悄递来一句话（只有您看得见，不会出声）</view>
        <view class="tx-wsp-txt">记得问医生：胃不舒服，二甲双胍能不能换成饭后吃的肠溶片。</view>
      </view>

      <!-- 家人 & 玉兔AI 提醒 -->
      <view class="tx-live-label">家人 & 玉兔AI 提醒 · 按时序</view>

      <view class="tx-ask fam">
        <view class="tx-asktop"><text class="tx-fam-ic">💚</text><text>女儿小敏特别提醒您问</text></view>
        <view class="tx-askp">记得跟张医生说：最近早上血压偏高，还有<text class="b">二甲双胍吃了胃不舒服</text>，能不能换一种。</view>
      </view>

      <view class="tx-ask ai">
        <view class="tx-asktop"><view class="tx-askbun">🐰</view><text>玉兔AI提醒您问 · 问诊</text></view>
        <view class="tx-askp">这次头晕有多久了？除了头晕，有没有<text class="b">胸闷、心慌</text>？最近在家量的血压大概多少？</view>
      </view>

      <view class="tx-disclaim">不录音 · 不保存声音 · 转写文字加密保存 90 天，随时可删</view>

      <view class="tx-endbtn" hover-class="tap-dim" @click="goUnasked">⏹ 结束陪诊 · 玉兔AI帮您整理</view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const showWhisper = ref(false)
const expandChief = ref(false)

function back(): void {
  uni.navigateBack({ delta: 1 })
}

function goUnasked(): void {
  uni.redirectTo({ url: '/pages/visit/unasked' })
}
</script>

<style lang="scss" scoped>
.fl-screen {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.tx-nav {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
}
.tx-back {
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
.tx-brand {
  font-size: 36rpx;
  font-weight: 800;
  color: var(--ink);
}
.tx-recbadge {
  margin-left: auto;
  display: inline-flex;
  align-items: center;
  gap: 10rpx;
  background: #fdecea;
  color: #e53e3e;
  font-size: 25rpx;
  font-weight: 800;
  padding: 12rpx 26rpx;
  border-radius: 34rpx;
}
.tx-recdot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
  background: #e53e3e;
  animation: txPulse 1.3s infinite;
}
@keyframes txPulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.3;
  }
}
.tx-scroll {
  flex: 1;
  min-height: 0;
  padding: 8rpx 32rpx 48rpx;
}
.tx-presence {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
  background: linear-gradient(135deg, #fff4ef, #ffede6);
  border: 3rpx solid #ffd6cc;
  border-radius: 30rpx;
  padding: 22rpx 26rpx;
  margin-bottom: 20rpx;
}
.tx-pr-l {
  display: flex;
  align-items: center;
  gap: 20rpx;
  min-width: 0;
}
.tx-pr-av {
  width: 76rpx;
  height: 76rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #ff9b7a, #f5603d);
  color: #fff;
  font-size: 30rpx;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.tx-pr-name {
  font-size: 27rpx;
  font-weight: 800;
  color: var(--ink);
  display: flex;
  align-items: center;
  gap: 12rpx;
}
.tx-pr-dot {
  width: 16rpx;
  height: 16rpx;
  border-radius: 50%;
  background: #16a34a;
  box-shadow: 0 0 0 6rpx rgba(22, 163, 74, 0.15);
}
.tx-pr-sub {
  font-size: 23rpx;
  color: var(--ink3);
  margin-top: 4rpx;
  line-height: 1.4;
}
.tx-pr-btn {
  position: relative;
  background: #fff;
  color: #e8755a;
  border: 3rpx solid #ffd6cc;
  border-radius: 40rpx;
  padding: 16rpx 26rpx;
  font-size: 25rpx;
  font-weight: 800;
  flex-shrink: 0;
}
.tx-chiefcard {
  background: #fff;
  border-radius: 28rpx;
  padding: 26rpx 30rpx;
  box-shadow: 0 4rpx 14rpx rgba(60, 40, 20, 0.05);
  margin-bottom: 24rpx;
}
.tx-cc-title {
  display: flex;
  align-items: center;
  gap: 14rpx;
  font-size: 28rpx;
  font-weight: 800;
  color: var(--ink);
  margin-bottom: 14rpx;
}
.tx-ccrow {
  display: flex;
  gap: 18rpx;
  font-size: 28rpx;
  color: var(--ink);
  line-height: 1.55;
  margin-top: 14rpx;
}
.tx-ccrow .b {
  color: #e8755a;
  font-weight: 800;
  flex-shrink: 0;
}
.tx-cctoggle {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 18rpx;
  font-size: 26rpx;
  font-weight: 800;
  color: var(--coral, #ff8c69);
}
.chev {
  transition: transform 0.2s;
}
.chev.up {
  transform: rotate(180deg);
}
.tx-whisper {
  background: #fff9f4;
  border: 3rpx dashed var(--coral, #ff8c69);
  border-radius: 30rpx;
  padding: 26rpx 28rpx;
  margin-bottom: 24rpx;
}
.tx-wsp-top {
  font-size: 24rpx;
  font-weight: 800;
  color: #e8755a;
  line-height: 1.5;
}
.tx-wsp-txt {
  font-size: 28rpx;
  line-height: 1.65;
  margin-top: 16rpx;
  color: var(--ink);
}
.tx-live-label {
  display: flex;
  align-items: center;
  gap: 14rpx;
  font-size: 26rpx;
  font-weight: 800;
  color: #e8755a;
  margin: 32rpx 4rpx 20rpx;
}
.tx-ask {
  border-radius: 28rpx;
  padding: 28rpx 30rpx;
  margin-bottom: 24rpx;
}
.tx-ask.fam {
  background: #f1faf4;
  border: 3rpx solid #bfe8d2;
}
.tx-ask.ai {
  background: linear-gradient(135deg, #fff5f0, #ffede6);
  border: 3rpx solid #ffcdb8;
  box-shadow: 0 8rpx 28rpx rgba(245, 96, 61, 0.08);
}
.tx-asktop {
  display: flex;
  align-items: center;
  gap: 14rpx;
  font-size: 26rpx;
  font-weight: 800;
  margin-bottom: 16rpx;
}
.tx-ask.fam .tx-asktop {
  color: #1f8a5b;
}
.tx-ask.ai .tx-asktop {
  color: #e8633f;
}
.tx-fam-ic {
  font-size: 32rpx;
}
.tx-askbun {
  width: 48rpx;
  height: 48rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #ff9b7a, #f5603d);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  font-size: 26rpx;
  box-shadow: 0 4rpx 12rpx rgba(245, 96, 61, 0.35);
}
.tx-askp {
  font-size: 30rpx;
  line-height: 1.6;
  color: var(--ink);
}
.tx-askp .b {
  color: #e8755a;
  font-weight: 800;
}
.tx-disclaim {
  font-size: 23rpx;
  color: var(--ink3);
  text-align: center;
  line-height: 1.6;
  margin: 8rpx auto 24rpx;
}
.tx-endbtn {
  width: 100%;
  background: #fff;
  color: #e53e3e;
  border: 3rpx solid #ffd0cc;
  border-radius: 28rpx;
  padding: 30rpx;
  font-size: 33rpx;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
}
.tap-dim {
  opacity: 0.85;
}
</style>
