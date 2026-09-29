<script setup lang="ts">
/**
 * 深色胶囊提示（对应源 HTML scsConfirm 动态创建的底部提示条）。
 * 显示 1.6s 后淡出、2s 后卸载；定时器在组件卸载时统一清理。
 */
import { onBeforeUnmount, ref } from 'vue'

const visible = ref(true)
const fading = ref(false)
let fadeTimer: ReturnType<typeof setTimeout> | null = null
let removeTimer: ReturnType<typeof setTimeout> | null = null

const emit = defineEmits<{
  (e: 'done'): void
}>()

fadeTimer = setTimeout(() => {
  fading.value = true
}, 1600)
removeTimer = setTimeout(() => {
  visible.value = false
  emit('done')
}, 2000)

onBeforeUnmount(() => {
  if (fadeTimer) clearTimeout(fadeTimer)
  if (removeTimer) clearTimeout(removeTimer)
})
</script>

<template>
  <view v-if="visible" class="pill" :class="{ fade: fading }">
    <slot></slot>
  </view>
</template>

<style scoped lang="scss">
.pill {
  position: absolute;
  left: 50%;
  bottom: 220rpx;
  transform: translateX(-50%);
  background: rgba(26, 20, 16, 0.88);
  color: #fff;
  font-size: 26rpx;
  padding: 20rpx 36rpx;
  border-radius: 40rpx;
  z-index: 260;
  white-space: nowrap;
  transition: opacity 0.3s;

  &.fade {
    opacity: 0;
  }
}
</style>
