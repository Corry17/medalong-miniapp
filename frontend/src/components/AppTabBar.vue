<template>
  <view class="tab-bar">
    <view class="tab" :class="{ on: active === 0 }" hover-class="tab-hover" @click="go(0)">
      <SvgIcon :name="24" :color="active === 0 ? '#FF8C69' : '#9a9aab'" />
      <text>玉兔AI</text>
    </view>
    <view class="tab" :class="{ on: active === 1 }" hover-class="tab-hover" @click="go(1)">
      <SvgIcon :name="25" :color="active === 1 ? '#FF8C69' : '#9a9aab'" />
      <text>伴诊</text>
    </view>
    <view class="tab" :class="{ on: active === 2 }" hover-class="tab-hover" @click="go(2)">
      <SvgIcon :name="26" :color="active === 2 ? '#FF8C69' : '#9a9aab'" />
      <text>家庭</text>
    </view>
    <view class="tab" :class="{ on: active === 3 }" hover-class="tab-hover" @click="go(3)">
      <SvgIcon :name="27" :color="active === 3 ? '#FF8C69' : '#9a9aab'" />
      <text>我的</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import SvgIcon from './SvgIcon.vue'

defineProps<{ active: number }>()

const routes = [
  '/pages/home/index',
  '/pages/visit/list',
  '/pages/family/index',
  '/pages/profile/index'
]

function go(index: number): void {
  uni.reLaunch({ url: routes[index] })
}
</script>

<style lang="scss" scoped>
.tab-bar {
  display: flex;
  flex-shrink: 0;
  background: #fff;
  border-top: 1rpx solid #f0ece6;
  padding-bottom: constant(safe-area-inset-bottom);
  padding-bottom: env(safe-area-inset-bottom);
}
.tab {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4rpx;
  padding: 14rpx 0 12rpx;
  color: #9a9aab;
  font-size: 21rpx;
}
.tab .svg-ic {
  width: 44rpx;
  height: 44rpx;
}
.tab.on {
  color: #ff8c69;
}
.tab-hover {
  opacity: 0.7;
}
</style>
