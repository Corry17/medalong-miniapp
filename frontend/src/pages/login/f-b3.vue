<template>
  <view class="gate-screen gate-b3">
    <GateTop title="李小明" />

    <scroll-view scroll-y class="ceg-chat">
      <view class="ceg-msg">
        <view class="mava" style="background: #6fa8dc">我</view>
        <view class="msg-right">
          <view class="ceg-bubble">妈，我把你加到咱们家的健康群里了</view>
          <view class="ceg-invcard" hover-class="invcard-hover" @click="goB4">
            <view class="hd">
              家庭健康邀请
              <text class="hd-small">李小明 邀请你加入「李家健康」</text>
            </view>
            <view class="ft">
              <view class="mini-logo">伴</view>
              <text>伴诊小程序</text>
            </view>
          </view>
        </view>
      </view>
      <view class="ceg-tap-hint">▲ 点击邀请卡片继续</view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import GateTop from '@/components/GateTop.vue'

function goB4() {
  uni.navigateTo({ url: '/pages/login/f-b4' })
}
</script>

<style scoped lang="scss">
.msg-right {
  display: flex;
  flex-direction: column;
}

.hd-small {
  display: block;
  font-weight: 500;
  font-size: 24rpx;
  margin-top: 6rpx;
}

.invcard-hover {
  opacity: 0.85;
}
</style>
