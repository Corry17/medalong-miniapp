<template>
  <view class="wxg-screen s5">
    <view class="wxg-nav">
      <view class="nback" hover-class="back-hover" @click="backS3">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="nt">完善资料</text>
      <view class="nav-placeholder"></view>
    </view>
    <scroll-view class="wxg-body" scroll-y>
      <view class="wxg-pf">
        <view class="wxg-locktip">💡 {{ inviter }} 邀请你加入「{{ familyName }}」，下面选的身份会写进这个家庭</view>
        <view class="wxg-ava">
          <view class="av">
            {{ avatarChar }}
            <view class="cam"><SvgIcon :name="3" color="#FF8C69" /></view>
          </view>
        </view>
        <view class="wxg-field">
          <text class="field-label">昵称 <text class="em">*</text></text>
          <input v-model="nick" class="field-input" placeholder="怎么称呼你？" />
        </view>
        <view class="wxg-field">
          <text class="field-label">你的身份 <text class="em">*</text></text>
          <view class="wxg-idcard on locked">
            <view class="idic">🧓</view>
            <view class="idbody">
              <text class="id-b">我是患者</text>
              <text class="id-span">需要被陪伴就诊、管理自己健康档案的人</text>
            </view>
            <view class="rd"></view>
          </view>
          <view class="wxg-idcard locked dim">
            <view class="idic">👨‍👩‍👧</view>
            <view class="idbody">
              <text class="id-b">我是家属</text>
              <text class="id-span">修改后本家庭将暂无被照护人</text>
            </view>
            <view class="rd"></view>
          </view>
        </view>
        <view class="wxg-wbtn" hover-class="wbtn-hover" @click="saveJoin">保存并加入家庭</view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'
import { joinFamily } from '@/api/family'
import {
  getPendingInviteToken,
  clearPendingInviteToken,
  clearNeedsProfile
} from '@/utils/invite'
import { toast } from '@/utils/toast'

const nick = ref<string>('')
const inviter = ref('家人')
const familyName = ref('')

/** 头像字跟着昵称走，让用户在点保存前就看到家人将来看到的样子 */
const avatarChar = computed(() => nick.value.trim().slice(0, 1) || '我')
const saving = ref(false)

onLoad(() => {
  try {
    const raw = uni.getStorageSync('medalong_invite_preview')
    if (raw) {
      const p = JSON.parse(raw as string) as { inviterNickname?: string; familyName?: string }
      if (p.inviterNickname) inviter.value = p.inviterNickname
      familyName.value = p.familyName || ''
    }
  } catch {
    /* 读不到就退回「家人」，不影响填昵称 */
  }
})

function backS3(): void {
  uni.redirectTo({ url: '/pages/login/wxg-s3' })
}

async function saveJoin(): Promise<void> {
  const finalNick = nick.value.trim()
  if (!finalNick) {
    toast('请先填写昵称')
    return
  }
  if (saving.value) return
  saving.value = true
  try {
    // 先落资料再入家庭：join 会带上昵称生成的成员名，顺序反了家人看到的还是空
    await store.updateUser({ nick: finalNick, identity: 'patient' })
    const token = getPendingInviteToken()
    if (token) {
      const result = await joinFamily(token, 'patient')
      uni.setStorageSync('medalong_last_joined_family', JSON.stringify(result))
      clearPendingInviteToken()
    }
    store.setLoggedIn(true)
    clearNeedsProfile()
    uni.redirectTo({ url: '/pages/login/wxg-s6' })
  } catch (e) {
    saving.value = false
    toast((e as Error).message || '保存失败，请重试')
  }
}
</script>

<style lang="scss" scoped>
.s5 {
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
.wxg-pf {
  padding: 10rpx 32rpx 60rpx;
}
.wxg-locktip {
  background: #fff8f0;
  border-radius: 18rpx;
  padding: 20rpx 24rpx;
  font-size: 24rpx;
  color: #5c5c6d;
  line-height: 1.5;
  margin-bottom: 34rpx;
}
.wxg-ava {
  display: flex;
  justify-content: center;
  margin-bottom: 34rpx;
}
.av {
  position: relative;
  width: 130rpx;
  height: 130rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
  font-size: 52rpx;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
}
.cam {
  position: absolute;
  right: -6rpx;
  bottom: -6rpx;
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  background: #fff;
  border: 2rpx solid #f0ece6;
  display: flex;
  align-items: center;
  justify-content: center;
}
.cam .svg-ic {
  width: 26rpx;
  height: 26rpx;
}
.wxg-field {
  margin-bottom: 30rpx;
}
.field-label {
  display: block;
  font-size: 27rpx;
  font-weight: 700;
  color: #1a1a2e;
  margin-bottom: 14rpx;
}
.em {
  color: #ff8c69;
}
.field-input {
  width: 100%;
  height: 92rpx;
  background: #fff;
  border-radius: 20rpx;
  padding: 0 26rpx;
  font-size: 28rpx;
  color: #1a1a2e;
}
.wxg-idcard {
  display: flex;
  align-items: center;
  gap: 18rpx;
  background: #fff;
  border-radius: 22rpx;
  padding: 24rpx 26rpx;
  margin-bottom: 18rpx;
  border: 3rpx solid transparent;
}
.wxg-idcard.on {
  border-color: #ff8c69;
  background: #fff8f5;
}
.locked.dim {
  opacity: 0.55;
}
.idic {
  font-size: 44rpx;
  flex-shrink: 0;
}
.idbody {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}
.id-b {
  display: block;
  font-size: 28rpx;
  font-weight: 800;
  color: #1a1a2e;
}
.id-span {
  display: block;
  font-size: 23rpx;
  color: #9a9aab;
  line-height: 1.4;
}
.rd {
  width: 38rpx;
  height: 38rpx;
  border-radius: 50%;
  border: 3rpx solid #d8d4ce;
  flex-shrink: 0;
  position: relative;
}
.wxg-idcard.on .rd {
  border-color: #ff8c69;
}
.wxg-idcard.on .rd::after {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  width: 20rpx;
  height: 20rpx;
  border-radius: 50%;
  background: #ff8c69;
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
  margin-top: 10rpx;
}
.wbtn-hover {
  opacity: 0.85;
}
</style>
