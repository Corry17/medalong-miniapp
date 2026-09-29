<template>
  <image class="svg-ic" :src="svgNode" mode="aspectFit" />
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { iconSvg } from './icons'

const props = withDefaults(
  defineProps<{
    name: number
    /** 描边/线条颜色：H5 走 currentColor；小程序注入 SVG 内 */
    color?: string
    /** 填充色（仅需要替换 fill="currentColor" 的图标） */
    fillColor?: string
  }>(),
  {
    color: '#5c5c6d',
    fillColor: '#fff'
  }
)

/** 在 SVG 中显式注入颜色（保证小程序 img data-URI 场景 currentColor 也有颜色） */
function withColor(raw: string): string {
  let out = raw
  // 给 svg 根节点注入通用 currentColor 值（SVG 内 currentColor 会取该 color 属性）
  if (!/\scolor=/.test(out)) {
    out = out.replace(/<svg\b/, '<svg color="' + props.color + '"')
  } else {
    out = out.replace(/\scolor="[^"]*"/, ' color="' + props.color + '"')
  }
  // fill="currentColor" 场景：保留 currentColor 即可（继承 svg 的 color）
  void props.fillColor
  return out
}

const svgNode = computed<string>(() => {
  const raw = iconSvg[props.name] ?? ''
  const svg = withColor(raw)
  // 独立图片不依赖 rich-text 的 HTML 解析器，避免 SVG 触发递归更新。
  const standalone = svg.replace(/<svg\b([^>]*)>/, (_match, attributes: string) => {
    const defaults: Record<string, string> = {
      xmlns: 'http://www.w3.org/2000/svg',
      fill: 'none', stroke: 'currentColor', 'stroke-width': '2',
      'stroke-linecap': 'round', 'stroke-linejoin': 'round'
    }
    let result = attributes
    for (const [name, value] of Object.entries(defaults)) {
      if (!new RegExp('\\s' + name + '=').test(attributes)) result += ` ${name}="${value}"`
    }
    return '<svg' + result + '>'
  })
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(standalone)
})
</script>

<style lang="scss" scoped>
.svg-ic {
  display: inline-block;
  width: 40rpx;
  height: 40rpx;
  line-height: 0;
}
:deep(img) {
  width: 100%;
  height: 100%;
  display: block;
}
</style>
