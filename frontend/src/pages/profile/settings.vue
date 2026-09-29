<template>
  <view class="me2-sub-page">
    <view class="me2-sub-nav">
      <view class="me2-sub-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="me2-sub-title">设置</text>
      <view class="nav-placeholder"></view>
    </view>

    <scroll-view class="me2-sub-scroll" scroll-y>
      <text class="me2-seg-label">提醒</text>
      <view class="me2-card">
        <view class="me2-row">
          <text class="row-name">用药提醒</text>
          <view class="me2-switch" :class="{ on: sw.med }" hover-class="sw-hover" @click="sw.med = !sw.med"><view class="knob"></view></view>
        </view>
        <view class="me2-row">
          <text class="row-name">复诊提醒</text>
          <view class="me2-switch on" :class="{ on: sw.follow }" hover-class="sw-hover" @click="sw.follow = !sw.follow"><view class="knob"></view></view>
        </view>
      </view>

      <text class="me2-seg-label">隐私</text>
      <view class="me2-card">
        <view class="me2-row">
          <text class="row-name">健康档案加密存储</text>
          <text class="me2-val">已开启</text>
        </view>
        <view class="me2-row">
          <text class="row-name">授权管理</text>
          <SvgIcon :name="11" color="#c9c9d4" />
        </view>
      </view>

      <view class="me2-danger" hover-class="danger-hover" @click="logout">退出登录</view>
    </scroll-view>
    <GlobalToast />
  </view>
</template>

<script setup lang="ts">
import GlobalToast from '@/components/GlobalToast.vue'
import { reactive } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'
import { toast } from '@/utils/toast'

const sw = reactive({ med: true, follow: true })

function back(): void {
  uni.navigateBack({ fail: () => uni.reLaunch({ url: '/pages/profile/index' }) })
}
function logout(): void {
  store.setLoggedIn(false)
  toast('已退出登录')
  uni.reLaunch({ url: '/pages/login/wxg-s1' })
}
</script>

<style lang="scss" scoped>
.me2-sub-page { display: flex; flex-direction: column; height: 100vh; background: var(--warm); }
.me2-sub-nav { flex-shrink: 0; height: 92rpx; display: flex; align-items: center; justify-content: space-between; padding: 0 24rpx; }
.me2-sub-back { width: 64rpx; height: 64rpx; display: flex; align-items: center; justify-content: center; }
.me2-sub-back .svg-ic { width: 38rpx; height: 38rpx; }
.back-hover { opacity: 0.6; }
.me2-sub-title { font-size: 31rpx; font-weight: 800; color: var(--ink); }
.nav-placeholder { width: 64rpx; }
.me2-sub-scroll { flex: 1; min-height: 0; padding-bottom: 40rpx; }
.me2-seg-label { display: block; margin: 22rpx 32rpx 10rpx; font-size: 24rpx; font-weight: 800; color: var(--ink2); }
.me2-card { background: #fff; border-radius: 22rpx; margin: 0 32rpx; padding: 0 26rpx; }
.me2-row { display: flex; align-items: center; justify-content: space-between; padding: 26rpx 0; border-bottom: 2rpx solid #f6f3ee; }
.me2-row:last-child { border-bottom: none; }
.row-name { font-size: 27rpx; color: var(--ink); }
.me2-val { font-size: 26rpx; color: var(--ink3); }
.me2-switch { width: 92rpx; height: 52rpx; border-radius: 26rpx; background: #dcd8d2; position: relative; transition: background .2s; }
.me2-switch .knob { position: absolute; top: 5rpx; left: 5rpx; width: 42rpx; height: 42rpx; border-radius: 50%; background: #fff; transition: transform .2s; }
.me2-switch.on { background: #ff8c69; }
.me2-switch.on .knob { transform: translateX(40rpx); }
.sw-hover { opacity: 0.85; }
.me2-row .svg-ic { width: 30rpx; height: 30rpx; }
.me2-danger { margin: 34rpx 32rpx; height: 92rpx; border-radius: 20rpx; background: #fff; display: flex; align-items: center; justify-content: center; color: #ff4d4f; font-size: 28rpx; }
.danger-hover { opacity: 0.8; }
</style>
