<template>
  <view v-if="visible" class="wxg-mask">
    <view class="wxg-modal">
      <view class="wxg-mh tight">
        <text class="m-b">请再次确认</text>
        <text class="m-p">你即将授权「玉兔伴诊」：</text>
      </view>
      <view class="wxg-conf">
        <view class="wxg-clist">
          <view class="wxg-ci">
            <SvgIcon :name="4" color="#10b981" />
            <text>获取你的微信昵称与头像</text>
          </view>
          <view class="wxg-ci">
            <SvgIcon :name="4" color="#10b981" />
            <text>以微信身份创建伴诊会话</text>
          </view>
          <view class="wxg-ci">
            <SvgIcon :name="4" color="#10b981" />
            <text>在你的授权下存储健康档案信息</text>
          </view>
        </view>
        <view class="wxg-confnote">健康数据仅用于为你和家人提供服务，不会向第三方出售。</view>
      </view>
      <view class="wxg-mbtns">
        <view class="mb-btn" hover-class="btn-hover" @click="emit('back')">返回</view>
        <view class="mb-btn primary" hover-class="btn-hover" @click="emit('confirm')">确认授权</view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import SvgIcon from './SvgIcon.vue'

defineProps<{ visible: boolean }>()
const emit = defineEmits<{
  (e: 'back'): void
  (e: 'confirm'): void
}>()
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
  text-align: center;
}
.tight {
  padding-bottom: 8rpx;
}
.m-b {
  font-size: 36rpx;
  font-weight: 800;
  color: #1a1a2e;
}
.m-p {
  font-size: 27rpx;
  color: #5c5c6d;
  margin-top: 12rpx;
}
.wxg-conf {
  margin-top: 24rpx;
}
.wxg-clist {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}
.wxg-ci {
  display: flex;
  align-items: center;
  gap: 16rpx;
  font-size: 27rpx;
  color: #1a1a2e;
}
.wxg-ci .svg-ic {
  width: 34rpx;
  height: 34rpx;
}
.wxg-confnote {
  margin-top: 22rpx;
  font-size: 24rpx;
  color: #9a9aab;
  line-height: 1.5;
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
.btn-hover {
  opacity: 0.8;
}
</style>
