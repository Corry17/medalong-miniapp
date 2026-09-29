<script setup lang="ts">
/**
 * 设置（对应源 HTML #me-settings-view）。
 * 三组：隐私·谁能看到家人的就诊信息（3 行「家人可见」标签）
 * / 通知提醒（吃药提醒、检查·复诊提醒、紧急情况联系家人，三开关默认开）
 * / 关于（版本信息 v2.0.0、用户协议·隐私政策）。
 */
import { reactive } from 'vue'

const sw = reactive({
  medicine: true,
  revisit: true,
  emergency: true,
})

function back() {
  uni.navigateBack({ delta: 1 })
}
</script>

<template>
  <view class="page-root">
    <scroll-view scroll-y class="page-scroll">
      <view class="set-wrap">
        <view class="sub-navbar set-navbar">
          <button class="sub-back set-back-btn" @click="back">
            <image src="/static/icons/back-ink.svg" mode="aspectFit" class="set-back-ic" />
          </button>
          <text class="sub-title set-brand">设置</text>
        </view>

        <!-- 隐私 -->
        <view class="set-group-title">隐私 · 谁能看到家人的就诊信息</view>
        <view class="set-card">
          <view class="set-row">
            <view class="set-body">
              <view class="set-name">就诊卡 · 主诉</view>
              <view class="set-sub">看病原因、症状，进诊室前给医生看</view>
            </view>
            <text class="vis-tag">家人可见</text>
          </view>
          <view class="set-row">
            <view class="set-body">
              <view class="set-name">诊室转写文字</view>
              <view class="set-sub">诊中说的话（只有文字，不存录音）</view>
            </view>
            <text class="vis-tag">家人可见</text>
          </view>
          <view class="set-row set-row-last">
            <view class="set-body">
              <view class="set-name">就诊摘要</view>
              <view class="set-sub">看完病的大白话总结</view>
            </view>
            <text class="vis-tag">家人可见</text>
          </view>
        </view>

        <!-- 通知提醒 -->
        <view class="set-group-title">通知提醒</view>
        <view class="set-card">
          <view class="set-row">
            <view class="set-body">
              <view class="set-name">吃药提醒</view>
              <view class="set-sub">到点提醒，没确认会通知家人</view>
            </view>
            <view class="switch" :class="{ on: sw.medicine }" @click="sw.medicine = !sw.medicine">
              <view class="knob"></view>
            </view>
          </view>
          <view class="set-row">
            <view class="set-body">
              <view class="set-name">检查 · 复诊提醒</view>
              <view class="set-sub">提前 3 天 / 1 天 / 当天三次</view>
            </view>
            <view class="switch" :class="{ on: sw.revisit }" @click="sw.revisit = !sw.revisit">
              <view class="knob"></view>
            </view>
          </view>
          <view class="set-row set-row-last">
            <view class="set-body">
              <view class="set-name">紧急情况联系家人</view>
              <view class="set-sub">提到危险信号时提醒女儿</view>
            </view>
            <view class="switch" :class="{ on: sw.emergency }" @click="sw.emergency = !sw.emergency">
              <view class="knob"></view>
            </view>
          </view>
        </view>

        <!-- 关于 -->
        <view class="set-group-title">关于</view>
        <view class="set-card">
          <view class="set-row">
            <view class="set-body">
              <view class="set-name">版本信息</view>
              <view class="set-sub">广州 AI+ 软件应用赛演示原型</view>
            </view>
            <text class="vis-tag">v2.0.0</text>
          </view>
          <view class="set-row set-row-last">
            <view class="set-body">
              <view class="set-name">用户协议 · 隐私政策</view>
              <view class="set-sub">不录音不保存音频 · 文本可删</view>
            </view>
            <image src="/static/icons/chevron-gray.svg" mode="aspectFit" class="set-chev" />
          </view>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
.set-wrap {
  padding: 16rpx 26rpx 12rpx;
}

.set-navbar {
  padding: 4rpx 0 8rpx;
}

.set-back-btn {
  width: 80rpx;
  height: 80rpx;
  border-radius: 24rpx;
}

.set-back-ic {
  width: 48rpx;
  height: 48rpx;
}

.set-brand {
  font-size: 34rpx;
}

.set-group-title {
  font-size: 24rpx;
  font-weight: 700;
  color: #a79e97;
  padding: 20rpx 4rpx 14rpx;
}

.set-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 8rpx 32rpx;
  margin-bottom: 8rpx;
}

.set-row {
  display: flex;
  align-items: center;
  padding: 24rpx 0;
  border-bottom: 2rpx solid #f0e9e2;
}

.set-row-last {
  border-bottom: none;
}

.set-body {
  flex: 1;
  min-width: 0;
}

.set-name {
  font-size: 28rpx;
  font-weight: 700;
  color: #1a1410;
}

.set-sub {
  font-size: 24rpx;
  color: #6b625b;
  margin-top: 6rpx;
}

.vis-tag {
  background: #e8f8f1;
  color: #22a06b;
  padding: 8rpx 20rpx;
  border-radius: 16rpx;
  font-size: 22rpx;
  font-weight: 600;
  flex-shrink: 0;
  margin-left: 20rpx;
}

.switch {
  width: 88rpx;
  height: 52rpx;
  border-radius: 26rpx;
  background: #d8cfc6;
  position: relative;
  flex-shrink: 0;
  margin-left: 20rpx;
  transition: background 0.2s;
}

.switch.on {
  background: #22a06b;
}

.knob {
  position: absolute;
  top: 4rpx;
  left: 4rpx;
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  background: #fff;
  transition: transform 0.2s;
}

.switch.on .knob {
  transform: translateX(36rpx);
}

.set-chev {
  width: 36rpx;
  height: 36rpx;
  margin-left: 20rpx;
}
</style>
