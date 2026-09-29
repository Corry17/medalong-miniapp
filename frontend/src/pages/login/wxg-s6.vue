<template>
  <view class="wxg-screen s6">
    <view class="wxg-nav">
      <view class="nback" hover-class="back-hover" @click="backS3">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="nt">加入成功</text>
      <view class="nav-placeholder"></view>
    </view>
    <scroll-view class="wxg-body" scroll-y>
      <view class="wxg-success">
        <view class="wxg-checkring">
          <SvgIcon :name="4" color="#fff" />
        </view>
        <view class="suc-h1">已加入「李家健康」</view>
        <view class="wxg-sucsub">家人马上就能看到你的健康动态啦</view>
        <view class="wxg-familychip">
          <view class="chip-logo">
            <SvgIcon :name="7" color="#FF8C69" />
          </view>
          <text class="chip-name">李小明</text>
          <text class="chip-role">家庭管理员</text>
        </view>
        <view class="wxg-countdown"><text class="cd-num">{{ count }}</text> 秒后自动进入首页</view>
        <view class="wxg-sucbtn" hover-class="suc-hover" @click="goNow">立即进入</view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, onUnmounted } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'

const count = ref<number>(3)
let timer: ReturnType<typeof setInterval> | null = setInterval(() => {
  count.value -= 1
  if (count.value <= 0) {
    if (timer) clearInterval(timer)
    timer = null
    goNow()
  }
}, 1000)

function backS3(): void {
  uni.redirectTo({ url: '/pages/login/wxg-s3' })
}

function goNow(): void {
  if (timer) {
    clearInterval(timer)
    timer = null
  }
  uni.reLaunch({ url: '/pages/home/index' })
}

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style lang="scss" scoped>
.s6 {
  background: #f6f7f9;
}
.wxg-nav {
  flex-shrink: 0;
  height: 92rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24rpx;
}
.nback {
  width: 64rpx;
  height: 64rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.nback .svg-ic {
  width: 40rpx;
  height: 40rpx;
}
.back-hover {
  opacity: 0.6;
}
.nt {
  font-size: 32rpx;
  font-weight: 700;
  color: #1a1a2e;
}
.nav-placeholder {
  width: 64rpx;
}
.wxg-body {
  flex: 1;
  min-height: 0;
}
.wxg-success {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 70rpx 40rpx 60rpx;
}
.wxg-checkring {
  width: 130rpx;
  height: 130rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #10b981, #0e9f6e);
  display: flex;
  align-items: center;
  justify-content: center;
}
.wxg-checkring .svg-ic {
  width: 70rpx;
  height: 70rpx;
}
.suc-h1 {
  margin-top: 28rpx;
  font-size: 38rpx;
  font-weight: 800;
  color: #1a1a2e;
}
.wxg-sucsub {
  margin-top: 12rpx;
  font-size: 26rpx;
  color: #9a9aab;
}
.wxg-familychip {
  margin-top: 40rpx;
  width: 100%;
  display: flex;
  align-items: center;
  gap: 18rpx;
  background: #fff;
  border-radius: 22rpx;
  padding: 24rpx 26rpx;
}
.chip-logo {
  width: 72rpx;
  height: 72rpx;
  border-radius: 20rpx;
  background: #fff0eb;
  display: flex;
  align-items: center;
  justify-content: center;
}
.chip-logo .svg-ic {
  width: 40rpx;
  height: 40rpx;
}
.chip-name {
  font-size: 28rpx;
  font-weight: 800;
  color: #1a1a2e;
}
.chip-role {
  margin-left: auto;
  font-size: 23rpx;
  color: #9a9aab;
}
.wxg-countdown {
  margin-top: 44rpx;
  font-size: 25rpx;
  color: #9a9aab;
}
.cd-num {
  color: #ff8c69;
  font-weight: 800;
}
.wxg-sucbtn {
  margin-top: 26rpx;
  width: 100%;
  height: 92rpx;
  border-radius: 46rpx;
  background: #fff;
  border: 2rpx solid #ffe0d6;
  color: #ff8c69;
  font-size: 29rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}
.suc-hover {
  opacity: 0.8;
}
</style>
