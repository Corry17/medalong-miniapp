<script setup lang="ts">
/**
 * 绑定手机（对应源 HTML #me-phone-view）。
 * 说明 + +86 手机号输入（默认 138****3800）+ 短信验证码输入与获取验证码
 * + 确认绑定（演示 toast 后返回）。
 */
import { ref } from 'vue'

const phone = ref('138****3800')
const code = ref('')

function back() {
  uni.navigateBack({ delta: 1 })
}

function sendCode() {
  uni.showToast({ title: '验证码已发送（演示）', icon: 'none' })
}

function confirmBind() {
  uni.showToast({ title: '手机号已更新（演示）', icon: 'none' })
  setTimeout(() => {
    uni.navigateBack({ delta: 1 })
  }, 600)
}
</script>

<template>
  <view class="page-root">
    <scroll-view scroll-y class="page-scroll">
      <view class="phone-wrap">
        <view class="sub-navbar phone-navbar">
          <button class="sub-back phone-back-btn" @click="back">
            <image src="/static/icons/back-ink.svg" mode="aspectFit" class="phone-back-ic" />
          </button>
          <text class="sub-title phone-brand">绑定手机</text>
        </view>

        <view class="phone-card">
          <view class="phone-desc">手机号用于登录、接收家人提醒和紧急联系</view>

          <view class="phone-input-row">
            <text class="phone-prefix">+86</text>
            <input v-model="phone" class="phone-number" type="text" />
          </view>

          <view class="code-row">
            <input v-model="code" class="code-input" placeholder="短信验证码" placeholder-class="code-ph" />
            <button class="code-btn" @click="sendCode">获取验证码</button>
          </view>
        </view>

        <button class="phone-confirm" @click="confirmBind">确认绑定</button>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
.phone-wrap {
  padding: 16rpx 26rpx 12rpx;
}

.phone-navbar {
  padding: 4rpx 4rpx 16rpx;
}

.phone-back-btn {
  width: 72rpx;
  height: 72rpx;
  border-radius: 22rpx;
}

.phone-back-ic {
  width: 42rpx;
  height: 42rpx;
}

.phone-brand {
  font-size: 36rpx;
}

.phone-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 36rpx 32rpx;
  margin-bottom: 20rpx;
}

.phone-desc {
  font-size: 24rpx;
  color: #6b625b;
  margin-bottom: 24rpx;
  line-height: 1.5;
}

.phone-input-row {
  display: flex;
  align-items: center;
  border: 3rpx solid #e6ded4;
  border-radius: 22rpx;
  padding: 0 24rpx;
  background: #faf7f3;
}

.phone-prefix {
  font-size: 26rpx;
  color: #a79e97;
  margin-right: 16rpx;
}

.phone-number {
  flex: 1;
  padding: 24rpx 0;
  font-size: 28rpx;
  color: #1a1410;
}

.code-row {
  display: flex;
  margin-top: 22rpx;
}

.code-input {
  flex: 1;
  border: 3rpx solid #e6ded4;
  border-radius: 22rpx;
  padding: 22rpx 24rpx;
  font-size: 26rpx;
  background: #faf7f3;
}

.code-ph {
  color: #a79e97;
}

.code-btn {
  background: #ffede8;
  color: #ff8c69;
  border: none;
  border-radius: 22rpx;
  padding: 0 28rpx;
  margin-left: 16rpx;
  font-size: 24rpx;
  font-weight: 700;
  white-space: nowrap;
}

.code-btn::after {
  border: none;
}

.phone-confirm {
  width: 100%;
  background: #ff8c69;
  color: #fff;
  border: none;
  border-radius: 26rpx;
  padding: 26rpx;
  font-size: 28rpx;
  font-weight: 700;
}

.phone-confirm::after {
  border: none;
}
</style>
