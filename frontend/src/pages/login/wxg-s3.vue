<template>
  <view class="wxg-screen s3">
    <view class="wxg-nav">
      <view class="nback" hover-class="back-hover" @click="backDirect">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="nt">加入家庭</text>
      <view class="nav-placeholder"></view>
    </view>
    <scroll-view class="wxg-body" scroll-y>
      <view class="wxg-invhero">
        <view class="wxg-invlogo">
          李
          <view class="ht"><SvgIcon :name="4" color="#fff" /></view>
        </view>
        <view class="who">李小明 邀请你加入</view>
        <view class="inv-h2">「李家健康」</view>
        <view class="wxg-rolepill">你的身份 <text class="tag">患者</text> （由邀请者指定）</view>
      </view>
      <view class="wxg-join">
        <view class="wxg-joincard">
          <view class="wxg-joinrow">
            <SvgIcon :name="4" color="#10b981" />
            <text>家人帮你管理就诊与用药提醒</text>
          </view>
          <view class="wxg-joinrow">
            <SvgIcon :name="4" color="#10b981" />
            <text>健康档案在家庭成员间安全共享</text>
          </view>
          <view class="wxg-joinrow">
            <SvgIcon :name="4" color="#10b981" />
            <text>就诊记录自动同步，不用重复描述</text>
          </view>
        </view>
        <view class="wxg-wbtn" hover-class="wbtn-hover" @click="joinNow">立即加入</view>
        <view class="wxg-join-foot">点击即同意 <text class="join-link">《平台服务协议》</text> 与 <text class="join-link">《隐私政策》</text></view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import SvgIcon from '@/components/SvgIcon.vue'

function backDirect(): void {
  uni.redirectTo({ url: '/pages/login/wxg-s1' })
}
function joinNow(): void {
  uni.redirectTo({ url: '/pages/login/wxg-s4' })
}
</script>

<style lang="scss" scoped>
.s3 {
  background: #f6f7f9;
}
.wxg-nav {
  flex-shrink: 0;
  height: 92rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24rpx;
}
.nback {
  width: 64rpx;
  height: 64rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.nback .svg-ic {
  width: 40rpx;
  height: 40rpx;
}
.back-hover {
  opacity: 0.6;
}
.nt {
  font-size: 32rpx;
  font-weight: 700;
  color: #1a1a2e;
}
.nav-placeholder {
  width: 64rpx;
}
.wxg-body {
  flex: 1;
  min-height: 0;
}
.wxg-invhero {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 60rpx 40rpx 40rpx;
}
.wxg-invlogo {
  position: relative;
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
  font-size: 48rpx;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
}
.ht {
  position: absolute;
  right: -8rpx;
  bottom: -8rpx;
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  background: #10b981;
  border: 4rpx solid #f6f7f9;
  display: flex;
  align-items: center;
  justify-content: center;
}
.ht .svg-ic {
  width: 26rpx;
  height: 26rpx;
}
.who {
  margin-top: 24rpx;
  font-size: 27rpx;
  color: #5c5c6d;
}
.inv-h2 {
  margin-top: 10rpx;
  font-size: 40rpx;
  font-weight: 800;
  color: #1a1a2e;
}
.wxg-rolepill {
  margin-top: 22rpx;
  font-size: 25rpx;
  color: #5c5c6d;
}
.wxg-rolepill .tag {
  color: #ff8c69;
  font-weight: 700;
}
.wxg-join {
  padding: 0 32rpx 60rpx;
  display: flex;
  flex-direction: column;
}
.wxg-joincard {
  background: #fff;
  border-radius: 24rpx;
  padding: 12rpx 28rpx;
  margin-bottom: 28rpx;
}
.wxg-joinrow {
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 22rpx 0;
  font-size: 27rpx;
  color: #1a1a2e;
}
.wxg-joinrow .svg-ic {
  width: 34rpx;
  height: 34rpx;
  flex-shrink: 0;
}
.wxg-wbtn {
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
.wxg-join-foot {
  margin-top: 18rpx;
  text-align: center;
  font-size: 23rpx;
  color: #9a9aab;
}
.join-link {
  color: #ff8c69;
}
</style>
