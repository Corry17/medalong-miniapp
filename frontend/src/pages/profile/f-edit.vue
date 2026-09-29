<script setup lang="ts">
/**
 * 编辑资料（对应源 HTML #me-edit-view）。
 * 头像卡（圆形珊瑚「我」+ 更换头像）+ 昵称/与家人的关系两行输入
 * + 保存按钮（提交变「✓ 已保存」后返回）。
 */
import { ref } from 'vue'

const nickname = ref('小敏')
const relation = ref('王秀兰的女儿')
const saved = ref(false)

function back() {
  uni.navigateBack({ delta: 1 })
}

function save() {
  saved.value = true
  setTimeout(() => {
    uni.navigateBack({ delta: 1 })
  }, 1000)
}
</script>

<template>
  <view class="page-root">
    <scroll-view scroll-y class="page-scroll">
      <view class="edit-wrap">
        <view class="sub-navbar edit-navbar">
          <button class="sub-back edit-back-btn" @click="back">
            <image src="/static/icons/back-ink.svg" mode="aspectFit" class="edit-back-ic" />
          </button>
          <text class="sub-title edit-brand">编辑资料</text>
        </view>

        <!-- 头像卡 -->
        <view class="avatar-card">
          <view class="avatar-circle">我</view>
          <text class="avatar-change">更换头像</text>
        </view>

        <!-- 资料行 -->
        <view class="edit-card">
          <view class="set-row edit-row">
            <text class="edit-label">昵称</text>
            <input v-model="nickname" class="edit-input edit-input-name" />
          </view>
          <view class="set-row edit-row last">
            <text class="edit-label">与家人的关系</text>
            <input v-model="relation" class="edit-input edit-input-rel" />
          </view>
        </view>

        <button v-if="!saved" class="edit-save" @click="save">保存</button>
        <button v-else class="edit-save edit-save-done" disabled>✓ 已保存</button>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
.edit-wrap {
  padding: 16rpx 26rpx 12rpx;
}

.edit-navbar {
  padding: 4rpx 4rpx 16rpx;
}

.edit-back-btn {
  width: 72rpx;
  height: 72rpx;
  border-radius: 22rpx;
}

.edit-back-ic {
  width: 42rpx;
  height: 42rpx;
}

.edit-brand {
  font-size: 36rpx;
}

.avatar-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 36rpx 32rpx;
  margin-bottom: 20rpx;
  text-align: center;
}

.avatar-circle {
  width: 128rpx;
  height: 128rpx;
  border-radius: 50%;
  background: #ff8c69;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 52rpx;
  font-weight: 700;
  margin: 0 auto 16rpx;
}

.avatar-change {
  font-size: 24rpx;
  color: #ff8c69;
  font-weight: 700;
}

.edit-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 8rpx 32rpx;
  margin-bottom: 20rpx;
}

.edit-row {
  padding: 26rpx 0;
}

.edit-row.last {
  border-bottom: none;
}

.edit-label {
  flex: 1;
  font-size: 26rpx;
  font-weight: 700;
  color: #1a1410;
}

.edit-input {
  border: none;
  background: transparent;
  text-align: right;
  font-size: 26rpx;
  color: #6b625b;
  font-family: inherit;
}

.edit-input-name {
  width: 240rpx;
}

.edit-input-rel {
  width: 280rpx;
}

.edit-save {
  width: 100%;
  background: #ff8c69;
  color: #fff;
  border: none;
  border-radius: 26rpx;
  padding: 26rpx;
  font-size: 28rpx;
  font-weight: 700;
}

.edit-save::after {
  border: none;
}

.edit-save-done {
  background: #22a06b;
}
</style>
