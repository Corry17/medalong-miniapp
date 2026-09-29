<template>
  <view class="gate-screen gate-b1">
    <GateTop title="李家健康" />

    <scroll-view scroll-y class="gate-scroll">
      <view class="ceg-mini">
        <view class="ceg-mini-h">
          家庭成员<text class="cnt">2 / 8 人</text>
        </view>
        <view class="ceg-members-row">
          <view class="ceg-member">
            <view class="ceg-ava-sm" style="background: #f5b971">
              妈<view class="ceg-badge-role" style="background: #ff8c69">患者</view>
            </view>
            <text>李秀兰</text>
          </view>
          <view class="ceg-member">
            <view class="ceg-ava-sm" style="background: #6fa8dc">
              我<view class="ceg-badge-role" style="background: #2bb673">家属</view>
            </view>
            <text>李小明</text>
          </view>
          <view class="ceg-member">
            <view class="ceg-add-dash">＋</view>
            <text>邀请</text>
          </view>
        </view>
      </view>

      <view class="ceg-mini">
        <view class="ceg-mini-h">今日待办</view>
        <view class="ceg-todo">
          <view class="ceg-dot" style="background: #ff8c69"></view>
          <text>14:30 市一院 心内科复诊</text>
        </view>
        <view class="ceg-todo">
          <view class="ceg-dot" style="background: #e0a23b"></view>
          <text>晚上 阿司匹林 1 片</text>
        </view>
      </view>
    </scroll-view>

    <view class="ceg-cta-stick">
      <view class="ceg-btn" hover-class="ceg-btn-hover" @click="goB2">邀请家人入群</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import GateTop from '@/components/GateTop.vue'

function goB2() {
  uni.navigateTo({ url: '/pages/login/f-b2' })
}
</script>
