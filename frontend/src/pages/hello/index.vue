<script setup lang="ts">
import { ref } from 'vue'

import { fetchHello, fetchWhoAmI } from '@/api/hello'
import { API_MODE } from '@/utils/env'

const result = ref('')
const loading = ref('')

async function run(name: string, task: () => Promise<string>) {
  loading.value = name
  try {
    result.value = await task()
  } catch (err) {
    result.value = ''
    uni.showToast({ title: (err as Error).message, icon: 'none', duration: 2500 })
  } finally {
    loading.value = ''
  }
}

function onTapHello() {
  return run('hello', async () => (await fetchHello()).text)
}

function onTapWhoAmI() {
  return run('whoami', async () => {
    const data = await fetchWhoAmI()
    return data.from_wx_cloud
      ? `云托管免鉴权生效，openid=${data.openid}，来源 ${data.source}`
      : '未走云托管调用（直连模式下没有 openid 注入，属正常）'
  })
}

function goSpike() {
  uni.navigateTo({ url: '/pages/spike/index' })
}
</script>

<template>
  <view class="page">
    <text class="title">接口联调</text>
    <text class="desc">当前模式：{{ API_MODE }}</text>

    <button class="btn" type="primary" :loading="loading === 'hello'" @tap="onTapHello">
      调用 GET /api/v1/hello
    </button>
    <button class="btn" :loading="loading === 'whoami'" @tap="onTapWhoAmI">
      验证云托管免鉴权
    </button>

    <textarea
      class="result"
      :value="result"
      placeholder="接口返回内容会显示在这里"
      disabled
      auto-height
    />

    <button class="btn link" plain @tap="goSpike">去长连接压测页</button>
  </view>
</template>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  padding: 48rpx 40rpx;
}

.title {
  font-size: 44rpx;
  font-weight: 600;
  color: #1f2329;
}

.desc {
  margin-top: 16rpx;
  font-size: 28rpx;
  color: #8a9099;
}

.btn {
  margin-top: 32rpx;
  height: 96rpx;
  line-height: 96rpx;
  font-size: 34rpx;
}

.btn.link {
  margin-top: 48rpx;
  font-size: 30rpx;
}

.result {
  margin-top: 40rpx;
  min-height: 160rpx;
  padding: 24rpx;
  box-sizing: border-box;
  width: 100%;
  font-size: 32rpx;
  color: #1f2329;
  background-color: #ffffff;
  border: 1rpx solid #e5e6eb;
  border-radius: 16rpx;
}
</style>
