<template>
  <view class="wxg-screen">
    <scroll-view class="wxg-body" scroll-y>
      <view class="wxg-wel">
        <image class="wxg-logo" src="/static/logo.jpg" mode="aspectFit" />
        <view class="wxg-h1">玉兔伴诊 · 陪家人看好病</view>
        <view class="wxg-sub">全程陪诊 · 健康档案 · 家庭共享<view>让每一次就医都不再手忙脚乱</view></view>
        <view class="wxg-feat">
          <view class="wxg-frow">
            <view class="wxg-fic"><SvgIcon :name="0" color="#FF8C69" /></view>
            <view class="frow-body"><text class="frow-b">结构化健康档案</text><text class="frow-span">病史、用药、检查结果一处归档</text></view>
          </view>
          <view class="wxg-frow">
            <view class="wxg-fic"><SvgIcon :name="1" color="#FF8C69" /></view>
            <view class="frow-body"><text class="frow-b">家人共同参与</text><text class="frow-span">一个家庭，共享照护信息</text></view>
          </view>
        </view>
        <view class="wxg-cta-wrap">
          <view class="wxg-wbtn" hover-class="wbtn-hover" @click="requestAuth">微信一键登录</view>
          <view class="wxg-wel-foot">登录即代表同意 <text class="wel-link">《平台服务协议》</text> 与 <text class="wel-link">《隐私政策》</text></view>
        </view>
      </view>
    </scroll-view>

    <AgreementModal
      :visible="m1Visible"
      @cancel="m1Visible = false"
      @confirm="openM2"
    />
    <AuthConfirmModal
      :visible="m2Visible"
      @back="backToM1"
      @confirm="authDone"
    />
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'
import AgreementModal from '@/components/AgreementModal.vue'
import AuthConfirmModal from '@/components/AuthConfirmModal.vue'
import { login } from '@/api/auth'
import { store } from '@/store/patient'
import { toast } from '@/utils/toast'
import { getPendingInviteToken, setNeedsProfile } from '@/utils/invite'

const m1Visible = ref(false)
const m2Visible = ref(false)

function requestAuth(): void {
  m1Visible.value = true
}
function openM2(): void {
  m1Visible.value = false
  setTimeout(() => {
    m2Visible.value = true
  }, 120)
}
function backToM1(): void {
  m2Visible.value = false
  setTimeout(() => {
    m1Visible.value = true
  }, 120)
}
async function authDone(): Promise<void> {
  m2Visible.value = false
  try {
    const result = await login()
    store.state.user = result.user
    store.setLoggedIn(true)
    setNeedsProfile(result.needs_profile)
    // 邀请 token 是启动时从分享链接里捕获的，不是页面上能自己造的。
    // 有 pending 邀请就先走「加入家庭」确认页，没有才按是否选过身份分流。
    if (getPendingInviteToken()) {
      uni.redirectTo({ url: '/pages/login/wxg-s3?flow=invite' })
    } else if (result.needs_profile) {
      uni.redirectTo({ url: '/pages/login/wxg-s2' })
    } else {
      uni.reLaunch({ url: '/pages/home/index' })
    }
  } catch (e) {
    toast((e as Error).message || '登录失败，请重试')
  }
}
</script>

<style lang="scss" scoped>
.wxg-screen {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #f6f7f9;
}
.wxg-body {
  flex: 1;
  min-height: 0;
}
.wxg-wel {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 90rpx 48rpx 60rpx;
}
.wxg-logo {
  width: 150rpx;
  height: 150rpx;
  border-radius: 34rpx;
}
.wxg-h1 {
  margin-top: 30rpx;
  font-size: 38rpx;
  font-weight: 800;
  color: #1a1a2e;
}
.wxg-sub {
  margin-top: 16rpx;
  font-size: 26rpx;
  color: #9a9aab;
  line-height: 1.6;
  text-align: center;
}
.wxg-feat {
  margin-top: 44rpx;
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 24rpx;
}
.wxg-frow {
  display: flex;
  align-items: center;
  gap: 20rpx;
  background: #fff;
  border-radius: 24rpx;
  padding: 26rpx 28rpx;
}
.wxg-fic {
  width: 76rpx;
  height: 76rpx;
  border-radius: 20rpx;
  background: #fff0eb;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.wxg-fic .svg-ic {
  width: 42rpx;
  height: 42rpx;
}
.frow-body {
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}
.frow-b {
  display: block;
  font-size: 29rpx;
  font-weight: 800;
  color: #1a1a2e;
}
.frow-span {
  display: block;
  font-size: 24rpx;
  color: #9a9aab;
}
.wxg-cta-wrap {
  margin-top: 56rpx;
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.wxg-wbtn {
  width: 100%;
  height: 96rpx;
  border-radius: 48rpx;
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
  font-size: 31rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}
.wbtn-hover {
  opacity: 0.85;
}
.wxg-wel-foot {
  margin-top: 18rpx;
  font-size: 23rpx;
  color: #9a9aab;
}
.wel-link {
  color: #ff8c69;
}
.wxg-demo-link {
  margin-top: 26rpx;
  font-size: 25rpx;
  color: #ff8c69;
}
.demo-hover {
  opacity: 0.7;
}
</style>
