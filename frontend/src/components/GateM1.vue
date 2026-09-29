<template>
  <view class="ceg-mask" @click.stop>
    <view class="ceg-modal">
      <view class="ceg-logo sm">伴</view>
      <view class="ceg-mh">伴诊 申请获取以下权限</view>
      <view class="ceg-mbd">为提供家庭健康照护服务，需你阅读并同意相关协议</view>

      <view
        v-for="(n, i) in names"
        :key="i"
        class="ceg-ck"
        :class="{ on: checks[i] }"
        hover-class="ceg-ck-hover"
        @click="toggle(i)"
      >
        <view class="ceg-box"></view>
        <text>{{ n }}</text>
      </view>

      <view
        class="ceg-btn"
        :class="{ disabled: !allChecked }"
        hover-class="ceg-btn-hover"
        @click="openM2"
      >
        同意并继续
      </view>
      <view class="ceg-btn ceg-btn-gray" style="margin-top: 20rpx" hover-class="ceg-btn-hover" @click="decline">
        暂不同意
      </view>
    </view>

    <!-- M2：再次确认 -->
    <GateM2
      v-if="showM2"
      @back="showM2 = false"
      @confirm="confirm"
    />
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import GateM2 from './GateM2.vue'

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'agree'): void
}>()

const names = ['《平台服务协议》', '《隐私政策》', '《健康医疗数据授权说明》']
const checks = ref<boolean[]>([false, false, false])
const showM2 = ref(false)

const allChecked = computed(() => checks.value.every(Boolean))

function toggle(i: number) {
  checks.value[i] = !checks.value[i]
}

function openM2() {
  if (!allChecked.value) return
  showM2.value = true
}

function decline() {
  emit('close')
}

function confirm() {
  showM2.value = false
  emit('agree')
}
</script>

<style scoped lang="scss">
.ceg-ck-hover {
  opacity: 0.75;
}
</style>
