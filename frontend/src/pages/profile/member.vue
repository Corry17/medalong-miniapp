<template>
  <view class="mb-page">
    <view class="mb-nav">
      <view class="mb-back" hover-class="tap-dim" @click="back">‹</view>
      <text class="mb-brand">会员中心</text>
    </view>

    <scroll-view class="mb-scroll" scroll-y>
      <!-- 会员 hero -->
      <view class="mb-hero">
        <view class="mb-crown">👑</view>
        <view class="mb-title">玉兔AI安心会员</view>
        <view class="mb-sub">为一家人配的陪诊安心包：看得懂、记得住、有人一起管</view>
        <view class="mb-chip"><view class="dot"></view>当前：免费体验版 · 含 1 次完整就诊协同</view>
      </view>

      <!-- 套餐 -->
      <view class="mb-pcat">选择套餐</view>
      <view
        v-for="p in plans"
        :key="p.key"
        class="plan"
        :class="{ on: selPlan === p.key }"
        @click="selectPlan(p.key)"
      >
        <view class="plan-head">
          <view class="plan-name-row">
            <text class="plan-name">{{ p.name }}</text>
            <text v-if="p.tag" class="plan-tag">{{ p.tag }}</text>
          </view>
          <view class="plan-radio"></view>
        </view>
        <view class="plan-price"><text class="b">{{ p.price }}</text><text class="per">{{ p.per }}</text></view>
        <view class="plan-lines">
          <view v-for="(l, li) in p.lines" :key="li" class="plan-line"><text class="ck">✓</text><text>{{ l }}</text></view>
        </view>
        <view class="plan-foot">{{ p.foot }}</view>
      </view>

      <!-- 权益 -->
      <view class="mb-benefit">
        <view class="bf-title">会员都包含什么</view>
        <view class="bf-grid">
          <view v-for="b in benefits" :key="b.name" class="bf-item">
            <text class="bf-ic">{{ b.ic }}</text>
            <text class="bf-name">{{ b.name }}</text>
          </view>
        </view>
      </view>

      <!-- 常见问题 -->
      <view class="mb-faq">
        <view class="faq-title">常见问题</view>
        <view v-for="(f, fi) in faqs" :key="fi" class="faq-item" :class="{ open: f.open }" @click="toggleFaq(fi)">
          <view class="faq-q"><text>{{ f.q }}</text><text class="faq-a">›</text></view>
          <view class="faq-body">{{ f.a }}</view>
        </view>
      </view>

      <view class="mb-safe">演示版本，不会产生真实支付</view>
      <view class="mb-pad"></view>
    </scroll-view>

    <!-- 底部购买条 -->
    <view class="paybar">
      <view class="pay-price"><text class="b">{{ current.price }}</text><text class="per"> {{ current.per }}</text></view>
      <view class="pay-btn" hover-class="tap-dim" @click="pay">立即开通</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'

interface Plan {
  key: string
  name: string
  tag: string
  price: string
  per: string
  lines: string[]
  foot: string
}

const plans = ref<Plan[]>([
  { key: 'single', name: '单次就诊协同包', tag: '', price: '¥19.9', per: '/ 次', lines: ['1 次就诊全程协同', '60 分钟诊室转写', '当场摘要 + 后续任务管理'], foot: '适合偶尔就诊的家庭' },
  { key: 'quarter', name: '家庭季度套餐', tag: '', price: '¥99', per: '/ 季度', lines: ['6 次协同 · 共 360 分钟', '最多 2 位患者', '3 位协同家属'], foot: '适合近期连续复诊的家庭' },
  { key: 'year', name: '家庭年度套餐', tag: '最划算', price: '¥299', per: '/ 年', lines: ['24 次协同 · 共 1440 分钟', '最多 2 位患者', '5 位协同家属'], foot: '适合长期定期复诊的家庭' }
])

const selPlan = ref('single')
const current = computed(() => plans.value.find((p) => p.key === selPlan.value) || plans.value[0])

function selectPlan(key: string): void {
  selPlan.value = key
}

function pay(): void {
  uni.showToast({ title: '演示版本，不会产生真实支付', icon: 'none' })
}

const benefits = [
  { ic: '👥', name: '家人同步' },
  { ic: '🩺', name: '全程陪诊' },
  { ic: '📁', name: '就诊档案' },
  { ic: '💬', name: '大白话摘要' },
  { ic: '🔔', name: '吃药复诊提醒' },
  { ic: '⚡', name: '新功能优先' }
]

const faqs = ref([
  { q: '首次免费体验包含什么？', a: '新注册家庭可免费获得 1 次完整就诊协同：就诊卡、30 分钟诊室转写、家属协同、摘要及待办。用完不会自动扣费，需要更多次再购买对应套餐即可。', open: false },
  { q: '家人也要买会员吗？', a: '不用。一位会员开通后，套餐内的家人（子女、配偶等）绑定家庭即可免费同步查看，他们端不需要再付费。', open: false },
  { q: '协同次数用完了怎么办？', a: '套餐内的协同次数用完后，查看已有档案、接收提醒不受影响；临时再看一次可购买单次就诊协同包，也可以随时升级到季度或年度套餐。', open: false }
])

function toggleFaq(i: number): void {
  faqs.value[i].open = !faqs.value[i].open
}

function back(): void {
  uni.navigateBack({ delta: 1 })
}
</script>

<style lang="scss" scoped>
.mb-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.mb-nav {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
}
.mb-back {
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
.mb-brand {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
}
.mb-scroll {
  flex: 1;
  min-height: 0;
  padding: 8rpx 32rpx 0;
}
.mb-hero {
  background: linear-gradient(145deg, #3a2a38 0%, #4d3340 42%, #8a4a36 100%);
  border-radius: 44rpx;
  padding: 52rpx 40rpx 44rpx;
  color: #fff;
  text-align: center;
  box-shadow: 0 20rpx 52rpx rgba(120, 60, 40, 0.28);
}
.mb-crown {
  width: 108rpx;
  height: 108rpx;
  margin: 0 auto 24rpx;
  border-radius: 34rpx;
  background: linear-gradient(135deg, #ffb199, #ff8c69);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 52rpx;
  box-shadow: 0 12rpx 32rpx rgba(255, 140, 105, 0.42);
}
.mb-title {
  font-size: 42rpx;
  font-weight: 800;
}
.mb-sub {
  font-size: 25rpx;
  opacity: 0.78;
  margin-top: 14rpx;
  line-height: 1.6;
}
.mb-chip {
  display: inline-flex;
  align-items: center;
  gap: 12rpx;
  margin-top: 28rpx;
  background: rgba(255, 255, 255, 0.14);
  border: 2rpx solid rgba(255, 255, 255, 0.22);
  border-radius: 40rpx;
  padding: 12rpx 28rpx;
  font-size: 24rpx;
  font-weight: 600;
}
.mb-chip .dot {
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
  background: #ff8c69;
}
.mb-pcat {
  font-size: 26rpx;
  font-weight: 800;
  color: var(--ink3);
  margin: 40rpx 8rpx 22rpx;
}
.plan {
  background: #fff;
  border: 3rpx solid #efe9e2;
  border-radius: 36rpx;
  padding: 30rpx 32rpx 26rpx;
  margin-bottom: 22rpx;
  box-shadow: 0 4rpx 20rpx rgba(60, 40, 20, 0.03);
}
.plan.on {
  border-color: #ff8c69;
  background: linear-gradient(135deg, #fff7f3, #fff1ea);
  box-shadow: 0 16rpx 44rpx rgba(255, 140, 105, 0.16);
}
.plan-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 8rpx;
}
.plan-name-row {
  display: flex;
  align-items: center;
  gap: 14rpx;
}
.plan-name {
  font-size: 33rpx;
  font-weight: 800;
  color: var(--ink);
}
.plan.on .plan-name {
  color: #e8633f;
}
.plan-tag {
  font-size: 21rpx;
  font-weight: 700;
  color: #fff;
  background: linear-gradient(135deg, #ff9b7a, #f5603d);
  border-radius: 12rpx;
  padding: 4rpx 14rpx;
}
.plan-radio {
  width: 42rpx;
  height: 42rpx;
  border-radius: 50%;
  border: 4rpx solid #d9d2c9;
  flex-shrink: 0;
  margin-top: 6rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.plan.on .plan-radio {
  border-color: #ff8c69;
  background: #ff8c69;
}
.plan.on .plan-radio::after {
  content: '';
  width: 16rpx;
  height: 10rpx;
  border-left: 4rpx solid #fff;
  border-bottom: 4rpx solid #fff;
  transform: rotate(-45deg) translateY(-2rpx);
}
.plan-price {
  display: flex;
  align-items: baseline;
  font-size: 28rpx;
  color: var(--ink2);
}
.plan-price .b {
  font-size: 48rpx;
  color: var(--ink);
  font-weight: 800;
  margin-right: 4rpx;
}
.plan-price .per {
  color: var(--ink3);
  font-size: 24rpx;
  margin-left: 12rpx;
}
.plan-lines {
  margin: 18rpx 0 4rpx;
  padding: 20rpx 24rpx;
  background: #fbf8f4;
  border-radius: 24rpx;
}
.plan.on .plan-lines {
  background: rgba(255, 255, 255, 0.75);
}
.plan-line {
  display: flex;
  align-items: flex-start;
  gap: 14rpx;
  font-size: 25rpx;
  color: var(--ink2);
  line-height: 1.5;
  margin-bottom: 10rpx;
}
.plan-line:last-child {
  margin-bottom: 0;
}
.plan-line .ck {
  color: #2e9e66;
  font-weight: 800;
  flex-shrink: 0;
}
.plan-foot {
  font-size: 23rpx;
  color: var(--ink3);
  margin-top: 16rpx;
  line-height: 1.5;
}
.mb-benefit {
  margin-top: 36rpx;
}
.bf-title {
  font-size: 26rpx;
  font-weight: 800;
  color: var(--ink3);
  margin: 0 8rpx 22rpx;
}
.bf-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 18rpx;
}
.bf-item {
  width: calc((100% - 36rpx) / 3);
  box-sizing: border-box;
  background: #fff;
  border: 3rpx solid #f0ebe5;
  border-radius: 30rpx;
  padding: 28rpx 12rpx;
  text-align: center;
}
.bf-ic {
  font-size: 56rpx;
  display: block;
  margin-bottom: 14rpx;
}
.bf-name {
  font-size: 23rpx;
  font-weight: 600;
  color: var(--ink2);
  line-height: 1.3;
}
.mb-faq {
  margin-top: 44rpx;
}
.faq-title {
  font-size: 26rpx;
  font-weight: 800;
  color: var(--ink3);
  margin: 0 8rpx 22rpx;
}
.faq-item {
  background: #fff;
  border: 3rpx solid #f0ebe5;
  border-radius: 28rpx;
  margin-bottom: 18rpx;
  overflow: hidden;
}
.faq-q {
  padding: 28rpx 30rpx;
  font-size: 28rpx;
  font-weight: 700;
  color: var(--ink);
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20rpx;
}
.faq-a {
  color: var(--ink3);
  transition: transform 0.2s ease;
  font-size: 34rpx;
  font-weight: 300;
}
.faq-item.open .faq-a {
  transform: rotate(90deg);
  color: var(--coral, #ff8c69);
}
.faq-body {
  max-height: 0;
  overflow: hidden;
  transition: max-height 0.28s ease;
  padding: 0 30rpx;
  font-size: 25rpx;
  color: var(--ink2);
  line-height: 1.7;
}
.faq-item.open .faq-body {
  max-height: 400rpx;
  padding: 0 30rpx 30rpx;
}
.mb-safe {
  text-align: center;
  font-size: 22rpx;
  color: var(--ink3);
  margin: 36rpx 0 8rpx;
}
.mb-pad {
  height: 160rpx;
}
.paybar {
  flex-shrink: 0;
  background: #fff;
  border-top: 2rpx solid #f0ebe5;
  padding: 22rpx 32rpx calc(env(safe-area-inset-bottom) + 22rpx);
  display: flex;
  align-items: center;
  gap: 26rpx;
  box-shadow: 0 -12rpx 40rpx rgba(60, 40, 20, 0.06);
}
.pay-price {
  flex-shrink: 0;
  font-size: 24rpx;
  color: var(--ink3);
}
.pay-price .b {
  font-size: 48rpx;
  color: #e8633f;
  font-weight: 800;
}
.pay-btn {
  flex: 1;
  height: 100rpx;
  border-radius: 50rpx;
  background: linear-gradient(135deg, #ff9b7a, #f5603d);
  color: #fff;
  font-size: 34rpx;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 14rpx 36rpx rgba(245, 96, 61, 0.32);
}
.tap-dim {
  opacity: 0.85;
}
</style>
