<template>
  <view class="fl-screen">
    <view class="un-nav">
      <view class="un-back" hover-class="tap-dim" @click="back">‹</view>
      <text class="un-brand">结束前确认</text>
    </view>

    <scroll-view class="un-scroll" scroll-y>
      <!-- 就诊信息确认 -->
      <view class="un-endinfo">
        <view class="un-endinfo-t">📋 先确认下本次就诊信息，方便归档</view>
        <view class="un-ei-row">
          <text class="un-ei-k">日期</text>
          <text class="un-ei-v muted">今天</text>
        </view>
        <view class="un-ei-row has-chips">
          <text class="un-ei-k">科室</text>
          <text class="un-ei-v">{{ dept || '未选择' }}</text>
        </view>
        <view class="un-ei-chips">
          <view
            v-for="d in deptOptions"
            :key="d"
            class="un-ei-chip"
            :class="{ on: dept === d }"
            @click="dept = d"
          >{{ d }}</view>
        </view>
        <view class="un-ei-manual">
          <input v-model="manualDept" placeholder="列表里没有？在这里自己输入科室" @confirm="fillDept" />
          <view class="un-ei-btn" @click="fillDept">填入</view>
        </view>
      </view>

      <!-- 未问到的问题提示 -->
      <view class="un-warn">
        <text class="un-warn-ic">⚠️</text>
        <view class="un-warn-tx">
          以下问题这次还没问到医生，结束前可以再进去问一下；不进去也没关系，玉兔AI会放进摘要，
          <text class="b">女儿小敏也会同步收到</text>。
        </view>
      </view>

      <!-- 问题卡 -->
      <view class="un-card">
        <text class="un-tag coral">家属补充</text>
        <view class="un-x">二甲双胍吃了胃不舒服，有没有可以替代的药？</view>
      </view>
      <view class="un-card">
        <text class="un-tag gray">开药节点</text>
        <view class="un-x">新药和降压药会不会冲突？剂量怎么吃？</view>
      </view>
      <view class="un-card">
        <text class="un-tag gray">复诊节点</text>
        <view class="un-x">下次什么时候来？来之前要做什么检查？</view>
      </view>

      <view class="un-btn p" hover-class="tap-dim" @click="goGen">确认结束，生成就诊摘要</view>
      <view class="un-btn g" hover-class="tap-dim" @click="back">回去继续问诊</view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const deptOptions = ['老年医学科', '心内科', '内分泌科', '神经内科']
const dept = ref('')
const manualDept = ref('')

function fillDept(): void {
  const v = manualDept.value.trim()
  if (!v) return
  dept.value = v
  manualDept.value = ''
}

function back(): void {
  uni.navigateBack({ delta: 1 })
}

/** 确认结束 → 生成中 */
function goGen(): void {
  uni.redirectTo({ url: '/pages/summary/generating' })
}
</script>

<style lang="scss" scoped>
.fl-screen {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.un-nav {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
}
.un-back {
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
.un-brand {
  font-size: 36rpx;
  font-weight: 800;
  color: var(--ink);
}
.un-scroll {
  flex: 1;
  min-height: 0;
  padding: 8rpx 32rpx 48rpx;
}
.un-endinfo {
  background: #fff;
  border-radius: 32rpx;
  padding: 30rpx 32rpx;
  box-shadow: 0 4rpx 14rpx rgba(60, 40, 20, 0.05);
  margin-bottom: 28rpx;
}
.un-endinfo-t {
  font-size: 28rpx;
  font-weight: 800;
  color: var(--ink);
  margin-bottom: 22rpx;
  display: flex;
  align-items: center;
  gap: 12rpx;
}
.un-ei-row {
  display: flex;
  align-items: center;
  gap: 18rpx;
  font-size: 28rpx;
  margin-bottom: 22rpx;
}
.un-ei-k {
  width: 88rpx;
  flex-shrink: 0;
  color: var(--ink3);
  font-size: 26rpx;
}
.un-ei-v {
  flex: 1;
  color: var(--ink);
  font-weight: 600;
}
.un-ei-v.muted {
  color: var(--ink3);
  font-weight: 500;
}
.un-ei-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
  margin-bottom: 8rpx;
}
.un-ei-chip {
  font-size: 26rpx;
  padding: 12rpx 26rpx;
  border-radius: 30rpx;
  border: 3rpx solid var(--border, #ffe0d6);
  background: var(--warm);
  color: var(--ink2);
}
.un-ei-chip.on {
  border-color: var(--coral, #ff8c69);
  background: var(--coral-bg, #fff0eb);
  color: #e8755a;
  font-weight: 700;
}
.un-ei-manual {
  display: flex;
  gap: 14rpx;
  margin-top: 18rpx;
}
.un-ei-manual input {
  flex: 1;
  min-width: 0;
  font-size: 26rpx;
  padding: 16rpx 24rpx;
  border-radius: 22rpx;
  border: 3rpx solid var(--border, #ffe0d6);
  background: var(--warm);
  color: var(--ink);
}
.un-ei-btn {
  font-size: 26rpx;
  font-weight: 700;
  padding: 0 32rpx;
  border-radius: 22rpx;
  background: var(--coral, #ff8c69);
  color: #fff;
  display: flex;
  align-items: center;
  flex-shrink: 0;
}
.un-warn {
  background: #fff4e6;
  border: 3rpx solid #ffd9a8;
  border-radius: 28rpx;
  padding: 26rpx 30rpx;
  font-size: 28rpx;
  color: #8a5a1a;
  line-height: 1.6;
  margin-bottom: 28rpx;
  display: flex;
  gap: 20rpx;
}
.un-warn-ic {
  font-size: 36rpx;
  flex-shrink: 0;
}
.un-warn-tx {
  flex: 1;
}
.un-warn-tx .b {
  color: #8a5a1a;
  font-weight: 800;
}
.un-card {
  background: #fff;
  border-radius: 28rpx;
  padding: 26rpx 30rpx;
  margin-bottom: 22rpx;
  box-shadow: 0 4rpx 14rpx rgba(60, 40, 20, 0.05);
}
.un-tag {
  display: inline-block;
  font-size: 22rpx;
  font-weight: 800;
  padding: 6rpx 18rpx;
  border-radius: 12rpx;
}
.un-tag.coral {
  background: var(--coral-bg, #fff0eb);
  color: #e8755a;
}
.un-tag.gray {
  background: #f0ece6;
  color: var(--ink3);
}
.un-x {
  font-size: 30rpx;
  line-height: 1.6;
  margin-top: 18rpx;
  color: var(--ink);
}
.un-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 28rpx;
  padding: 30rpx;
  font-size: 33rpx;
  font-weight: 800;
  margin-top: 12rpx;
}
.un-btn.p {
  background: var(--coral, #ff8c69);
  color: #fff;
  box-shadow: 0 16rpx 40rpx rgba(255, 140, 105, 0.32);
}
.un-btn.g {
  background: #f2efea;
  color: var(--ink2);
  margin-top: 20rpx;
}
.tap-dim {
  opacity: 0.85;
}
</style>
