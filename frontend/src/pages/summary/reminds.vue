<script setup lang="ts">
/**
 * 吃药 / 复诊提醒（对应源 HTML #reminds-view）。
 * 今日 3 项：氨氯地平·早上那次（待确认，含 确认已吃/稍后提醒）、
 * 氨氯地平·晚上那次、心内科复诊（明日 09:30）；底部玉兔AI 补提醒说明。
 */
import { ref } from 'vue'

const eaten = ref(false)

function back() {
  uni.navigateBack({ delta: 1 })
}

function confirmEaten() {
  eaten.value = true
}
</script>

<template>
  <view class="page-root">
    <scroll-view scroll-y class="page-scroll">
      <view class="rm-wrap">
        <view class="sub-navbar rm-navbar">
          <button class="sub-back" @click="back">
            <image src="/static/icons/back-ink.svg" mode="aspectFit" class="rm-back-ic" />
          </button>
          <text class="sub-title rm-brand">吃药 / 复诊提醒</text>
        </view>

        <view class="rm-date">今日 · 3 项待确认</view>

        <!-- 早上那次（待确认） -->
        <view class="rm-card rm-card-coral">
          <view class="rm-row">
            <view class="rm-ic rm-ic-coral">
              <image src="/static/icons/edit-coral.svg" mode="aspectFit" class="rm-inside" />
            </view>
            <view class="rm-body">
              <view class="rm-name">氨氯地平 · 早上那次</view>
              <view class="rm-sub">08:00 · 妈 王秀兰 · 待确认吃了没</view>
            </view>
          </view>
          <view v-if="!eaten" class="rm-actions">
            <button class="rm-btn rm-btn-coral" @click="confirmEaten">确认已吃</button>
            <button class="rm-btn rm-btn-plain">稍后提醒</button>
          </view>
          <view v-else class="rm-done">✓ 已确认服用</view>
        </view>

        <!-- 晚上那次 -->
        <view class="rm-card rm-card-coral">
          <view class="rm-row">
            <view class="rm-ic rm-ic-coral">
              <image src="/static/icons/edit-coral.svg" mode="aspectFit" class="rm-inside" />
            </view>
            <view class="rm-body">
              <view class="rm-name">氨氯地平 · 晚上那次</view>
              <view class="rm-sub">20:00 · 妈 王秀兰</view>
            </view>
          </view>
        </view>

        <!-- 心内科复诊 -->
        <view class="rm-card rm-card-amber">
          <view class="rm-row">
            <view class="rm-ic rm-ic-amber">
              <image src="/static/icons/calendar-amber-small.svg" mode="aspectFit" class="rm-inside" />
            </view>
            <view class="rm-body">
              <view class="rm-name">心内科复诊</view>
              <view class="rm-sub">明天 09:30 · 妈 王秀兰 · 已提前 1 天提醒</view>
            </view>
          </view>
        </view>

        <!-- 玉兔AI 说明 -->
        <view class="rm-note">
          <image src="/static/icons/info-coral.svg" mode="aspectFit" class="rm-note-ic" />
          <view class="rm-note-txt">如果家人到点没确认，玉兔AI 会先再提醒一次；连续漏确认会自动通知你和其他家属。</view>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
.rm-wrap {
  padding: 16rpx 26rpx 12rpx;
}

.rm-navbar {
  padding: 4rpx 4rpx 16rpx;
}

.rm-back-ic {
  width: 42rpx;
  height: 42rpx;
}

.rm-brand {
  font-size: 36rpx;
}

.rm-date {
  font-size: 22rpx;
  font-weight: 700;
  color: #9a9aab;
  padding: 4rpx 4rpx 14rpx;
}

.rm-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 26rpx 30rpx;
  margin-bottom: 18rpx;
}

.rm-card-coral {
  border-left: 6rpx solid #ff8c69;
}

.rm-card-amber {
  border-left: 6rpx solid #f59e0b;
}

.rm-row {
  display: flex;
  align-items: center;
  gap: 18rpx;
}

.rm-ic {
  width: 72rpx;
  height: 72rpx;
  border-radius: 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.rm-ic-coral {
  background: #fff0eb;
}

.rm-ic-amber {
  background: #fff3d6;
}

.rm-inside {
  width: 36rpx;
  height: 36rpx;
}

.rm-body {
  flex: 1;
  min-width: 0;
}

.rm-name {
  font-size: 26rpx;
  font-weight: 700;
  color: #1a1a2e;
}

.rm-sub {
  font-size: 22rpx;
  color: #5c5c6d;
  margin-top: 4rpx;
}

.rm-actions {
  display: flex;
  gap: 14rpx;
  margin-top: 20rpx;
}

.rm-btn {
  flex: 1;
  border-radius: 20rpx;
  padding: 18rpx 12rpx;
  font-size: 24rpx;
  font-weight: 700;
  line-height: 1.2;
}

.rm-btn::after {
  border: none;
}

.rm-btn-coral {
  background: #ff8c69;
  color: #fff;
}

.rm-btn-plain {
  background: #fff;
  border: 3rpx solid #e6ded4;
  color: #5e5760;
}

.rm-done {
  margin-top: 20rpx;
  font-size: 24rpx;
  font-weight: 700;
  color: #10b981;
}

.rm-note {
  background: #fff;
  border-radius: 24rpx;
  padding: 24rpx 28rpx;
  margin-top: 24rpx;
  display: flex;
  gap: 18rpx;
  align-items: flex-start;
}

.rm-note-ic {
  width: 34rpx;
  height: 34rpx;
  flex-shrink: 0;
  margin-top: 2rpx;
}

.rm-note-txt {
  font-size: 22rpx;
  color: #5c5c6d;
  line-height: 1.6;
}
</style>
