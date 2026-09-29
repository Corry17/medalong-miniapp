<template>
  <view class="gate-screen gate-a1">
    <GateTop title="伴诊" />

    <scroll-view scroll-y class="gate-scroll">
      <view class="ceg-logo">伴</view>
      <view class="ceg-h1">伴诊 · 陪家人看好病</view>
      <view class="ceg-sub">全程陪诊 · 健康档案 · 家庭共享<text class="br"></text>让每一次就医都不再手忙脚乱</view>

      <view class="ceg-feat">
        <view class="ceg-frow">
          <view class="ceg-fic">
            <SvgIcon name="icons/file-coral.svg" :size="40" />
          </view>
          <view class="feat-info">
            <text class="feat-b">结构化健康档案</text>
            <text class="feat-span">病史、用药、检查结果一处归档</text>
          </view>
        </view>
        <view class="ceg-frow">
          <view class="ceg-fic">
            <SvgIcon name="icons/users-coral.svg" :size="40" />
          </view>
          <view class="feat-info">
            <text class="feat-b">家人共同参与</text>
            <text class="feat-span">一个家庭，共享照护信息</text>
          </view>
        </view>
      </view>
    </scroll-view>

    <view class="ceg-cta-stick">
      <view class="ceg-btn" hover-class="ceg-btn-hover" @click="openM1">微信一键登录</view>
      <view class="ceg-footnote">登录即代表同意《平台服务协议》与《隐私政策》</view>
      <view class="ceg-demo" hover-class="ceg-demo-hover" @click="goB1">
        ▸ 模拟收到家人微信邀请链接
      </view>
    </view>

    <!-- M1 申请权限（登录门） -->
    <GateM1 v-if="showM1" @close="showM1 = false" @agree="onAuthDone" />
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import GateTop from '@/components/GateTop.vue'
import GateM1 from '@/components/GateM1.vue'
import SvgIcon from '@/components/SvgIconF.vue'

const showM1 = ref(false)

function openM1() {
  showM1.value = true
}

function goB1() {
  uni.navigateTo({ url: '/pages/login/f-b1' })
}

function onAuthDone() {
  showM1.value = false
  uni.navigateTo({ url: '/pages/login/f-a2' })
}
</script>

<style scoped lang="scss">
.br {
  display: block;
}

.feat-info {
  flex: 1;
}

.feat-b {
  display: block;
  font-size: 29rpx;
  color: #2b2530;
  font-weight: 400;
  font-weight: bold;
}

.feat-span {
  display: block;
  font-size: 24rpx;
  color: #5e5760;
}
</style>
