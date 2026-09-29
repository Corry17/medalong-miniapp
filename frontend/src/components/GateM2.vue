<template>
  <view class="ceg-mask m2-mask" @click.stop>
    <view class="ceg-modal">
      <view class="ceg-mh" style="text-align: left">请再次确认</view>
      <view class="m2-lead">你即将授权「伴诊」：</view>
      <view class="ceg-perm">
        <view v-for="(p, i) in perms" :key="i" class="ceg-perm-item">{{ p }}</view>
      </view>
      <view class="ceg-perm-note">健康数据仅用于为你和家人提供服务，不会向第三方出售。</view>
      <view class="ceg-btn" hover-class="ceg-btn-hover" @click="$emit('confirm')">确认授权</view>
      <view class="ceg-btn ceg-btn-gray" style="margin-top: 20rpx" hover-class="ceg-btn-hover" @click="$emit('back')">
        返回
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
defineEmits<{
  (e: 'confirm'): void
  (e: 'back'): void
}>()

const perms = [
  '获取你的微信昵称与头像',
  '以微信身份创建伴诊会话',
  '在你的授权下存储健康档案信息',
]
</script>

<style scoped lang="scss">
.m2-mask {
  z-index: 120;
}

.m2-lead {
  text-align: left;
  font-size: 26rpx;
  color: #5e5760;
  margin-top: 12rpx;
}

.ceg-perm-item {
  list-style: none;
  display: flex;
  gap: 16rpx;
  align-items: flex-start;
  font-size: 28rpx;
  color: #2b2530;
  padding: 14rpx 0;
}

.ceg-perm-item::before {
  content: '✓';
  color: #ff8c69;
  font-weight: 800;
}
</style>
