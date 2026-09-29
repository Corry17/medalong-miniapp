<template>
  <view v-if="visible" class="wxg-mask">
    <view class="wxg-modal">
      <view class="wxg-mh">
        <image class="mic" src="/static/mic.jpg" mode="aspectFit" />
        <text class="mh-b">玉兔伴诊 申请获取以下权限</text>
        <text class="mh-p">为提供家庭健康照护服务，需你阅读并同意相关协议</text>
      </view>
      <view class="wxg-checks">
        <view class="wxg-ck" hover-class="ck-hover" @click="toggle(0)">
          <text class="wxg-box" :class="{ on: checks[0] }"></text>
          <text class="ck-link">《平台服务协议》</text>
        </view>
        <view class="wxg-ck" hover-class="ck-hover" @click="toggle(1)">
          <text class="wxg-box" :class="{ on: checks[1] }"></text>
          <text class="ck-link">《隐私政策》</text>
        </view>
        <view class="wxg-ck" hover-class="ck-hover" @click="toggle(2)">
          <text class="wxg-box" :class="{ on: checks[2] }"></text>
          <text class="ck-link">《健康医疗数据授权说明》</text>
        </view>
      </view>
      <view class="wxg-mbtns">
        <view class="mb-btn" hover-class="btn-hover" @click="emit('cancel')">暂不同意</view>
        <view
          class="mb-btn primary"
          :class="{ disabled: !allChecked }"
          hover-class="btn-hover"
          @click="confirm"
        >同意并继续</view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'

const props = defineProps<{ visible: boolean }>()
const emit = defineEmits<{
  (e: 'cancel'): void
  (e: 'confirm'): void
}>()

const checks = ref<boolean[]>([false, false, false])

watch(
  () => props.visible,
  (v) => {
    if (v) {
      checks.value = [false, false, false]
    }
  }
)

const allChecked = computed<boolean>(() => checks.value.every(Boolean))

function toggle(i: number): void {
  checks.value[i] = !checks.value[i]
}

function confirm(): void {
  if (!allChecked.value) return
  emit('confirm')
}
</script>

<style lang="scss" scoped>
.wxg-mask {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  z-index: 200;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48rpx;
}
.wxg-modal {
  width: 100%;
  max-width: 640rpx;
  background: #fff;
  border-radius: 28rpx;
  padding: 36rpx 32rpx 28rpx;
}
.wxg-mh {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}
.mic {
  width: 96rpx;
  height: 96rpx;
  border-radius: 22rpx;
  margin-bottom: 18rpx;
}
.mh-b {
  font-size: 32rpx;
  font-weight: 800;
  color: #1a1a2e;
}
.mh-p {
  font-size: 25rpx;
  color: #9a9aab;
  margin-top: 10rpx;
  line-height: 1.5;
}
.wxg-checks {
  margin: 30rpx 0 8rpx;
  display: flex;
  flex-direction: column;
  gap: 22rpx;
}
.wxg-ck {
  display: flex;
  align-items: center;
  gap: 16rpx;
}
.wxg-box {
  width: 36rpx;
  height: 36rpx;
  border: 3rpx solid #d8d4ce;
  border-radius: 10rpx;
  flex-shrink: 0;
  position: relative;
}
.wxg-box.on {
  background: #ff8c69;
  border-color: #ff8c69;
}
.wxg-box.on::after {
  content: '';
  position: absolute;
  left: 11rpx;
  top: 6rpx;
  width: 9rpx;
  height: 17rpx;
  border: solid #fff;
  border-width: 0 4rpx 4rpx 0;
  transform: rotate(45deg);
}
.ck-link {
  font-size: 27rpx;
  color: #5c5c6d;
}
.ck-hover {
  opacity: 0.7;
}
.wxg-mbtns {
  display: flex;
  gap: 20rpx;
  margin-top: 30rpx;
}
.mb-btn {
  flex: 1;
  height: 84rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 42rpx;
  font-size: 28rpx;
  background: #f4f1ec;
  color: #5c5c6d;
}
.mb-btn.primary {
  background: #ff8c69;
  color: #fff;
  font-weight: 700;
}
.mb-btn.disabled {
  background: #f0d9d0;
  color: #fff;
}
.btn-hover {
  opacity: 0.8;
}
</style>
