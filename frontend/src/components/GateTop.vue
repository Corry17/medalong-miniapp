<template>
  <view class="ceg-top">
    <view class="ceg-side l">
      <slot name="left">
        <text v-if="cancelText" class="ceg-cancel" @click="$emit('cancel')">{{ cancelText }}</text>
      </slot>
    </view>
    <text class="ceg-title">{{ title }}</text>
    <view class="ceg-side">
      <slot name="right">
        <view class="ceg-cap">
          <text class="dots">•••</text>
          <view class="ring"></view>
        </view>
      </slot>
    </view>
  </view>
</template>

<script setup lang="ts">
defineProps<{
  title: string
  cancelText?: string
}>()

defineEmits<{
  (e: 'cancel'): void
}>()
</script>
