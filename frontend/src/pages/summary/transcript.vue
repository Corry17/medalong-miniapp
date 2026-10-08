<template>
  <view class="fl-screen">
    <view class="ts-nav">
      <view class="ts-back" hover-class="tap-dim" @click="back">‹</view>
      <text class="ts-brand">就诊原话</text>
      <view class="ts-navact" hover-class="tap-dim" @click="speak">念给我听</view>
    </view>

    <scroll-view class="ts-scroll" scroll-y>
      <view class="ts-trnote">
        这是您和张医生今天的完整谈话，玉兔AI逐句转写。<text class="b">橙色描边</text>的，就是您刚要看的那一段。
      </view>
      <view class="ts-trday">老年医学科 · 张明主任 · 今天 09:42</view>

      <view
        v-for="m in msgs"
        :key="m.id"
        :id="m.id"
        class="ts-msg"
        :class="[m.from === 'me' ? 'p' : 'd', { anchor: anchor === m.id }]"
      >
        <view class="ts-who" :class="{ danger: m.danger }">{{ m.who }}</view>
        <view class="ts-tbub">{{ m.text }}</view>
      </view>

      <view class="ts-trday">— 谈话结束 · 转写全文完 —</view>
    </scroll-view>
  </view>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

interface TrMsg {
  id: string
  from: 'me' | 'doc'
  who: string
  text: string
  danger?: boolean
}

const anchor = ref('')

const msgs: TrMsg[] = [
  { id: 't-reason', from: 'me', who: '王阿姨（您）', text: '张医生好，我这个月来复查。最近早上量血压有点高，150 多，血糖也不太稳，有时候忙起来还忘记吃药。' },
  { id: 't-diagnosis', from: 'doc', who: '张医生', text: '我看了你的记录。血压控制不好，血糖也偏高，用药不规律是主要原因。' },
  { id: 't-askcheck', from: 'me', who: '王阿姨（您）', text: '那要不要做个什么检查呀？' },
  { id: 't-check', from: 'doc', who: '张医生', text: '今天不用额外做检查。你回家以后每天量一下血压、记在本子上，下次复诊带给我看就行。' },
  { id: 't-askmed', from: 'me', who: '王阿姨（您）', text: '那药要不要调一下？' },
  { id: 't-med', from: 'doc', who: '张医生', text: '降压药换成氨氯地平，10 毫克，每天早上吃一次，长期吃不能自己停。二甲双胍 500 毫克，早、晚吃饭的时候各吃一次。' },
  { id: 't-askadvice', from: 'me', who: '王阿姨（您）', text: '吃饭上要注意点啥？' },
  { id: 't-advice', from: 'doc', who: '张医生', text: '吃得清淡一点，盐少放、糖少吃，每天量血压记下来。二甲双胍跟着饭吃，对胃会好一些。' },
  { id: 't-askfollowup', from: 'me', who: '王阿姨（您）', text: '那我下次什么时候来？' },
  { id: 't-followup', from: 'doc', who: '张医生', text: '下个月再来复诊，看看血压血糖控制得怎么样，到时候可能还要复查、调药。' },
  { id: 't-redflag', from: 'doc', who: '张医生 · 重要提醒', text: '记住啊，有不舒服随时来医院。要是头晕得厉害、胸闷、说话不清楚，赶紧来，或者直接打 120。', danger: true }
]

onLoad((q) => {
  if (q && q.anchor) anchor.value = String(q.anchor)
})

function speak(): void {
  uni.showToast({ title: '正在为您朗读全文…', icon: 'none' })
}

function back(): void {
  uni.redirectTo({ url: '/pages/summary/index' })
}
</script>

<style lang="scss" scoped>
.fl-screen {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.ts-nav {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
}
.ts-back {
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
.ts-brand {
  font-size: 36rpx;
  font-weight: 800;
  color: var(--ink);
}
.ts-navact {
  margin-left: auto;
  color: var(--coral, #ff8c69);
  font-size: 28rpx;
  font-weight: 800;
  padding: 12rpx;
}
.ts-scroll {
  flex: 1;
  min-height: 0;
  padding: 0 32rpx 48rpx;
}
.ts-trnote {
  background: #fff;
  border-radius: 24rpx;
  padding: 24rpx 28rpx;
  font-size: 26rpx;
  color: var(--ink2);
  line-height: 1.6;
  margin-bottom: 12rpx;
  box-shadow: 0 4rpx 14rpx rgba(60, 40, 20, 0.05);
}
.ts-trnote .b {
  color: #e8755a;
  font-weight: 800;
}
.ts-trday {
  text-align: center;
  font-size: 24rpx;
  color: var(--ink3);
  margin: 28rpx 0;
  font-weight: 700;
}
.ts-msg {
  max-width: 92%;
  margin-bottom: 26rpx;
}
.ts-msg.p {
  margin-right: auto;
}
.ts-msg.d {
  margin-left: auto;
  text-align: right;
}
.ts-who {
  font-size: 24rpx;
  font-weight: 800;
  color: var(--ink3);
  margin-bottom: 8rpx;
}
.ts-who.danger {
  color: #e53e3e;
}
.ts-tbub {
  font-size: 30rpx;
  line-height: 1.6;
  padding: 24rpx 28rpx;
  border-radius: 32rpx;
  text-align: left;
}
.ts-msg.p .ts-tbub {
  background: #fff;
  color: var(--ink);
  border-bottom-left-radius: 10rpx;
  box-shadow: 0 4rpx 12rpx rgba(60, 40, 20, 0.06);
}
.ts-msg.d .ts-tbub {
  background: var(--coral-bg, #ffede8);
  color: var(--ink);
  border-bottom-right-radius: 10rpx;
}
.ts-msg.anchor .ts-tbub {
  outline: 5rpx solid var(--coral, #ff8c69);
  outline-offset: 4rpx;
}
.tap-dim {
  opacity: 0.85;
}
</style>
