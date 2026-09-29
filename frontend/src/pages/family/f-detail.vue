<script setup lang="ts">
/**
 * 家庭详情（对应源 HTML #family-detail-view，标题「家庭详情」）。
 * 珊瑚渐变家庭信息卡（爸妈家 / 3位家人·本月2次就诊 / 成员标签）
 * + 邀请家人/朋友 + 本月就诊 3 条 + 家庭数据 3 入口（我的家人/就诊记录/家庭健康档案）
 * + 底部归属说明。
 */
function back() {
  uni.navigateBack({ delta: 1 })
}

function invite() {
  uni.showToast({ title: '邀请家人/朋友功能开发中', icon: 'none' })
}
</script>

<template>
  <view class="page-root">
    <scroll-view scroll-y class="page-scroll">
      <view class="fd-wrap">
        <view class="sub-navbar fd-navbar">
          <button class="sub-back fd-back-btn" @click="back">
            <image src="/static/icons/back-ink.svg" mode="aspectFit" class="fd-back-ic" />
          </button>
          <text class="sub-title fd-brand">家庭详情</text>
        </view>

        <!-- 家庭信息卡 -->
        <view class="fd-hero">
          <view class="fd-hero-name">爸妈家</view>
          <view class="fd-hero-count">3 位家人 · 本月 2 次就诊</view>
          <view class="fd-hero-tags">
            <text class="fd-hero-tag">👩 王秀兰（母亲）</text>
            <text class="fd-hero-tag">👨 王建国（父亲）</text>
            <text class="fd-hero-tag">👶 王小明（弟弟）</text>
          </view>
        </view>

        <!-- 邀请家人/朋友 -->
        <button class="fd-invite" hover-class="fd-invite-hover" @click="invite">
          <image src="/static/icons/userplus-coral.svg" mode="aspectFit" class="fd-invite-ic" />
          <text>邀请家人/朋友</text>
        </button>

        <!-- 本月就诊 -->
        <view class="fd-section-h">本月就诊</view>

        <view class="fd-card">
          <view class="fd-visit-h">
            <view class="fd-date fd-date-coral">9/16</view>
            <view class="fd-visit-body">
              <view class="fd-visit-name">王秀兰 · 老年医学科</view>
              <view class="fd-visit-sub">张明主任 · 09:30</view>
            </view>
            <text class="fd-pill fd-pill-coral">明天</text>
          </view>
          <view class="fd-visit-desc">年度体检报告解读，重点关注血压指标</view>
        </view>

        <view class="fd-card">
          <view class="fd-visit-h">
            <view class="fd-date fd-date-gray">9/16</view>
            <view class="fd-visit-body">
              <view class="fd-visit-name">王建国 · 心内科</view>
              <view class="fd-visit-sub">李华主任 · 16:30</view>
            </view>
            <text class="fd-pill fd-pill-gray">已设提醒</text>
          </view>
          <view class="fd-visit-desc">高血压随访，调整用药方案</view>
        </view>

        <view class="fd-card">
          <view class="fd-visit-h">
            <view class="fd-date fd-date-gray">9/23</view>
            <view class="fd-visit-body">
              <view class="fd-visit-name">王秀兰 · 骨科</view>
              <view class="fd-visit-sub">赵强主任 · 14:00</view>
            </view>
            <text class="fd-pill fd-pill-gray">待确认</text>
          </view>
          <view class="fd-visit-desc">膝关节复查，X 光片评估</view>
        </view>

        <!-- 家庭数据 -->
        <view class="fd-section-h fd-section-mt">家庭数据</view>

        <view class="fd-card fd-entry">
          <view class="fd-entry-ic fd-entry-ic-coral">
            <image src="/static/icons/users-coral.svg" mode="aspectFit" class="fd-entry-inside" />
          </view>
          <view class="fd-entry-body">
            <view class="fd-entry-name">我的家人</view>
            <view class="fd-entry-sub">王秀兰等 3 位家庭成员</view>
          </view>
          <image src="/static/icons/chevron-gray.svg" mode="aspectFit" class="fd-chevron" />
        </view>

        <view class="fd-card fd-entry">
          <view class="fd-entry-ic fd-entry-ic-blue">
            <image src="/static/icons/calendar-blue.svg" mode="aspectFit" class="fd-entry-inside" />
          </view>
          <view class="fd-entry-body">
            <view class="fd-entry-name">就诊记录</view>
            <view class="fd-entry-sub">最近 9月16日 · 2 个科室</view>
          </view>
          <image src="/static/icons/chevron-gray.svg" mode="aspectFit" class="fd-chevron" />
        </view>

        <view class="fd-card fd-entry">
          <view class="fd-entry-ic fd-entry-ic-green">
            <image src="/static/icons/heart-green.svg" mode="aspectFit" class="fd-entry-inside" />
          </view>
          <view class="fd-entry-body">
            <view class="fd-entry-name">家庭健康档案</view>
            <view class="fd-entry-sub">按家庭成员区分</view>
          </view>
          <image src="/static/icons/chevron-gray.svg" mode="aspectFit" class="fd-chevron" />
        </view>

        <view class="fd-foot">就诊记录归属家庭空间，家庭成员共同可见</view>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
.fd-wrap {
  padding: 8rpx 26rpx 12rpx;
}

.fd-navbar {
  padding: 4rpx 0 8rpx;
}

.fd-back-btn {
  width: 80rpx;
  height: 80rpx;
  border-radius: 24rpx;
}

.fd-back-ic {
  width: 48rpx;
  height: 48rpx;
}

.fd-brand {
  font-size: 34rpx;
}

.fd-hero {
  background: linear-gradient(135deg, #ff8c69, #f5603d);
  border-radius: 32rpx;
  padding: 36rpx;
  color: #fff;
  margin-bottom: 32rpx;
}

.fd-hero-name {
  font-size: 34rpx;
  font-weight: 700;
  margin-bottom: 8rpx;
}

.fd-hero-count {
  font-size: 24rpx;
  opacity: 0.9;
}

.fd-hero-tags {
  display: flex;
  gap: 12rpx;
  margin-top: 24rpx;
  flex-wrap: wrap;
}

.fd-hero-tag {
  background: rgba(255, 255, 255, 0.25);
  padding: 6rpx 20rpx;
  border-radius: 24rpx;
  font-size: 22rpx;
}

.fd-invite {
  width: 100%;
  padding: 28rpx;
  background: #ff8c69;
  color: #fff;
  border: none;
  border-radius: 28rpx;
  font-size: 28rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  margin-bottom: 32rpx;
}

.fd-invite::after {
  border: none;
}

.fd-invite-hover {
  opacity: 0.88;
}

.fd-invite-ic {
  width: 36rpx;
  height: 36rpx;
}

.fd-section-h {
  font-size: 30rpx;
  font-weight: 700;
  color: #1a1410;
  margin-bottom: 24rpx;
}

.fd-section-mt {
  margin-top: 40rpx;
}

.fd-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 24rpx 28rpx;
  margin-bottom: 16rpx;
}

.fd-visit-h {
  display: flex;
  align-items: center;
  gap: 20rpx;
  margin-bottom: 12rpx;
}

.fd-date {
  width: 90rpx;
  font-size: 24rpx;
  font-weight: 700;
}

.fd-date-coral {
  color: #ff8c69;
}

.fd-date-gray {
  color: #a79e97;
}

.fd-visit-body {
  flex: 1;
  min-width: 0;
}

.fd-visit-name {
  font-size: 28rpx;
  font-weight: 700;
  color: #1a1410;
}

.fd-visit-sub {
  font-size: 22rpx;
  color: #6b625b;
  margin-top: 4rpx;
}

.fd-pill {
  padding: 6rpx 16rpx;
  border-radius: 20rpx;
  font-size: 22rpx;
}

.fd-pill-coral {
  background: #ffede8;
  color: #ff8c69;
}

.fd-pill-gray {
  background: #f0f0f0;
  color: #a79e97;
}

.fd-visit-desc {
  font-size: 22rpx;
  color: #6b625b;
  padding-left: 110rpx;
  line-height: 1.5;
}

.fd-entry {
  display: flex;
  align-items: center;
  gap: 28rpx;
  padding: 28rpx 32rpx;
}

.fd-entry-ic {
  width: 72rpx;
  height: 72rpx;
  border-radius: 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.fd-entry-ic-coral {
  background: #ffede8;
}

.fd-entry-ic-blue {
  background: #ebf5ff;
}

.fd-entry-ic-green {
  background: #e8f8f1;
}

.fd-entry-inside {
  width: 36rpx;
  height: 36rpx;
}

.fd-entry-body {
  flex: 1;
  min-width: 0;
}

.fd-entry-name {
  font-size: 28rpx;
  font-weight: 700;
  color: #1a1410;
}

.fd-entry-sub {
  font-size: 22rpx;
  color: #6b625b;
  margin-top: 4rpx;
}

.fd-chevron {
  width: 32rpx;
  height: 32rpx;
}

.fd-foot {
  text-align: center;
  font-size: 22rpx;
  color: #a79e97;
  padding: 20rpx 0 8rpx;
}
</style>
