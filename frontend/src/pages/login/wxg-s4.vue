<template>
  <view class="wxg-screen s4">
    <view class="wxg-nav">
      <view class="nback" hover-class="back-hover" @click="backS3">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="nt">系统处理</text>
      <view class="nav-placeholder"></view>
    </view>
    <scroll-view class="wxg-body" scroll-y>
      <view class="wxg-sys">
        <view class="wxg-syscard">
          <view class="wxg-syshd">
            <SvgIcon :name="5" color="#FF8C69" />
            <text class="syshd-txt">openid 查库并写入家庭</text>
            <text class="wxg-tagbtn">login()</text>
          </view>
          <view class="wxg-sysbd">以 openid / unionid 查询 User 表，同时完成 joinFamily(token)</view>
        </view>
        <view class="wxg-spin"></view>
        <view class="wxg-branches">
          <view class="wxg-br hit">
            <text class="br-b">命中 · 老用户</text>
            <text class="br-span">跳过资料页<text class="br-line"></text>保留原头像昵称<text class="br-line"></text>→ 加入确认页</text>
          </view>
          <view class="wxg-br miss">
            <text class="br-b">未命中 · 新用户</text>
            <text class="br-span">进入资料页<text class="br-line"></text>角色已预填<text class="br-line"></text>→ 完善资料页</text>
          </view>
        </view>
        <view class="wxg-warn">
          <SvgIcon :name="6" color="#E8755A" />
          <text class="warn-txt">若用户已在该家庭 → 幂等处理：不重复写入、不重复计数，静默跳转成功页</text>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { onReady } from '@dcloudio/uni-app'
import SvgIcon from '@/components/SvgIcon.vue'
import { joinFamily, type JoinResult } from '@/api/family'
import {
  getPendingInviteToken,
  clearPendingInviteToken,
  getNeedsProfile,
  clearNeedsProfile
} from '@/utils/invite'
import { store } from '@/store/patient'
import { toast } from '@/utils/toast'

const JOINED_KEY = 'medalong_last_joined_family'

function backS3(): void {
  uni.redirectTo({ url: '/pages/login/wxg-s3' })
}

function stash(result: JoinResult): void {
  uni.setStorageSync(JOINED_KEY, JSON.stringify(result))
  clearPendingInviteToken()
  clearNeedsProfile()
}

/** 邀请分支里新用户身份固定为患者（S5 的身份卡是锁定的）；老用户按他自己选过的走 */
function roleOfJoin(): 'patient' | 'companion' {
  return getNeedsProfile() || store.state.user.identity === 'patient' ? 'patient' : 'companion'
}

onReady(async () => {
  const token = getPendingInviteToken()
  if (!token) {
    uni.redirectTo({ url: '/pages/login/wxg-s1' })
    return
  }
  // 这一页对应后端「拿 openid 查库再决定走哪条分支」，本来就有一次网络往返，
  // 提示闪一下反而像出错了，所以保留一点时长
  await new Promise((r) => setTimeout(r, 1200))

  if (getNeedsProfile()) {
    // 新用户：先去完善资料，昵称填好再由 S5 提交 join，否则会带着空昵称加入家庭
    uni.redirectTo({ url: '/pages/login/wxg-s5' })
    return
  }

  try {
    stash(await joinFamily(token, roleOfJoin()))
    uni.redirectTo({ url: '/pages/login/wxg-s6' })
  } catch (e) {
    toast((e as Error).message || '加入失败，请重试')
    uni.redirectTo({ url: '/pages/login/wxg-s3' })
  }
})
</script>

<style lang="scss" scoped>
.s4 {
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
.wxg-sys {
  padding: 20rpx 32rpx 60rpx;
}
.wxg-syscard {
  background: #fff;
  border-radius: 24rpx;
  padding: 28rpx 28rpx;
}
.wxg-syshd {
  display: flex;
  align-items: center;
  gap: 12rpx;
}
.wxg-syshd .svg-ic {
  width: 38rpx;
  height: 38rpx;
  flex-shrink: 0;
}
.syshd-txt {
  font-size: 28rpx;
  font-weight: 800;
  color: #1a1a2e;
}
.wxg-tagbtn {
  margin-left: auto;
  font-size: 21rpx;
  color: #ff8c69;
  background: #fff0eb;
  border-radius: 10rpx;
  padding: 6rpx 14rpx;
}
.wxg-sysbd {
  margin-top: 16rpx;
  font-size: 25rpx;
  color: #9a9aab;
  line-height: 1.5;
}
.wxg-spin {
  margin: 36rpx auto;
  width: 56rpx;
  height: 56rpx;
  border: 5rpx solid #ffe0d6;
  border-top-color: #ff8c69;
  border-radius: 50%;
  animation: wxgspin 0.8s linear infinite;
}
@keyframes wxgspin {
  to {
    transform: rotate(360deg);
  }
}
.wxg-branches {
  display: flex;
  gap: 20rpx;
}
.wxg-br {
  flex: 1;
  border-radius: 22rpx;
  padding: 24rpx 24rpx;
  display: flex;
  flex-direction: column;
  gap: 12rpx;
}
.wxg-br.hit {
  background: #effaf5;
}
.wxg-br.miss {
  background: #fff0eb;
}
.br-b {
  display: block;
  font-size: 27rpx;
  font-weight: 800;
}
.hit .br-b {
  color: #10b981;
}
.miss .br-b {
  color: #e8755a;
}
.br-span {
  display: block;
  font-size: 23rpx;
  color: #5c5c6d;
  line-height: 1.7;
}
.br-line {
  display: block;
}
.wxg-warn {
  margin-top: 30rpx;
  display: flex;
  align-items: flex-start;
  gap: 14rpx;
  background: #fff8f0;
  border-radius: 20rpx;
  padding: 22rpx 24rpx;
}
.wxg-warn .svg-ic {
  width: 36rpx;
  height: 36rpx;
  flex-shrink: 0;
}
.warn-txt {
  font-size: 24rpx;
  color: #5c5c6d;
  line-height: 1.55;
}
</style>
