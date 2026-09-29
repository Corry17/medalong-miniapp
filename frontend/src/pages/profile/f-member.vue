<script setup lang="ts">
/**
 * 我的套餐（对应源 HTML #me-member-view，标题「我的套餐」）。
 * 当前免费体验版头卡 + 四档 plan-opt（trial/single/quarter/year，
 * 默认选中 single）+ 底部按钮文案随选中档联动 + 到期提醒脚注。
 */
import { computed, ref } from 'vue'

type PlanKey = 'trial' | 'single' | 'quarter' | 'year'

const picked = ref<PlanKey>('single')

const ctaText = computed<Record<PlanKey, string>>(() => ({
  trial: '免费体验',
  single: '立即开通 · ¥19.9/次',
  quarter: '立即开通 · ¥99/季度',
  year: '立即开通 · ¥299/年',
}))

function back() {
  uni.navigateBack({ delta: 1 })
}

function pay() {
  uni.showToast({ title: '演示环境：支付流程暂未接入', icon: 'none' })
}
</script>

<template>
  <view class="page-root">
    <scroll-view scroll-y class="page-scroll">
      <view class="mp-wrap">
        <view class="sub-navbar mp-navbar">
          <button class="sub-back mp-back-btn" @click="back">
            <image src="/static/icons/back-ink.svg" mode="aspectFit" class="mp-back-ic" />
          </button>
          <text class="sub-title mp-brand">我的套餐</text>
        </view>

        <!-- 当前套餐 -->
        <view class="mp-current">
          <view class="mp-current-h">
            <text class="mp-current-name">当前：免费体验版</text>
            <text class="mp-current-badge">含 1 次完整就诊协同</text>
          </view>
          <view class="mp-current-desc">就诊卡 · 30 分钟转写 · 家属协同 · 摘要及待办</view>
        </view>

        <!-- 四档 -->
        <view class="mp-plans-card">
          <view class="mp-plans-h">升级会员，家人就医全程有人帮</view>

          <view class="plan-opt" :class="{ on: picked === 'trial' }" @click="picked = 'trial'">
            <view class="plan-body">
              <view class="plan-name">首次体验</view>
              <view class="plan-desc">就诊卡 · 30 分钟转写<text class="br"></text>家属协同 · 摘要及待办</view>
            </view>
            <text class="plan-price">¥0<text class="plan-price-unit"> · 免费 1 次</text></text>
          </view>

          <view class="plan-opt" :class="{ on: picked === 'single' }" @click="picked = 'single'">
            <view class="plan-body">
              <view class="plan-name">单次就诊协同包</view>
              <view class="plan-desc">1 次就诊 · 60 分钟转写<text class="br"></text>当场摘要 + 后续任务管理</view>
            </view>
            <text class="plan-price">¥19.9<text class="plan-price-unit">/次</text></text>
          </view>

          <view class="plan-opt" :class="{ on: picked === 'quarter' }" @click="picked = 'quarter'">
            <view class="plan-body">
              <view class="plan-name">家庭季度套餐</view>
              <view class="plan-desc">6 次协同 · 共 360 分钟<text class="br"></text>最多 2 位患者 · 3 位协同家属</view>
            </view>
            <text class="plan-price">¥99<text class="plan-price-unit">/季度</text></text>
          </view>

          <view class="plan-opt" :class="{ on: picked === 'year' }" @click="picked = 'year'">
            <view class="plan-body">
              <view class="plan-name">家庭年度套餐</view>
              <view class="plan-desc">24 次协同 · 共 1440 分钟<text class="br"></text>最多 2 位患者 · 5 位协同家属</view>
            </view>
            <text class="plan-price">¥299<text class="plan-price-unit">/年</text></text>
          </view>
        </view>

        <button class="mp-cta" @click="pay">{{ ctaText[picked] }}</button>
        <view class="mp-foot">到期前 3 天提醒，不自动扣费 · 可随时取消</view>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
.mp-wrap {
  padding: 16rpx 26rpx 12rpx;
}

.mp-navbar {
  padding: 4rpx 4rpx 16rpx;
}

.mp-back-btn {
  width: 72rpx;
  height: 72rpx;
  border-radius: 22rpx;
}

.mp-back-ic {
  width: 42rpx;
  height: 42rpx;
}

.mp-brand {
  font-size: 36rpx;
}

.mp-current {
  background: linear-gradient(135deg, #fff3ed, #ffe8de);
  border-radius: 24rpx;
  padding: 30rpx 32rpx;
  margin-bottom: 20rpx;
}

.mp-current-h {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.mp-current-name {
  font-size: 32rpx;
  font-weight: 800;
  color: #1a1410;
}

.mp-current-badge {
  background: #ff8c69;
  color: #fff;
  padding: 6rpx 18rpx;
  border-radius: 18rpx;
  font-size: 20rpx;
  font-weight: 700;
}

.mp-current-desc {
  font-size: 24rpx;
  color: #6b625b;
  margin-top: 14rpx;
  line-height: 1.6;
}

.mp-plans-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 30rpx 32rpx;
  margin-bottom: 20rpx;
}

.mp-plans-h {
  font-size: 26rpx;
  font-weight: 800;
  color: #1a1410;
  margin-bottom: 22rpx;
}

.plan-opt {
  display: flex;
  align-items: center;
  gap: 20rpx;
  border: 3rpx solid #e6ded4;
  border-radius: 20rpx;
  padding: 22rpx 24rpx;
  margin-top: 18rpx;
}

.plan-opt.on {
  border: 4rpx solid #ff8c69;
  background: #ffede8;
}

.plan-body {
  flex: 1;
  min-width: 0;
}

.plan-name {
  font-size: 26rpx;
  font-weight: 700;
  color: #1a1410;
}

.plan-desc {
  font-size: 22rpx;
  color: #6b625b;
  margin-top: 4rpx;
  line-height: 1.55;
}

.br {
  display: block;
}

.plan-price {
  font-size: 32rpx;
  font-weight: 800;
  color: #ff8c69;
  flex-shrink: 0;
}

.plan-price-unit {
  font-size: 20rpx;
  color: #a79e97;
  font-weight: 600;
}

.mp-cta {
  width: 100%;
  background: #ff8c69;
  color: #fff;
  border: none;
  border-radius: 26rpx;
  padding: 26rpx;
  font-size: 28rpx;
  font-weight: 700;
}

.mp-cta::after {
  border: none;
}

.mp-foot {
  text-align: center;
  padding: 20rpx 40rpx 28rpx;
  color: #a79e97;
  font-size: 20rpx;
}
</style>
