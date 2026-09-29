<template>
  <view class="gate-screen gate-b5">
    <GateTop title="系统处理" />

    <scroll-view scroll-y class="gate-scroll">
      <view class="ceg-syscard">
        <view class="ceg-sys-hd">
          🔍 openid 查库并写入家庭<text class="ceg-login-tag">login()</text>
        </view>
        <view class="ceg-sys-bd">以 openid / unionid 查询 User 表，同时完成 joinFamily(token)</view>
      </view>

      <view class="ceg-arrowdown">↓</view>

      <view class="ceg-branches">
        <view class="ceg-br hit">
          <text class="br-b">命中 · 老用户</text>
          跳过资料页<text class="br-lb"></text>保留原头像昵称<text class="br-span">→ 加入确认页</text>
        </view>
        <view class="ceg-br miss">
          <text class="br-b">未命中 · 新用户</text>
          进入资料页<text class="br-lb"></text>角色已预填<text class="br-span">→ 完善资料</text>
        </view>
      </view>

      <view class="ceg-warn">
        ⚠️<text class="warn-text">若用户已在该家庭 → 幂等处理：不重复写入、不重复计数，静默跳转成功页</text>
      </view>

      <view class="branch-hint">演示分支（1.8 秒后自动走「新用户」）</view>
      <view class="branch-btns">
        <view class="ceg-btn ceg-btn-gray" style="flex: 1" hover-class="ceg-btn-hover" @click="goOld">模拟老用户</view>
        <view class="ceg-btn ceg-btn-outline" style="flex: 1" hover-class="ceg-btn-hover" @click="goNew">模拟新用户</view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { onUnload } from '@dcloudio/uni-app'
import GateTop from '@/components/GateTop.vue'

let b5Timer: ReturnType<typeof setTimeout> | null = setTimeout(() => {
  uni.redirectTo({ url: '/pages/login/f-b6' })
}, 1800)

function clearTimer() {
  if (b5Timer !== null) {
    clearTimeout(b5Timer)
    b5Timer = null
  }
}

function goOld() {
  clearTimer()
  uni.redirectTo({ url: '/pages/login/f-b7' })
}

function goNew() {
  clearTimer()
  uni.redirectTo({ url: '/pages/login/f-b6' })
}

// 1.8 秒自动跳转定时器必须在页面卸载时清理
onUnload(() => {
  clearTimer()
})
</script>

<style scoped lang="scss">
.br-b {
  display: block;
  font-size: 26rpx;
  margin-bottom: 10rpx;
  font-weight: bold;
}

.hit .br-b {
  color: #2bb673;
}

.miss .br-b {
  color: #3b7dd8;
}

.br-lb {
  display: inline;
}

.br-span {
  display: block;
  margin-top: 8rpx;
}

.warn-text {
  flex: 1;
}

.branch-hint {
  margin-top: 32rpx;
  text-align: center;
  font-size: 24rpx;
  color: #a59b9a;
}

.branch-btns {
  display: flex;
  gap: 20rpx;
  margin-top: 20rpx;
}
</style>
