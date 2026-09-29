<script setup lang="ts">
/**
 * 就诊摘要（对应源 HTML #summary-view，标题「就诊摘要」）。
 * 科室头卡 / 医嘱大白话 / 用药安排（氨氯地平 已设提醒 · 硝苯地平 停用）/ 下次复诊
 * / 转发给家人 · 查看全部提醒 / AI 整理免责脚注。
 */
function back() {
  uni.navigateBack({ delta: 1 })
}

function goReminds() {
  uni.navigateTo({ url: '/pages/summary/reminds' })
}
</script>

<template>
  <view class="page-root">
    <scroll-view scroll-y class="page-scroll">
      <view class="sum-wrap">
        <view class="sub-navbar sum-navbar">
          <button class="sub-back" @click="back">
            <image src="/static/icons/back-ink.svg" mode="aspectFit" class="sum-back-ic" />
          </button>
          <text class="sub-title sum-brand">就诊摘要</text>
        </view>

        <!-- 科室头卡 -->
        <view class="sum-card sum-head">
          <view class="sum-head-dept">老年医学科</view>
          <view class="sum-head-sub">妈 王秀兰 · 张明主任 · 8月15日 09:30</view>
          <view class="sum-tags">
            <text class="sum-tag sum-tag-coral">高血压2级</text>
            <text class="sum-tag sum-tag-blue">已调整用药</text>
          </view>
        </view>

        <!-- 医嘱大白话 -->
        <view class="sum-card">
          <view class="sum-card-h">
            <image src="/static/icons/question-coral.svg" mode="aspectFit" class="sum-card-ic" />
            <text>医嘱大白话</text>
          </view>
          <view class="sum-say">
            降压药从原来的换成<text class="b">氨氯地平</text>，每天早上吃一次。血压最近控制得还行，先吃一个月看看。如果出现<text class="b">头晕、胸闷、说话不清楚</text>，别等，马上来医院或打 <text class="b">120</text>。
          </view>
        </view>

        <!-- 用药安排 -->
        <view class="sum-card">
          <view class="sum-card-h">
            <image src="/static/icons/edit-amber.svg" mode="aspectFit" class="sum-card-ic" />
            <text>用药安排</text>
          </view>
          <view class="sum-medrow sum-medrow-bd">
            <view class="sum-med-ic sum-med-ic-coral">
              <image src="/static/icons/edit-coral.svg" mode="aspectFit" class="sum-med-inside" />
            </view>
            <view class="sum-med-body">
              <view class="sum-med-name">氨氯地平 5mg</view>
              <view class="sum-med-sub">每天早上 1 次，每次 1 片</view>
            </view>
            <text class="sum-med-badge sum-badge-green">已设提醒</text>
          </view>
          <view class="sum-medrow">
            <view class="sum-med-ic sum-med-ic-gray">
              <image src="/static/icons/x-ink3.svg" mode="aspectFit" class="sum-med-inside" />
            </view>
            <view class="sum-med-body">
              <view class="sum-med-name">硝苯地平</view>
              <view class="sum-med-sub">停用，不要再吃了</view>
            </view>
            <text class="sum-med-badge sum-badge-red">停用</text>
          </view>
        </view>

        <!-- 下次复诊 -->
        <view class="sum-card">
          <view class="sum-card-h">
            <image src="/static/icons/calendar-coral.svg" mode="aspectFit" class="sum-card-ic" />
            <text>下次复诊</text>
          </view>
          <view class="sum-next-date">9月15日 09:30 · 老年医学科</view>
          <view class="sum-next-sub">已同步到家庭日历 · 提前 1 天提醒</view>
        </view>

        <!-- 底部双按钮 -->
        <view class="sum-actions">
          <button class="sum-btn sum-btn-plain">转发给家人</button>
          <button class="sum-btn sum-btn-coral" @click="goReminds">查看全部提醒</button>
        </view>
        <view class="sum-foot">摘要由 AI 根据诊中记录整理，仅供参考，不做诊断</view>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
.sum-wrap {
  padding: 8rpx 26rpx 12rpx;
}

.sum-navbar {
  padding: 4rpx 4rpx 16rpx;
}

.sum-back-ic {
  width: 42rpx;
  height: 42rpx;
}

.sum-brand {
  font-size: 36rpx;
}

.sum-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 30rpx 32rpx;
  margin-bottom: 20rpx;
}

.sum-head {
  padding: 30rpx 32rpx;
}

.sum-head-dept {
  font-size: 34rpx;
  font-weight: 800;
  color: #1a1410;
}

.sum-head-sub {
  font-size: 24rpx;
  color: #6b625b;
  margin-top: 8rpx;
}

.sum-tags {
  display: flex;
  gap: 12rpx;
  margin-top: 20rpx;
}

.sum-tag {
  padding: 6rpx 18rpx;
  border-radius: 18rpx;
  font-size: 20rpx;
  font-weight: 700;
}

.sum-tag-coral {
  background: #ffede8;
  color: #ff8c69;
}

.sum-tag-blue {
  background: #ebf5ff;
  color: #3b82f6;
}

.sum-card-h {
  display: flex;
  align-items: center;
  gap: 14rpx;
  font-size: 26rpx;
  font-weight: 800;
  color: #1a1410;
  margin-bottom: 18rpx;
}

.sum-card-ic {
  width: 34rpx;
  height: 34rpx;
}

.sum-say {
  font-size: 26rpx;
  color: #1a1410;
  line-height: 1.7;

  .b {
    font-weight: bold;
  }
}

.sum-medrow {
  display: flex;
  gap: 20rpx;
  align-items: flex-start;
  padding: 18rpx 0;
}

.sum-medrow-bd {
  border-bottom: 2rpx solid #f0e9e2;
}

.sum-medrow:last-child {
  padding-bottom: 4rpx;
}

.sum-med-ic {
  width: 68rpx;
  height: 68rpx;
  border-radius: 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.sum-med-ic-coral {
  background: #ffede8;
}

.sum-med-ic-gray {
  background: #f2efea;
}

.sum-med-inside {
  width: 34rpx;
  height: 34rpx;
}

.sum-med-body {
  flex: 1;
  min-width: 0;
}

.sum-med-name {
  font-size: 26rpx;
  font-weight: 700;
  color: #1a1410;
}

.sum-med-sub {
  font-size: 22rpx;
  color: #6b625b;
  margin-top: 4rpx;
}

.sum-med-badge {
  padding: 6rpx 16rpx;
  border-radius: 16rpx;
  font-size: 20rpx;
  font-weight: 700;
}

.sum-badge-green {
  background: #e8f8f1;
  color: #22a06b;
}

.sum-badge-red {
  background: #fee2e2;
  color: #ef4444;
}

.sum-next-date {
  font-size: 28rpx;
  font-weight: 700;
  color: #1a1410;
}

.sum-next-sub {
  font-size: 22rpx;
  color: #6b625b;
  margin-top: 6rpx;
}

.sum-actions {
  display: flex;
  gap: 18rpx;
  margin-bottom: 28rpx;
}

.sum-btn {
  flex: 1;
  border-radius: 26rpx;
  padding: 24rpx 20rpx;
  font-size: 26rpx;
  font-weight: 700;
  line-height: 1.2;
}

.sum-btn::after {
  border: none;
}

.sum-btn-plain {
  background: #fff;
  border: 3rpx solid #e6ded4;
  color: #5e5760;
}

.sum-btn-coral {
  background: #ff8c69;
  color: #fff;
}

.sum-foot {
  text-align: center;
  padding: 12rpx 40rpx 32rpx;
  color: #a79e97;
  font-size: 22rpx;
  line-height: 1.5;
}
</style>
