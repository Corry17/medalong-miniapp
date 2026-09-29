<template>
  <view class="me2-sub-page">
    <view class="me2-sub-nav">
      <view class="me2-sub-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="me2-sub-title">意见反馈</text>
      <view class="nav-placeholder"></view>
    </view>

    <scroll-view class="me2-sub-scroll" scroll-y>
      <view class="fb-card">
        <text class="fb-label">反馈类型</text>
        <view class="fb-types">
          <view
            v-for="t in types"
            :key="t"
            class="fb-type"
            :class="{ on: type === t }"
            hover-class="type-hover"
            @click="type = t"
          >{{ t }}</view>
        </view>
        <textarea v-model="content" class="fb-area" placeholder="说说你遇到的问题或建议…" />
        <view class="fb-submit" hover-class="submit-hover" @click="submit">提交反馈</view>
      </view>
    </scroll-view>
    <GlobalToast />
  </view>
</template>

<script setup lang="ts">
import GlobalToast from '@/components/GlobalToast.vue'
import { ref } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { toast } from '@/utils/toast'

const types = ['功能建议', '遇到问题', '其他']
const type = ref('功能建议')
const content = ref('')

function back(): void {
  uni.navigateBack({ fail: () => uni.reLaunch({ url: '/pages/profile/index' }) })
}
function submit(): void {
  toast('感谢反馈，我们已收到')
  content.value = ''
}
</script>

<style lang="scss" scoped>
.me2-sub-page { display: flex; flex-direction: column; height: 100vh; background: var(--warm); }
.me2-sub-nav { flex-shrink: 0; height: 92rpx; display: flex; align-items: center; justify-content: space-between; padding: 0 24rpx; }
.me2-sub-back { width: 64rpx; height: 64rpx; display: flex; align-items: center; justify-content: center; }
.me2-sub-back .svg-ic { width: 38rpx; height: 38rpx; }
.back-hover { opacity: 0.6; }
.me2-sub-title { font-size: 31rpx; font-weight: 800; color: var(--ink); }
.nav-placeholder { width: 64rpx; }
.me2-sub-scroll { flex: 1; min-height: 0; padding: 8rpx 0 40rpx; }
.fb-card { background: #fff; border-radius: 22rpx; margin: 10rpx 32rpx; padding: 26rpx; }
.fb-label { font-size: 26rpx; font-weight: 800; color: var(--ink); }
.fb-types { display: flex; gap: 14rpx; margin: 18rpx 0; }
.fb-type { font-size: 24rpx; padding: 12rpx 24rpx; border-radius: 28rpx; background: #f6f3ee; color: var(--ink2); }
.fb-type.on { background: #fff0eb; color: #e8755a; }
.type-hover { opacity: 0.8; }
.fb-area { width: 100%; height: 260rpx; background: #faf8f5; border-radius: 18rpx; padding: 20rpx; font-size: 26rpx; box-sizing: border-box; }
.fb-submit { margin-top: 20rpx; height: 90rpx; border-radius: 45rpx; background: linear-gradient(135deg, #ff8c69, #f56a44); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 28rpx; font-weight: 700; }
.submit-hover { opacity: 0.85; }
</style>
