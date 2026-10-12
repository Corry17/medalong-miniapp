<template>
  <view class="fm-d-page">
    <view class="fm-d-nav">
      <view class="fm-d-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="fm-d-title">{{ fam ? fam.name : '' }}</text>
      <view class="nav-placeholder"></view>
    </view>

    <scroll-view class="fm-d-scroll" scroll-y>
      <view class="fm-d-head">
        <view class="fm-d-logo">{{ fam ? fam.avatar : '' }}</view>
        <text class="fm-d-name">{{ fam ? fam.name : '' }}</text>
        <text class="fm-d-role">{{ fam ? fam.role : '' }}</text>
      </view>

      <text class="fm-d-label">家庭成员（{{ fam ? fam.members.length : 0 }}）</text>
      <view class="fm-mrow" v-for="m in fam ? fam.members : []" :key="m.id">
        <view class="fm-mrow-av">{{ m.avatar }}</view>
        <view class="fm-mrow-info">
          <text class="fm-mrow-name">{{ m.name }}</text>
          <text class="fm-mrow-role">{{ m.role }}</text>
        </view>
        <text class="fm-belong">{{ m.access === 'parent' ? '家长' : m.access === 'readonly' ? '只读' : '成员' }}</text>
      </view>

      <text class="fm-d-label">本家庭的就诊档案（{{ visits.length }}）</text>
      <view v-if="visits.length === 0" class="fm-v-empty">这个家庭还没有就诊档案</view>
      <view
        v-for="v in visits"
        :key="v.id"
        class="fm-vrow"
        hover-class="vrow-hover"
        @click="openVisit(v)"
      >
        <view class="fm-vrow-body">
          <text class="fm-vrow-name">{{ v.dept }}</text>
          <text class="fm-vrow-sub">{{ v.date }} · {{ v.patientName }}</text>
        </view>
        <SvgIcon :name="11" color="#c9c9d4" />
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'
import type { Visit } from '@/types/patient'

const fid = ref<string>('')

onLoad((q) => {
  // 取不到就留空：写死一个假家庭 id 会让页面查不到任何档案
  fid.value = (q && q.id) || ''
})

const fam = computed(() => store.family(fid.value))
const visits = computed(() => store.visitsOf(fid.value))

function back(): void {
  uni.navigateBack({ fail: () => uni.reLaunch({ url: '/pages/family/index' }) })
}

function openVisit(v: Visit): void {
  store.setCurrent(v.id)
  if (v.stage === 'done') {
    uni.navigateTo({ url: '/pages/summary/index?id=' + v.id })
  } else if (v.stage === 'pre') {
    uni.navigateTo({ url: '/pages/prepare/card?id=' + v.id })
  } else {
    uni.navigateTo({ url: '/pages/visit/transcribe?id=' + v.id })
  }
}
</script>

<style lang="scss" scoped>
.fm-d-page { display: flex; flex-direction: column; height: 100vh; background: var(--warm); }
.fm-d-nav { flex-shrink: 0; height: 92rpx; display: flex; align-items: center; justify-content: space-between; padding: 0 24rpx; }
.fm-d-back { width: 64rpx; height: 64rpx; display: flex; align-items: center; justify-content: center; }
.fm-d-back .svg-ic { width: 38rpx; height: 38rpx; }
.back-hover { opacity: 0.6; }
.fm-d-title { font-size: 31rpx; font-weight: 800; color: var(--ink); }
.nav-placeholder { width: 64rpx; }
.fm-d-scroll { flex: 1; min-height: 0; }
.fm-d-head { display: flex; flex-direction: column; align-items: center; padding: 26rpx 0 30rpx; }
.fm-d-logo { width: 130rpx; height: 130rpx; border-radius: 34rpx; background: #fff; display: flex; align-items: center; justify-content: center; font-size: 60rpx; }
.fm-d-name { margin-top: 18rpx; font-size: 34rpx; font-weight: 800; color: var(--ink); }
.fm-d-role { margin-top: 8rpx; font-size: 24rpx; color: var(--ink3); }
.fm-d-label { display: block; margin: 18rpx 32rpx 10rpx; font-size: 25rpx; font-weight: 800; color: var(--ink2); }
.fm-mrow { display: flex; align-items: center; gap: 18rpx; background: #fff; margin: 8rpx 32rpx; border-radius: 20rpx; padding: 20rpx 24rpx; }
.fm-mrow-av { width: 68rpx; height: 68rpx; border-radius: 50%; background: #fff0eb; display: flex; align-items: center; justify-content: center; font-size: 28rpx; color: #e8755a; }
.fm-mrow-info { flex: 1; display: flex; flex-direction: column; gap: 6rpx; }
.fm-mrow-name { font-size: 28rpx; font-weight: 700; color: var(--ink); }
.fm-mrow-role { font-size: 23rpx; color: var(--ink3); }
.fm-belong { font-size: 23rpx; color: var(--ink3); }
.fm-vrow { display: flex; align-items: center; gap: 16rpx; background: #fff; margin: 8rpx 32rpx; border-radius: 20rpx; padding: 20rpx 24rpx; }
.fm-vrow-body { flex: 1; display: flex; flex-direction: column; gap: 6rpx; }
.fm-vrow-name {
  display: block; font-size: 27rpx; font-weight: 700; color: var(--ink); }
.fm-vrow-sub {
  display: block; font-size: 23rpx; color: var(--ink3); }
.vrow-hover { opacity: 0.8; }
.fm-v-empty { text-align: center; color: var(--ink3); padding: 30rpx; }
</style>
