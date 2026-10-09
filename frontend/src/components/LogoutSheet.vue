<script setup lang="ts">
/**
 * 退出登录确认弹层（对应源 HTML #logoutModal，底部 action sheet）。
 */
import SvgIcon from './SvgIconF.vue'

const emit = defineEmits<{
  (e: 'confirm'): void
  (e: 'cancel'): void
}>()
</script>

<template>
  <view class="mask anim-fade-in" @click.self="emit('cancel')">
    <view class="sheet anim-sheet-up">
      <view class="icon-wrap">
        <SvgIcon name="icons/logout-red.svg" :size="22" />
      </view>
      <view class="title">确认退出登录？</view>
      <view class="sub">退出后家人提醒将暂停推送，重新登录即可恢复</view>
      <view class="btn-row">
        <button class="btn-cancel" @click="emit('cancel')">再想想</button>
        <button class="btn-logout" @click="emit('confirm')">退出登录</button>
      </view>
    </view>
  </view>
</template>

<style scoped lang="scss">
.mask {
  position: absolute;
  inset: 0;
  z-index: 300;
  background: rgba(26, 20, 16, 0.45);
  display: flex;
  align-items: flex-end;
}

.sheet {
  width: 100%;
  background: #fff;
  border-radius: 40rpx 40rpx 0 0;
  padding: 44rpx 40rpx;
  padding-bottom: calc(48rpx + constant(safe-area-inset-bottom));
  padding-bottom: calc(48rpx + env(safe-area-inset-bottom));
  text-align: center;
}

.icon-wrap {
  width: 88rpx;
  height: 88rpx;
  border-radius: 50%;
  background: #fdecec;
  margin: 0 auto 24rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.title {
  font-size: 32rpx;
  font-weight: 800;
  color: #1a1a2e;
}

.sub {
  font-size: 24rpx;
  color: #5c5c6d;
  margin-top: 12rpx;
  line-height: 1.6;
}

.btn-row {
  display: flex;
  gap: 20rpx;
  margin-top: 36rpx;
}

.btn-cancel,
.btn-logout {
  flex: 1;
  height: 88rpx;
  border: none;
  border-radius: 26rpx;
  font-size: 28rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
}

.btn-cancel {
  background: #faf7f3;
  color: #5c5c6d;
}

.btn-logout {
  background: #ef4444;
  color: #fff;
}
</style>
