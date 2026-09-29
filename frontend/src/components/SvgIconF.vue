<script setup lang="ts">
/**
 * SVG 图标组件：把源 HTML 内联 SVG 抽为 static/icons 下的独立文件后，
 * 用 <image> 渲染（H5 / 微信小程序双端均支持 SVG 作为图片源）。
 * size 为 rpx（设计稿 px 数，传入时会自动按 2 倍换算为 rpx）。
 */
import { computed } from 'vue'

const props = withDefaults(
  defineProps<{
    /** static 下的相对路径，如 icons/bell-ink.svg */
    name: string
    /** 设计稿尺寸（px 数值），默认 22 */
    size?: number
  }>(),
  {
    size: 22,
  },
)

const src = computed(() => '/static/' + props.name)
const dim = computed(() => (props.size * 2) + 'rpx')
</script>

<template>
  <image :src="src" :style="{ width: dim, height: dim }" mode="aspectFit" />
</template>

<style scoped lang="scss">
image {
  display: block;
  flex-shrink: 0;
}
</style>
