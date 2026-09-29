<template>
  <view class="gate-screen gate-b7">
    <GateTop title="加入成功" />

    <scroll-view scroll-y class="gate-scroll">
      <view class="ceg-succ-ic">✓</view>
      <view class="ceg-succ-h">您已成功加入</view>
      <view class="ceg-succ-d">
        已加入 李小明 的家庭<text class="br"></text>「李家健康」
      </view>
      <view class="ceg-succ-pill">
        <view class="pava">李</view>
        <text>家庭成员 · 共 3 人</text>
      </view>
    </scroll-view>

    <view class="ceg-cta-stick">
      <view class="ceg-btn" hover-class="ceg-btn-hover" @click="viewMembers">查看家庭成员</view>
      <view class="ceg-btn ceg-btn-gray" style="margin-top: 20rpx" hover-class="ceg-btn-hover" @click="enterApp">
        直接进入首页
      </view>
      <view class="ceg-succ-note">家人可以在就诊时为你代填信息、接收提醒</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import GateTop from '@/components/GateTop.vue'

function viewMembers() {
  uni.redirectTo({ url: '/pages/login/f-b8' })
}

function enterApp() {
  uni.switchTab({ url: '/pages/home/family' })
}
</script>

<style scoped lang="scss">
.br {
  display: block;
}
</style>
