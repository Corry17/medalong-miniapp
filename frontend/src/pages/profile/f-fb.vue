<script setup lang="ts">
/**
 * 玉兔AI 说得不对？（对应源 HTML #me-fb-view）。
 * 引导说明 + 8月15日就诊摘要问题卡 + 问题分类 chips（可多选）
 * + 补充说明 textarea + 提交纠正（提交后变绿色「✓ 已收到…」1.2 秒后返回）。
 */
import { reactive, ref } from 'vue'

const tags = ['药名/剂量记错', '说话人认错了', '医嘱理解反了', '诊断标签不对', '其他']
const picked = reactive<boolean[]>([false, false, false, false, false])
const note = ref('')
const submitted = ref(false)

function back() {
  uni.navigateBack({ delta: 1 })
}

function toggleTag(i: number) {
  picked[i] = !picked[i]
}

function submit() {
  submitted.value = true
  setTimeout(() => {
    uni.navigateBack({ delta: 1 })
  }, 1200)
}
</script>

<template>
  <view class="page-root">
    <scroll-view scroll-y class="page-scroll">
      <view class="fb-wrap">
        <view class="sub-navbar fb-navbar">
          <button class="sub-back fb-back-btn" @click="back">
            <image src="/static/icons/back-ink.svg" mode="aspectFit" class="fb-back-ic" />
          </button>
          <text class="sub-title fb-brand">玉兔AI 说得不对？</text>
        </view>

        <view class="fb-lead">选一条有问题的记录，告诉我们哪里不对，玉兔会越用越准。</view>

        <!-- 问题记录卡 -->
        <view class="fb-record">
          <view class="fb-record-date">8月15日 · 就诊摘要</view>
          <view class="fb-record-txt">记录为「氨氯地平 5mg 每天两次」，实际是每天一次</view>
        </view>

        <!-- 问题分类 -->
        <view class="fb-type-card">
          <view class="fb-type-h">问题出在哪？</view>
          <view class="fb-chips">
            <button
              v-for="(t, i) in tags"
              :key="t"
              class="fb-chip"
              :class="{ on: picked[i] }"
              @click="toggleTag(i)"
            >{{ t }}</button>
          </view>
          <textarea
            v-model="note"
            class="fb-textarea"
            placeholder-class="fb-textarea-ph"
            placeholder="补充说明正确的内容…（选填）"
          />
        </view>

        <button v-if="!submitted" class="fb-submit" @click="submit">提交纠正</button>
        <button v-else class="fb-submit fb-submit-done" disabled>✓ 已收到，我们会尽快核对</button>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped lang="scss">
.fb-wrap {
  padding: 16rpx 26rpx 12rpx;
}

.fb-navbar {
  padding: 4rpx 4rpx 16rpx;
}

.fb-back-btn {
  width: 72rpx;
  height: 72rpx;
  border-radius: 22rpx;
}

.fb-back-ic {
  width: 42rpx;
  height: 42rpx;
}

.fb-brand {
  font-size: 36rpx;
}

.fb-lead {
  font-size: 24rpx;
  color: #5c5c6d;
  padding: 4rpx 4rpx 18rpx;
  line-height: 1.6;
}

.fb-record {
  background: #fff;
  border-radius: 24rpx;
  padding: 26rpx 30rpx;
  margin-bottom: 18rpx;
}

.fb-record-date {
  font-size: 22rpx;
  color: #9a9aab;
  margin-bottom: 10rpx;
}

.fb-record-txt {
  font-size: 26rpx;
  color: #1a1a2e;
  line-height: 1.6;
}

.fb-type-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 28rpx 30rpx;
  margin-bottom: 20rpx;
}

.fb-type-h {
  font-size: 26rpx;
  font-weight: 800;
  color: #1a1a2e;
  margin-bottom: 20rpx;
}

.fb-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
}

.fb-chip {
  background: #faf7f3;
  color: #5e5760;
  border: 3rpx solid #e6ded4;
  border-radius: 16rpx;
  padding: 12rpx 22rpx;
  font-size: 24rpx;
  font-weight: 600;
  line-height: 1.3;
}

.fb-chip::after {
  border: none;
}

.fb-chip.on {
  background: #fff0eb;
  color: #ff8c69;
  border-color: #ff8c69;
}

.fb-textarea {
  width: 100%;
  margin-top: 22rpx;
  border: 3rpx solid #e6ded4;
  border-radius: 22rpx;
  padding: 20rpx 24rpx;
  font-size: 24rpx;
  min-height: 136rpx;
  background: #faf7f3;
  box-sizing: border-box;
}

.fb-textarea-ph {
  color: #9a9aab;
}

.fb-submit {
  width: 100%;
  background: #ff8c69;
  color: #fff;
  border: none;
  border-radius: 26rpx;
  padding: 26rpx;
  font-size: 28rpx;
  font-weight: 700;
}

.fb-submit::after {
  border: none;
}

.fb-submit-done {
  background: #10b981;
}
</style>
