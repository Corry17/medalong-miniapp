<template>
  <view class="gate-screen gate-b4">
    <GateTop title="加入家庭" />

    <scroll-view scroll-y class="gate-scroll">
      <view class="ceg-join-ic">
        李<view class="ht">♥</view>
      </view>
      <view class="ceg-joinby">李小明 邀请你加入</view>
      <view class="ceg-joinname">「李家健康」</view>

      <view class="role-center">
        <view class="ceg-rolepill">
          你的身份 <text class="role-b">患者（由邀请者指定）</text>
        </view>
      </view>

      <view class="ceg-benefit">
        <view v-for="(b, i) in benefits" :key="i" class="benefit-row">{{ b }}</view>
      </view>
    </scroll-view>

    <view class="ceg-cta-stick">
      <view class="ceg-btn" hover-class="ceg-btn-hover" @click="join">立即加入</view>
      <view class="ceg-footnote">点击即同意《平台服务协议》与《隐私政策》</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import GateTop from '@/components/GateTop.vue'

const benefits = [
  '家人帮你管理就诊与用药提醒',
  '健康档案在家庭成员间安全共享',
  '就诊记录自动同步，不用重复描述',
]

function join() {
  uni.navigateTo({ url: '/pages/login/f-b5' })
}
</script>

<style scoped lang="scss">
.role-center {
  display: flex;
  justify-content: center;
}

.role-b {
  color: #f56a44;
  font-weight: bold;
}
</style>
