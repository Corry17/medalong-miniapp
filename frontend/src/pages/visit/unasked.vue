<template>
  <view class="fl-screen">
    <view class="fl-nav">
      <view class="fl-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="fl-brand">查漏补缺</text>
      <view class="fl-nav-act" hover-class="act-hover" @click="skip">都问到了 →</view>
    </view>

    <scroll-view class="fl-scroll" scroll-y>
      <view class="fl-card">
        <view class="fl-hline">
          <view class="fl-hic"><SvgIcon :name="20" color="#FF8C69" /></view>
          <view class="fl-hbody">
            <text class="fl-htitle">这些事刚才都问到了吗？</text>
            <text class="fl-hsub">漏了也没关系，现在补还来得及</text>
          </view>
        </view>

        <view class="fl-endlist">
          <view v-for="(item, i) in list" :key="i" class="fl-confrow">
            <view class="confirm" :class="item.ans === 'yes' ? 'yes' : item.ans === 'no' ? 'no' : ''">
              <text class="confirm-txt">{{ item.ans === 'yes' ? '✓ 问到了' : item.ans === 'no' ? '漏了' : '待确认' }}</text>
            </view>
            <text class="confrow-name">{{ item.name }}</text>
            <view class="conf-actions">
              <view class="conf-act" :class="{ on: item.ans === 'yes' }" hover-class="act-hover" @click="setAns(i, 'yes')">问到了</view>
              <view class="conf-act" :class="{ on: item.ans === 'no' }" hover-class="act-hover" @click="setAns(i, 'no')">漏了</view>
            </view>
          </view>
        </view>

        <view class="fl-note">漏掉的问题可以现在回去问，也可以让我在摘要里标出来，复诊时再确认。</view>
      </view>
    </scroll-view>

    <view class="fl-recbar">
      <view class="fl-btn p" hover-class="btn-hover" @click="goGen">生成大白话摘要 →</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'

interface Item {
  name: string
  ans: 'yes' | 'no' | ''
}

const list = ref<Item[]>([
  { name: '药怎么吃、什么时候吃，说清了吗', ans: '' },
  { name: '哪些检查要做、什么时候拿结果，说了吗', ans: '' },
  { name: '下次什么时候复诊，定了吗', ans: '' },
  { name: '什么情况要马上回来 / 去急诊，交代了吗', ans: '' }
])

function setAns(i: number, ans: 'yes' | 'no'): void {
  list.value[i].ans = ans
}
function back(): void {
  uni.redirectTo({ url: '/pages/visit/transcribe' })
}
function skip(): void {
  goGen()
}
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
.fl-nav {
  flex-shrink: 0;
  height: 92rpx;
  display: flex;
  align-items: center;
  padding: 0 24rpx;
  gap: 18rpx;
}
.fl-back {
  width: 60rpx;
  height: 60rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.fl-back .svg-ic {
  width: 38rpx;
  height: 38rpx;
}
.back-hover {
  opacity: 0.6;
}
.fl-brand {
  font-size: 30rpx;
  font-weight: 800;
  color: var(--ink);
}
.fl-nav-act {
  margin-left: auto;
  font-size: 26rpx;
  color: #ff8c69;
}
.act-hover {
  opacity: 0.6;
}
.fl-scroll {
  flex: 1;
  min-height: 0;
}
.fl-card {
  margin: 8rpx 28rpx 24rpx;
  background: #fff;
  border-radius: 26rpx;
  padding: 26rpx;
}
.fl-hline {
  display: flex;
  gap: 16rpx;
}
.fl-hic {
  width: 68rpx;
  height: 68rpx;
  border-radius: 20rpx;
  background: #fff0eb;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.fl-hic .svg-ic {
  width: 38rpx;
  height: 38rpx;
}
.fl-hbody {
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}
.fl-htitle {
  font-size: 29rpx;
  font-weight: 800;
  color: var(--ink);
}
.fl-hsub {
  font-size: 23rpx;
  color: var(--ink3);
}
.fl-endlist {
  margin-top: 22rpx;
}
.fl-confrow {
  padding: 20rpx 0;
  border-bottom: 2rpx solid #f6f3ee;
}
.confirm {
  display: inline-flex;
  border-radius: 20rpx;
  padding: 6rpx 18rpx;
  background: #f4f1ec;
  margin-bottom: 10rpx;
}
.confirm.yes {
  background: #e7f8f1;
}
.confirm.yes .confirm-txt {
  color: #0e9f6e;
}
.confirm.no {
  background: #fff0eb;
}
.confirm.no .confirm-txt {
  color: #e8755a;
}
.confirm-txt {
  font-size: 22rpx;
  color: var(--ink3);
}
.confrow-name {
  display: block;
  font-size: 27rpx;
  color: var(--ink);
  line-height: 1.5;
  margin-bottom: 12rpx;
}
.conf-actions {
  display: flex;
  gap: 14rpx;
}
.conf-act {
  font-size: 24rpx;
  padding: 10rpx 24rpx;
  border-radius: 26rpx;
  border: 2rpx solid #e3e0d9;
  color: var(--ink2);
}
.conf-act.on {
  border-color: #ff8c69;
  color: #ff8c69;
  background: #fff8f5;
}
.fl-note {
  margin-top: 18rpx;
  font-size: 23rpx;
  color: var(--ink3);
  line-height: 1.5;
}
.fl-recbar {
  flex-shrink: 0;
  padding: 14rpx 28rpx calc(20rpx + env(safe-area-inset-bottom));
  background: #fff;
  border-top: 2rpx solid #f4f1ec;
}
.fl-btn {
  height: 92rpx;
  border-radius: 46rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 29rpx;
  font-weight: 700;
}
.fl-btn.p {
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
}
.btn-hover {
  opacity: 0.85;
}
</style>
