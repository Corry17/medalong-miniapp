<script setup lang="ts">
/**
 * 远程陪诊（对应源 HTML #remote-consult-view）。
 * 注意：源文件已删除右上角 WiFi icon 和语音标签，本页同样不含。
 * 保留：当前就诊卡 / 8 节点进度 / 实时转写（说话人A/B、家属悄悄话、AI提醒）/ 悄悄话输入区。
 */
import { ref } from 'vue'

// 悄悄话快捷语点击态（源 HTML quickWhisper 把内容填入输入框）
const whisperText = ref('')

function goBack() {
  uni.navigateBack()
}

function quickWhisper(text: string) {
  whisperText.value = text
}

function sendWhisper() {
  // 源 HTML sendWhisper：演示原型仅清空输入
  whisperText.value = ''
}

function back() {
  uni.navigateBack({ delta: 1 })
}
</script>

<template>
  <view class="page-root">
    <scroll-view scroll-y class="page-scroll">
      <view style="padding: 4rpx 26rpx 12rpx">
        <view class="sub-navbar">
          <button class="sub-back" @click="back">
            <image src="/static/icons/back-ink.svg" mode="aspectFit" style="width: 42rpx; height: 42rpx" />
          </button>
          <text class="sub-title">远程陪诊</text>
          <view class="sub-side" style="display: flex; justify-content: flex-end">
            <view
              style="display: flex; align-items: center; gap: 8rpx; background: #E8F8F1; color: #10B981; padding: 6rpx 18rpx; border-radius: 22rpx; flex-shrink: 0; white-space: nowrap"
            >
              <text style="width: 10rpx; height: 10rpx; border-radius: 50%; background: #10B981; flex-shrink: 0"></text>
              <text style="font-size: 22rpx; font-weight: 600; white-space: nowrap">进行中</text>
            </view>
          </view>
        </view>

        <!-- 当前就诊卡 -->
        <view
          style="background: #fff; border-radius: 24rpx; padding: 20rpx 26rpx; margin-bottom: 16rpx; border: 4rpx solid #FF8C69; display: flex; align-items: center; gap: 22rpx"
        >
          <view
            style="width: 76rpx; height: 76rpx; border-radius: 22rpx; background: #FFF0EB; display: flex; align-items: center; justify-content: center; flex-shrink: 0"
          >
            <image src="/static/icons/heart-green.svg" mode="aspectFit" style="width: 38rpx; height: 38rpx" />
          </view>
          <view style="flex: 1; min-width: 0">
            <view style="display: flex; align-items: center; gap: 12rpx; margin-bottom: 4rpx">
              <text style="font-size: 28rpx; font-weight: 800; color: #1A1A2E">老年医学科</text>
              <view style="display: flex; align-items: center; gap: 6rpx">
                <text style="width: 10rpx; height: 10rpx; border-radius: 50%; background: #10B981"></text>
                <text style="font-size: 20rpx; color: #10B981; font-weight: 700">陪诊中</text>
              </view>
            </view>
            <view style="font-size: 22rpx; color: #5C5C6D">妈 王秀兰 · 张明主任 · 09:30</view>
          </view>
        </view>

        <!-- 进度节点：8 节点，前4完成，第5进行中 -->
        <view style="display: flex; align-items: center; margin-bottom: 18rpx">
          <view class="rc-step done">✓</view><view class="rc-line done"></view>
          <view class="rc-step done">✓</view><view class="rc-line done"></view>
          <view class="rc-step done">✓</view><view class="rc-line done"></view>
          <view class="rc-step done">✓</view><view class="rc-line now"></view>
          <view class="rc-step now">5</view><view class="rc-line"></view>
          <view class="rc-step">6</view><view class="rc-line"></view>
          <view class="rc-step">7</view><view class="rc-line"></view>
          <view class="rc-step">8</view>
        </view>

        <!-- 实时转写头部 -->
        <view style="display: flex; align-items: center; gap: 14rpx; margin-bottom: 12rpx">
          <text style="font-size: 28rpx; font-weight: 700; color: #1A1A2E">实时转写</text>
          <text style="background: #E8F8F1; color: #10B981; padding: 4rpx 16rpx; border-radius: 20rpx; font-size: 20rpx; font-weight: 600">转写正常</text>
          <button
            style="margin-left: auto; background: #FF8C69; color: #fff; border: none; padding: 10rpx 20rpx; border-radius: 20rpx; font-size: 22rpx; font-weight: 600"
          >帮AI确认谁是谁</button>
        </view>

        <!-- 会话流主体 -->
        <view
          style="background: #FAF7F3; border-radius: 28rpx; padding: 20rpx 24rpx; border: 3rpx solid #FFE0D6; margin-bottom: 16rpx"
        >
          <!-- 说话人B -->
          <view style="margin-bottom: 20rpx">
            <view style="display: flex; align-items: center; gap: 10rpx; margin-bottom: 6rpx">
              <text style="background: #FFF0EB; color: #FF8C69; padding: 2rpx 12rpx; border-radius: 12rpx; font-size: 18rpx; font-weight: 600">说话人B</text>
              <text style="font-size: 20rpx; color: #9A9AAB">声纹2 · 待确认</text>
            </view>
            <view style="background: #fff; border-radius: 8rpx 24rpx 24rpx 24rpx; padding: 18rpx 24rpx; font-size: 26rpx; color: #1A1A2E; line-height: 1.55">
              那二甲双胍还吃吗？我吃了胃有点不舒服。
            </view>
          </view>

          <!-- 说话人A -->
          <view style="margin-bottom: 20rpx">
            <view style="display: flex; align-items: center; gap: 10rpx; margin-bottom: 6rpx">
              <text style="background: #FFF0EB; color: #FF8C69; padding: 2rpx 12rpx; border-radius: 12rpx; font-size: 18rpx; font-weight: 600">说话人A</text>
              <text style="font-size: 20rpx; color: #9A9AAB">声纹1 · 待确认</text>
            </view>
            <view style="background: #fff; border-radius: 8rpx 24rpx 24rpx 24rpx; padding: 18rpx 24rpx; font-size: 26rpx; color: #1A1A2E; line-height: 1.55">
              二甲双胍 500mg 早晚随餐吃。头晕、胸闷、说话不清楚要赶紧来医院或打 120。
            </view>
          </view>

          <!-- 家属悄悄话 -->
          <view style="display: flex; justify-content: flex-end; margin-bottom: 20rpx">
            <view style="max-width: 78%">
              <view style="font-size: 20rpx; color: #9A9AAB; margin-bottom: 6rpx; text-align: right">家属 · 悄悄话</view>
              <view style="background: #FFF0EB; border-radius: 24rpx 8rpx 24rpx 24rpx; padding: 18rpx 24rpx; font-size: 26rpx; color: #1A1A2E; line-height: 1.55">
                帮我问问医生下次什么时候复诊
              </view>
            </view>
          </view>

          <!-- AI 提醒 -->
          <view style="display: flex; justify-content: flex-end; margin-bottom: 12rpx">
            <view style="max-width: 78%">
              <view style="font-size: 20rpx; color: #9A9AAB; margin-bottom: 6rpx; text-align: right">玉兔AI 提醒</view>
              <view style="background: #FFF5EB; border: 3rpx solid #ffd9c8; border-radius: 24rpx 8rpx 24rpx 24rpx; padding: 18rpx 24rpx; font-size: 26rpx; color: #1A1A2E; line-height: 1.55">
                已记录：二甲双胍 500mg 早晚随餐，注意头晕胸闷症状
              </view>
            </view>
          </view>

          <!-- 底部信息栏 -->
          <view style="display: flex; align-items: center; justify-content: space-between; padding-top: 12rpx; border-top: 2rpx dashed #FFE0D6">
            <text style="color: #FF8C69; font-size: 22rpx; font-weight: 600">查看全部转写 ›</text>
            <view style="display: flex; align-items: center; gap: 8rpx">
              <text style="width: 10rpx; height: 10rpx; border-radius: 50%; background: #10B981"></text>
              <text style="color: #9A9AAB; font-size: 20rpx">已陪伴 38 分钟</text>
            </view>
          </view>
        </view>

        <!-- 悄悄话输入区 -->
        <view style="margin-bottom: 24rpx">
          <view style="font-size: 22rpx; color: #FF8C69; font-weight: 700; margin-bottom: 12rpx; display: flex; align-items: center; gap: 8rpx">
            <image src="/static/icons/chat-coral.svg" mode="aspectFit" style="width: 26rpx; height: 26rpx" />
            <text>悄悄给妈妈递一句（仅她可见，不发声）</text>
          </view>
          <view style="display: flex; gap: 12rpx; margin-bottom: 12rpx">
            <button class="rc-q" @click="quickWhisper('要不要改药')">要不要改药</button>
            <button class="rc-q" @click="quickWhisper('下次何时复诊')">下次何时复诊</button>
            <button class="rc-q" @click="quickWhisper('还需注意什么')">还需注意什么</button>
          </view>
          <view style="display: flex; gap: 14rpx">
            <input
              v-model="whisperText"
              placeholder="自己写一句…"
              placeholder-class="rc-input-ph"
              style="flex: 1; padding: 18rpx 24rpx; border: 3rpx solid #FFE0D6; border-radius: 20rpx; font-size: 24rpx; background: #FAF7F3"
            />
            <button
              style="padding: 18rpx 36rpx; background: #FF8C69; color: #fff; border: none; border-radius: 20rpx; font-size: 26rpx; font-weight: 700"
              @click="sendWhisper"
            >发送</button>
          </view>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
.rc-input-ph {
  color: $ink-3;
}
</style>
