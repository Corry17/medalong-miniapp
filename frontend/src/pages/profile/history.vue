<template>
  <view class="hs-page">
    <view class="hs-nav">
      <view class="hs-back" hover-class="tap-dim" @click="back">‹</view>
      <text class="hs-brand">看病结束</text>
    </view>

    <scroll-view class="hs-scroll" scroll-y>
      <view class="hs-title">就诊摘要</view>

      <!-- 最近一次摘要卡 -->
      <view class="sc-card">
        <view class="sc-top">
          <text class="sc-title">9月6日 · 老年医学科复诊</text>
          <text class="sc-tag">有摘要</text>
        </view>
        <view class="sc-meta">张明主任 · 三甲医院 · 门诊3楼<text class="br"></text>女儿小敏已同步收到这份摘要</view>
        <view class="sc-lines">
          <view v-for="(l, i) in lines" :key="i" class="sc-line">
            <text class="sc-ic">{{ icons[i] }}</text>
            <text class="sc-x">{{ l }}</text>
          </view>
        </view>
      </view>

      <!-- 历史就诊 -->
      <view class="hs-seg">历史就诊</view>
      <view class="hs-card">
        <view
          v-for="h in history"
          :key="h.title"
          class="hist-item"
          hover-class="item-hover"
          @click="openHistory(h)"
        >
          <view class="hist-ic">📋</view>
          <view class="hist-info">
            <text class="hist-title">{{ h.title }}</text>
            <text class="hist-sub">{{ h.sub }}</text>
          </view>
          <text class="sc-tag">有摘要</text>
          <text class="hist-arrow">›</text>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
const icons = ['✓', '✎', '📅']

const lines = [
  '血压控制得可以，继续现在的药量，在家多量几次记下来。',
  '二甲双胍 改到饭后吃，胃不舒服会减轻；不舒服的问题下次复诊再说。',
  '2 周后（9月20日左右）复查血压血糖，空腹来，带好记录本。'
]

const history = [
  { title: '8月23日 · 老年医学科复诊', sub: '张明主任 · 三甲医院' },
  { title: '7月15日 · 心内科复诊', sub: '李芳主任 · 三甲医院' }
]

function openHistory(h: { title: string }): void {
  uni.showToast({ title: '打开 ' + h.title.split(' · ')[0] + ' 摘要', icon: 'none' })
}

function back(): void {
  uni.navigateBack({ delta: 1 })
}
</script>

<style lang="scss" scoped>
.hs-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.hs-nav {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
}
.hs-back {
  width: 76rpx;
  height: 76rpx;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 4rpx 12rpx rgba(60, 40, 20, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--ink);
  font-size: 44rpx;
  font-weight: 300;
  flex-shrink: 0;
}
.hs-brand {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
}
.hs-scroll {
  flex: 1;
  min-height: 0;
  padding: 8rpx 32rpx 56rpx;
}
.hs-title {
  font-size: 40rpx;
  font-weight: 900;
  color: var(--ink);
  margin: 8rpx 8rpx 22rpx;
}
.sc-card {
  background: #fff;
  border-radius: 36rpx;
  padding: 32rpx;
  box-shadow: 0 4rpx 14rpx rgba(60, 40, 20, 0.05);
}
.sc-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
  margin-bottom: 14rpx;
}
.sc-title {
  font-size: 31rpx;
  font-weight: 800;
  color: var(--ink);
}
.sc-tag {
  font-size: 21rpx;
  font-weight: 700;
  color: #2e9e66;
  background: #e7f8ef;
  border-radius: 14rpx;
  padding: 6rpx 16rpx;
  flex-shrink: 0;
}
.sc-meta {
  font-size: 25rpx;
  color: var(--ink3);
  line-height: 1.6;
}
.br {
  display: block;
}
.sc-lines {
  margin-top: 22rpx;
  background: #faf6f2;
  border-radius: 24rpx;
  padding: 24rpx;
}
.sc-line {
  display: flex;
  align-items: flex-start;
  gap: 18rpx;
  margin-bottom: 18rpx;
}
.sc-line:last-child {
  margin-bottom: 0;
}
.sc-ic {
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  background: var(--coral-bg, #ffede8);
  color: #e8755a;
  font-size: 24rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.sc-x {
  flex: 1;
  font-size: 27rpx;
  line-height: 1.6;
  color: var(--ink);
}
.hs-seg {
  font-size: 26rpx;
  font-weight: 800;
  color: var(--ink3);
  margin: 36rpx 8rpx 18rpx;
}
.hs-card {
  background: #fff;
  border-radius: 36rpx;
  box-shadow: 0 4rpx 14rpx rgba(60, 40, 20, 0.05);
  overflow: hidden;
}
.hist-item {
  display: flex;
  align-items: center;
  gap: 24rpx;
  padding: 28rpx 32rpx;
  border-bottom: 2rpx solid #f6f1ec;
}
.hist-item:last-child {
  border-bottom: none;
}
.item-hover {
  background: #faf7f3;
}
.hist-ic {
  width: 72rpx;
  height: 72rpx;
  border-radius: 22rpx;
  background: var(--coral-bg, #ffede8);
  font-size: 34rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.hist-info {
  flex: 1;
  min-width: 0;
}
.hist-title {
  display: block;
  font-size: 29rpx;
  font-weight: 700;
  color: var(--ink);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.hist-sub {
  display: block;
  font-size: 24rpx;
  color: var(--ink3);
  margin-top: 6rpx;
}
.hist-arrow {
  color: var(--ink3);
  font-size: 38rpx;
  font-weight: 300;
  flex-shrink: 0;
}
.tap-dim {
  opacity: 0.85;
}
</style>
