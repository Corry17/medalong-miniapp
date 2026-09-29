<template>
  <view class="fl-screen">
    <view class="fl-nav">
      <view class="fl-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="fl-brand">就诊卡</text>
      <view class="fl-nav-act" hover-class="act-hover" @click="goTranscribe">跳过 →</view>
    </view>

    <scroll-view class="fl-scroll" scroll-y>
      <view class="fl-card">
        <view class="fl-chiefcard">
          <text class="chief-label">给医生看的就诊卡</text>
          <view class="chief-rows">
            <view class="chief-row"><text class="chief-k">主要不适</text><text class="chief-v">夜间心慌、睡眠差约两周；快走后胸闷</text></view>
            <view class="chief-row"><text class="chief-k">持续时间</text><text class="chief-v">约 2 周</text></view>
            <view class="chief-row"><text class="chief-k">既往情况</text><text class="chief-v">高血压，长期服药</text></view>
            <view class="chief-row"><text class="chief-k">正在用药</text><text class="chief-v">氨氯地平</text></view>
          </view>
        </view>

        <view class="fl-fold open">
          <view class="fhead">
            <text class="fno">1</text>
            <text class="flab">原话片段</text>
            <text class="fchev">▲</text>
          </view>
          <view class="fbody">
            <text class="fl-quote">“晚上心里发慌，躺半天睡不着，有两个星期了。”</text>
            <text class="fl-quote">“走路一快，胸口这块有点闷，歇会儿就好。”</text>
          </view>
        </view>

        <view class="fl-vs-hero">
          <text class="vs-h">这张卡会同步给</text>
          <view class="fl-vs-line">
            <view class="fl-vs-who patient">
              <text class="who-av">我</text><text class="who-name">{{ user.nick }}</text><text class="who-tag">本人</text>
            </view>
            <view class="fl-vs-who fam">
              <text class="who-av">家</text><text class="who-name">同家庭家人</text><text class="who-tag">守护</text>
            </view>
          </view>
        </view>

        <view class="fl-famnote">家人在自己手机上也能看到这张卡，进诊室前可以再帮你核对一遍。</view>
      </view>
    </scroll-view>

    <view class="fl-recbar">
      <view class="fl-btn p" hover-class="btn-hover" @click="goTranscribe">进诊室，开始同步</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'

const user = computed(() => store.state.user)

function back(): void {
  uni.redirectTo({ url: '/pages/prepare/chief' })
}
function goTranscribe(): void {
  store.markChief(store.state.currentId ?? '')
  uni.redirectTo({ url: '/pages/visit/transcribe' })
}
</script>

<style lang="scss" scoped>
.fl-screen {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.fl-nav {
  flex-shrink: 0;
  height: 92rpx;
  display: flex;
  align-items: center;
  padding: 0 24rpx;
  gap: 18rpx;
}
.fl-back {
  width: 60rpx;
  height: 60rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.fl-back .svg-ic {
  width: 38rpx;
  height: 38rpx;
}
.back-hover {
  opacity: 0.6;
}
.fl-brand {
  font-size: 30rpx;
  font-weight: 800;
  color: var(--ink);
}
.fl-nav-act {
  margin-left: auto;
  font-size: 26rpx;
  color: #ff8c69;
}
.act-hover {
  opacity: 0.6;
}
.fl-scroll {
  flex: 1;
  min-height: 0;
}
.fl-card {
  margin: 8rpx 28rpx 24rpx;
}
.fl-chiefcard {
  background: linear-gradient(150deg, #fff, #fff7f4);
  border: 2rpx solid #ffe4da;
  border-radius: 26rpx;
  padding: 26rpx;
}
.chief-label {
  font-size: 24rpx;
  color: #e8755a;
  font-weight: 700;
}
.chief-rows {
  margin-top: 14rpx;
}
.chief-row {
  padding: 16rpx 0;
  border-bottom: 2rpx solid #ffede6;
  display: flex;
  gap: 20rpx;
}
.chief-row:last-child {
  border-bottom: none;
}
.chief-k {
  width: 140rpx;
  font-size: 25rpx;
  color: var(--ink3);
  flex-shrink: 0;
}
.chief-v {
  flex: 1;
  font-size: 27rpx;
  color: var(--ink);
  line-height: 1.5;
}
.fl-fold {
  margin-top: 20rpx;
  background: #fff;
  border-radius: 24rpx;
  padding: 0 24rpx;
}
.fhead {
  display: flex;
  align-items: center;
  gap: 14rpx;
  padding: 24rpx 0;
}
.fno {
  width: 40rpx;
  height: 40rpx;
  border-radius: 12rpx;
  background: #fff0eb;
  color: #ff8c69;
  font-size: 22rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.flab {
  font-size: 27rpx;
  font-weight: 700;
  color: var(--ink);
}
.fchev {
  margin-left: auto;
  font-size: 24rpx;
  color: var(--ink3);
}
.fbody {
  padding-bottom: 22rpx;
  display: flex;
  flex-direction: column;
  gap: 12rpx;
}
.fl-quote {
  font-size: 26rpx;
  color: var(--ink2);
  line-height: 1.55;
  background: #faf8f5;
  border-radius: 14rpx;
  padding: 16rpx 20rpx;
}
.fl-vs-hero {
  margin-top: 26rpx;
  text-align: center;
}
.vs-h {
  font-size: 25rpx;
  color: var(--ink3);
}
.fl-vs-line {
  display: flex;
  gap: 20rpx;
  margin-top: 18rpx;
}
.fl-vs-who {
  flex: 1;
  border-radius: 22rpx;
  padding: 22rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}
.fl-vs-who.patient {
  background: #fff0eb;
}
.fl-vs-who.fam {
  background: #f0f7ff;
}
.who-av {
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 26rpx;
}
.who-name {
  font-size: 26rpx;
  font-weight: 800;
  color: var(--ink);
}
.who-tag {
  font-size: 21rpx;
  color: var(--ink3);
}
.fl-famnote {
  margin-top: 18rpx;
  text-align: center;
  font-size: 23rpx;
  color: var(--ink3);
  line-height: 1.5;
}
.fl-recbar {
  flex-shrink: 0;
  padding: 14rpx 28rpx calc(20rpx + env(safe-area-inset-bottom));
  background: #fff;
  border-top: 2rpx solid #f4f1ec;
}
.fl-btn {
  height: 92rpx;
  border-radius: 46rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 29rpx;
  font-weight: 700;
}
.fl-btn.p {
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
}
.btn-hover {
  opacity: 0.85;
}
</style>
