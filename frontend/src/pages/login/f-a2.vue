<template>
  <view class="gate-screen gate-a2">
    <GateTop title="完善资料" cancel-text="取消" @cancel="cancel" />

    <scroll-view scroll-y class="gate-scroll">
      <view class="ceg-ava">
        妈
        <view class="ceg-cam">
          <SvgIcon name="icons/camera-white.svg" :size="28" />
        </view>
      </view>
      <view class="ceg-ava-tip">已获取微信头像，点击可更换</view>

      <view class="ceg-label">昵称 <text class="em">*</text></view>
      <input v-model="nick" class="ceg-input" />

      <view class="ceg-label">你的身份 <text class="em">*</text></view>
      <view class="ceg-idopt" :class="{ on: picked === 0 }" hover-class="idopt-hover" @click="picked = 0">
        <view class="ii">👵</view>
        <view class="it">
          <text class="id-b">我是患者</text>
          <text class="id-span">需要被陪伴就诊、管理自己健康档案的人</text>
        </view>
        <view class="ceg-radio"></view>
      </view>
      <view class="ceg-idopt" :class="{ on: picked === 1 }" hover-class="idopt-hover" @click="picked = 1">
        <view class="ii">🧑‍🤝‍🧑</view>
        <view class="it">
          <text class="id-b">我是家属</text>
          <text class="id-span">陪伴、照护家人，协助管理家人健康信息</text>
        </view>
        <view class="ceg-radio"></view>
      </view>
    </scroll-view>

    <view class="ceg-cta-stick">
      <view class="ceg-btn" hover-class="ceg-btn-hover" @click="save">保存并进入</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import GateTop from '@/components/GateTop.vue'
import SvgIcon from '@/components/SvgIconF.vue'

const nick = ref('李秀兰')
const picked = ref(0)

function cancel() {
  uni.navigateBack({ delta: 1 })
}

function save() {
  uni.setStorageSync('uni_family_logged_in', '1')
  uni.redirectTo({ url: '/pages/login/f-a3' })
}
</script>

<style scoped lang="scss">
.em {
  color: #f56a44;
  font-style: normal;
}

.idopt-hover {
  opacity: 0.8;
}

.id-b {
  display: block;
  font-size: 30rpx;
  color: #2b2530;
  font-weight: bold;
}

.id-span {
  display: block;
  font-size: 24rpx;
  color: #5e5760;
  margin-top: 4rpx;
  line-height: 1.5;
}
</style>
