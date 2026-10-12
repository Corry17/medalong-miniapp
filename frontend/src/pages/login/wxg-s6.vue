<template>
  <view class="wxg-screen s6">
    <view class="wxg-nav"><text class="nt">加入成功</text></view>
    <scroll-view class="wxg-body" scroll-y>
      <view class="succ">
        <view class="succic"><SvgIcon :name="4" color="#FF8C69" /></view>
        <view class="succ-h2">您已成功加入</view>
        <view class="succ-p">已加入 {{ inviter || '家人' }} 的家庭<text class="br"></text>「{{ familyName }}」</view>
        <view v-if="memberCount" class="familychip">
          <SvgIcon :name="7" color="#FF8C69" />
          <text>家庭成员 · 共 {{ memberCount }} 人</text>
        </view>
        <view class="succ-actions">
          <view class="sbtn fill" hover-class="tap-dim" @click="enterFamily">查看家庭成员</view>
          <view class="sbtn ghost" hover-class="tap-dim" @click="enterHome">直接进入首页</view>
          <view class="succ-note">家人可以在就诊时为你代填信息、接收提醒</view>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'

const inviter = ref('')
const familyName = ref('')
const memberCount = ref(0)

onLoad(async () => {
  // 家庭名来自刚才 POST /families/join 的回执，成员数要等档案刷完才有
  try {
    const raw = uni.getStorageSync('medalong_last_joined_family')
    if (raw) {
      const joined = JSON.parse(raw as string) as { familyName?: string }
      familyName.value = joined.familyName || ''
      uni.removeStorageSync('medalong_last_joined_family')
    }
  } catch {
    /* 读不到回执就只展示家庭名为空，不拦用户进首页 */
  }
  await store.hydrate()
  const fam = store.state.families.find((f) => f.name === familyName.value) ?? store.state.families[0]
  if (fam) {
    familyName.value = fam.name
    memberCount.value = fam.members.length
  }
})

function enterFamily(): void {
  uni.reLaunch({ url: '/pages/family/index' })
}

function enterHome(): void {
  uni.reLaunch({ url: '/pages/home/index' })
}
</script>

<style lang="scss" scoped>
.s6 {
  background: var(--warm);
  min-height: 100vh;
}
.wxg-nav {
  flex-shrink: 0;
  height: 92rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.nt {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
}
.wxg-body {
  height: calc(100vh - 92rpx);
  padding: 0 48rpx;
}
.succ {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 60rpx;
  text-align: center;
}
.succic {
  width: 200rpx;
  height: 200rpx;
  border-radius: 50%;
  background: var(--coral-bg, #fff0eb);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 44rpx;
}
.succic .svg-ic {
  width: 96rpx;
  height: 96rpx;
}
.succ-h2 {
  font-size: 44rpx;
  font-weight: 900;
  color: var(--ink);
  margin-bottom: 20rpx;
}
.succ-p {
  font-size: 28rpx;
  color: var(--ink2);
  line-height: 1.7;
}
.br {
  display: block;
}
.familychip {
  margin-top: 32rpx;
  background: #fff;
  border: 2rpx solid var(--border, #ffe0d6);
  border-radius: 999rpx;
  padding: 16rpx 32rpx;
  font-size: 26rpx;
  color: var(--ink2);
  display: inline-flex;
  align-items: center;
  gap: 10rpx;
}
.familychip .svg-ic {
  width: 34rpx;
  height: 34rpx;
  flex-shrink: 0;
}
.succ-actions {
  width: 100%;
  margin-top: 48rpx;
}
.sbtn {
  width: 100%;
  border-radius: 28rpx;
  padding: 30rpx;
  font-size: 33rpx;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 20rpx;
}
.sbtn.fill {
  background: var(--coral, #ff8c69);
  color: #fff;
  box-shadow: 0 16rpx 40rpx rgba(255, 140, 105, 0.32);
}
.sbtn.ghost {
  background: #fff;
  color: var(--coral, #ff8c69);
  border: 3rpx solid var(--coral, #ff8c69);
}
.succ-note {
  font-size: 23rpx;
  color: var(--ink3);
  line-height: 1.7;
  margin-top: 12rpx;
}
.tap-dim {
  opacity: 0.85;
}
</style>
