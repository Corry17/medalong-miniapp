<script setup lang="ts">
/**
 * 操作记录（对应源 HTML #me-log-view）。
 * 一条卡片内四条操作：确认吃药（珊瑚对勾）/ 纠正摘要（琥珀编辑）
 * / 玉兔AI 生成就诊摘要（蓝色眼睛）/ 王建国加入「爸妈家」（绿色人像）。
 */
const rows = [
  {
    icon: '/static/icons/check-coral-small.svg',
    bg: '#FFEDE8',
    title: '王秀兰 确认了吃药',
    sub: '氨氯地平 · 今早那次',
    time: '08:12',
  },
  {
    icon: '/static/icons/edit-amber-small.svg',
    bg: '#FFF3D6',
    title: '小敏 纠正了摘要',
    sub: '氨氯地平改为每天 1 次',
    time: '昨天 20:31',
  },
  {
    icon: '/static/icons/eye-blue-small.svg',
    bg: '#EBF5FF',
    title: '玉兔AI 生成就诊摘要',
    sub: '老年医学科 · 8月15日',
    time: '8/15 10:02',
  },
  {
    icon: '/static/icons/user-green-small.svg',
    bg: '#E8F8F1',
    title: '王建国 加入了「爸妈家」',
    sub: '家属成员',
    time: '8/10',
  },
]

function back() {
  uni.navigateBack({ delta: 1 })
}
</script>

<template>
  <view class="page-root">
    <scroll-view scroll-y class="page-scroll">
      <view class="log-wrap">
        <view class="sub-navbar log-navbar">
          <button class="sub-back log-back-btn" @click="back">
            <image src="/static/icons/back-ink.svg" mode="aspectFit" class="log-back-ic" />
          </button>
          <text class="sub-title log-brand">操作记录</text>
        </view>

        <view class="log-card">
          <view v-for="(r, i) in rows" :key="i" class="log-row" :class="{ last: i === rows.length - 1 }">
            <view class="log-dot" :style="{ background: r.bg }">
              <image :src="r.icon" mode="aspectFit" class="log-dot-ic" />
            </view>
            <view class="log-body">
              <view class="log-title">{{ r.title }}</view>
              <view class="log-sub">{{ r.sub }}</view>
            </view>
            <text class="log-time">{{ r.time }}</text>
          </view>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
.log-wrap {
  padding: 16rpx 26rpx 12rpx;
}

.log-navbar {
  padding: 4rpx 4rpx 16rpx;
}

.log-back-btn {
  width: 72rpx;
  height: 72rpx;
  border-radius: 22rpx;
}

.log-back-ic {
  width: 42rpx;
  height: 42rpx;
}

.log-brand {
  font-size: 36rpx;
}

.log-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 6rpx 30rpx;
}

.log-row {
  display: flex;
  align-items: center;
  padding: 24rpx 0;
  border-bottom: 2rpx solid #f0e9e1;
}

.log-row.last {
  border-bottom: none;
}

.log-dot {
  width: 52rpx;
  height: 52rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 20rpx;
  flex-shrink: 0;
}

.log-dot-ic {
  width: 28rpx;
  height: 28rpx;
}

.log-body {
  flex: 1;
  min-width: 0;
}

.log-title {
  font-size: 24rpx;
  font-weight: 700;
  color: #1a1410;
}

.log-sub {
  font-size: 22rpx;
  color: #a79e97;
  margin-top: 4rpx;
}

.log-time {
  font-size: 20rpx;
  color: #a79e97;
  margin-left: 12rpx;
  flex-shrink: 0;
}
</style>
