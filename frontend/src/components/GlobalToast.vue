<template>
  <view v-if="toastState.show" class="toast show">{{ toastState.text }}</view>
</template>

<script setup lang="ts">
import { toastState } from '@/utils/toast'
</script>

<style lang="scss" scoped>
.toast {
  white-space: normal;
  position: fixed;
  left: 50%;
  bottom: 200rpx;
  transform: translateX(-50%);
  max-width: 620rpx;
  padding: 20rpx 28rpx;
  background: rgba(26, 26, 46, 0.88);
  color: #fff;
  font-size: 26rpx;
  line-height: 1.5;
  border-radius: 18rpx;
  z-index: 9999;
  pointer-events: none;
  text-align: center;
}
</style>
