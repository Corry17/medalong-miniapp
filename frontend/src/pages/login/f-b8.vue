<template>
  <view class="gate-screen gate-b8">
    <GateTop title="李家健康" />

    <scroll-view scroll-y class="gate-scroll">
      <view class="ceg-famhead">
        <text class="fam-b">李家健康</text>
        <text class="fam-span">创建于 2026.03 · 共 3 位成员</text>
      </view>

      <view class="ceg-mini">
        <view class="ceg-mini-h">家庭成员</view>
        <view class="ceg-members-row">
          <view class="ceg-member">
            <view class="ceg-ava-sm" style="background: #f5b971">
              妈<view class="ceg-badge-role" style="background: #ff8c69">患者</view>
            </view>
            <text>李秀兰</text>
          </view>
          <view class="ceg-member">
            <view class="ceg-ava-sm" style="background: #6fa8dc">
              明<view class="ceg-badge-role" style="background: #2bb673">家属</view>
            </view>
            <text>李小明</text>
          </view>
          <view class="ceg-member">
            <view class="ceg-ava-sm" style="background: #f5b971">
              我<view class="ceg-badge-role" style="background: #ff8c69">患者</view>
            </view>
            <text>李秀兰</text>
          </view>
          <view class="ceg-member">
            <view class="ceg-add-dash">＋</view>
            <text>邀请</text>
          </view>
        </view>
      </view>

      <view class="ceg-mini">
        <view class="ceg-mini-h">共享健康档案</view>
        <view class="archive-desc">家人的就诊记录、用药信息将在此同步，仅家庭成员可见</view>
      </view>
    </scroll-view>

    <view class="ceg-cta-stick">
      <view class="ceg-btn" hover-class="ceg-btn-hover" @click="inviteMore">邀请更多家人</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import GateTop from '@/components/GateTop.vue'

function inviteMore() {
  uni.navigateTo({ url: '/pages/login/f-b2' })
}
</script>

<style scoped lang="scss">
.fam-b {
  font-size: 40rpx;
  display: block;
  font-weight: bold;
}

.fam-span {
  display: block;
  font-size: 24rpx;
  opacity: 0.92;
}

.archive-desc {
  font-size: 26rpx;
  color: #5e5760;
  line-height: 1.7;
}
</style>
