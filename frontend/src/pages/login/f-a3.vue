<template>
  <view class="gate-screen gate-a3">
    <GateTop title="我的首页" />

    <scroll-view scroll-y class="gate-scroll">
      <SvgIcon name="icons/people-empty.svg" :size="132" class="ceg-empty-ic" />
      <view class="ceg-empty-h">还没有关联的家人</view>
      <view class="ceg-empty-d">
        作为家属，你需要先创建家庭<text class="br"></text>或通过邀请加入家人已有的家庭
      </view>
    </scroll-view>

    <view class="ceg-cta-stick">
      <view class="ceg-empty-actions">
        <view class="ceg-btn" hover-class="ceg-btn-hover" @click="enterApp">创建我的家庭</view>
        <view class="ceg-btn ceg-btn-gray" style="margin-top: 20rpx" hover-class="ceg-btn-hover" @click="enterApp">
          加入家人邀请的家庭
        </view>
        <view class="ceg-empty-tip">
          提示：如果家人已经邀请你<text class="br"></text>请点击 TA 发来的邀请卡片
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import GateTop from '@/components/GateTop.vue'
import SvgIcon from '@/components/SvgIconF.vue'

function enterApp() {
  uni.switchTab({ url: '/pages/home/family' })
}
</script>

<style scoped lang="scss">
.br {
  display: block;
}
</style>
