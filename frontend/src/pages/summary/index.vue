<template>
  <view class="fl-screen">
    <view class="fl-nav">
      <view class="fl-back" hover-class="back-hover" @click="back">
        <SvgIcon :name="2" color="#5c5c6d" />
      </view>
      <text class="fl-brand">大白话摘要</text>
      <view class="fl-nav-act" hover-class="act-hover" @click="goTranscript">看转写原文</view>
    </view>

    <scroll-view class="fl-scroll" scroll-y>
      <view class="fl-sumhead">
        <text class="sumhead-dept">{{ summaryVisit ? summaryVisit.dept : '老年医学科' }}</text>
        <text class="sumhead-meta">{{ summaryVisit ? summaryVisit.date + ' · ' + summaryVisit.doctor : '' }}</text>
        <view class="fl-confirmed-badge">
          <SvgIcon :name="4" color="#fff" />
          <text class="cb-txt">已按本次诊室内容核对</text>
        </view>
      </view>

      <view class="fl-card">
        <text class="sum-sec">医生说了啥（大白话）</text>
        <view v-for="(p, i) in paragraphs" :key="i" class="sum-p">{{ p }}</view>

        <text class="sum-sec">药怎么吃</text>
        <view v-for="(m, i) in meds" :key="i" class="med-card">
          <view class="med-card-top">
            <text class="med-name">{{ m.name }} {{ m.dose }}</text>
            <text class="med-confirmed">{{ m.confirmed ? '✓ 已确认' : '' }}</text>
          </view>
          <text class="med-freq">{{ m.freq }}</text>
          <text v-if="m.note" class="med-note">{{ m.note }}</text>
          <view class="med-src">来源：{{ summaryVisit ? summaryVisit.date + ' ' + summaryVisit.doctor : '' }}</view>
        </view>

        <text class="sum-sec">下次什么时候来</text>
        <view class="follow-card">下月同日复诊，空腹复查血糖、糖化血红蛋白。</view>

        <view class="fl-fold open">
          <view class="fhead" @click="foldOpen = !foldOpen">
            <text class="flab">对应诊室原话</text>
            <text class="fchev">{{ foldOpen ? '▲' : '▼' }}</text>
          </view>
          <view v-if="foldOpen" class="fbody">
            <text class="fl-quote">“氨氯地平加到 10 毫克，一天一次，早上吃。”</text>
            <text class="fl-quote">“二甲双胍饭后吃，对胃刺激小一点。”</text>
          </view>
        </view>

        <view class="fl-unq">
          <text class="unq-label">拿不准的地方</text>
          <text class="unq-txt">没有听不清的内容；如与医嘱不一致，以医生当面交代为准。</text>
        </view>
        <view class="fl-lowconf">低置信度内容会高亮 + 标出处，绝不偷偷替你做主。</view>

        <view class="fl-revision">
          <text class="revision-label">修订记录</text>
          <view class="fl-trnote">初版由系统生成，无人工改动。</view>
        </view>
      </view>
    </scroll-view>

    <view class="fl-recbar">
      <view class="fl-optgrid">
        <view class="fl-opt" hover-class="opt-hover" @click="shareFamily">同步给家人</view>
        <view class="fl-opt" :class="{ picked: saveOk }" hover-class="opt-hover" @click="saveRemind">存成提醒</view>
      </view>
      <view class="fl-btn p" hover-class="btn-hover" @click="finish">完成，回到首页</view>
    </view>

    <!-- 结束确认弹层 -->
    <view v-if="endMask" class="fl-mask" @click="endMask = false">
      <view class="fl-modal" @click.stop>
        <text class="modal-b">结束本次就诊？</text>
        <text class="modal-p">结束后摘要会存进档案，用药与复诊提醒照常提醒你。</text>
        <view class="modal-actions">
          <view class="modal-btn" @click="endMask = false">再看看</view>
          <view class="modal-btn primary" @click="confirmEnd">确认结束</view>
        </view>
      </view>
    </view>
    <GlobalToast />
  </view>
</template>

<script setup lang="ts">
import GlobalToast from '@/components/GlobalToast.vue'
import { ref, computed } from 'vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'
import { toast } from '@/utils/toast'

const summaryVisit = computed(() => store.currentVisit.value ?? store.state.visits.find((v) => v.stage === 'done') ?? null)

const paragraphs = ref<string[]>([
  '血压控制得还不够好，医生把降压药加了一点量，继续每天吃，不能自己停。',
  '二甲双胍改到饭后吃，胃会舒服一些；甜的少吃一点，比饿肚子更管用。',
  '下个月同一天再来，早上空腹抽血，查血糖和糖化血红蛋白。'
])
const meds = ref([
  { name: '氨氯地平', dose: '10mg', freq: '每天早上 1 次', confirmed: true, note: '长期吃，不能自己停' },
  { name: '二甲双胍', dose: '500mg', freq: '早晚饭时各 1 次', confirmed: true, note: '跟着饭吃，对胃好一些' }
])

const foldOpen = ref(true)
const saveOk = ref(false)
const endMask = ref(false)

function back(): void {
  uni.redirectTo({ url: '/pages/summary/generating' })
}
function goTranscript(): void {
  uni.navigateTo({ url: '/pages/summary/transcript' })
}
function shareFamily(): void {
  toast('已同步给同家庭家人')
}
function saveRemind(): void {
  saveOk.value = true
  toast('用药与复诊提醒已存好')
}
function finish(): void {
  endMask.value = true
}
function confirmEnd(): void {
  const v = summaryVisit.value
  if (v) {
    store.finishVisit(v.id)
  }
  endMask.value = false
  uni.reLaunch({ url: '/pages/home/index' })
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
  gap: 16rpx;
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
  font-size: 25rpx;
  color: #ff8c69;
}
.act-hover {
  opacity: 0.6;
}
.fl-scroll {
  flex: 1;
  min-height: 0;
}
.fl-sumhead {
  padding: 16rpx 32rpx 6rpx;
}
.sumhead-dept {
  font-size: 36rpx;
  font-weight: 800;
  color: var(--ink);
}
.sumhead-meta {
  display: block;
  margin-top: 8rpx;
  font-size: 24rpx;
  color: var(--ink3);
}
.fl-confirmed-badge {
  margin-top: 16rpx;
  display: inline-flex;
  align-items: center;
  gap: 8rpx;
  background: #10b981;
  border-radius: 24rpx;
  padding: 8rpx 18rpx;
}
.fl-confirmed-badge .svg-ic {
  width: 26rpx;
  height: 26rpx;
}
.cb-txt {
  font-size: 22rpx;
  color: #fff;
}
.fl-card {
  margin: 10rpx 28rpx 24rpx;
  background: #fff;
  border-radius: 26rpx;
  padding: 26rpx;
}
.sum-sec {
  display: block;
  margin: 22rpx 0 12rpx;
  font-size: 27rpx;
  font-weight: 800;
  color: var(--ink);
}
.sum-p {
  font-size: 27rpx;
  color: var(--ink2);
  line-height: 1.7;
  margin-bottom: 12rpx;
}
.med-card {
  background: #faf8f5;
  border-radius: 18rpx;
  padding: 20rpx 22rpx;
  margin-bottom: 14rpx;
}
.med-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.med-name {
  font-size: 28rpx;
  font-weight: 800;
  color: var(--ink);
}
.med-confirmed {
  font-size: 22rpx;
  color: #10b981;
}
.med-freq {
  display: block;
  margin-top: 8rpx;
  font-size: 25rpx;
  color: var(--ink2);
}
.med-note {
  display: block;
  margin-top: 8rpx;
  font-size: 24rpx;
  color: #e8755a;
}
.med-src {
  margin-top: 10rpx;
  font-size: 21rpx;
  color: var(--ink3);
}
.follow-card {
  font-size: 26rpx;
  color: var(--ink2);
  background: #f0f7ff;
  border-radius: 18rpx;
  padding: 20rpx 22rpx;
  line-height: 1.55;
}
.fl-fold {
  margin-top: 22rpx;
}
.fhead {
  display: flex;
  align-items: center;
}
.flab {
  font-size: 26rpx;
  font-weight: 700;
  color: var(--ink2);
}
.fchev {
  margin-left: auto;
  font-size: 24rpx;
  color: var(--ink3);
}
.fbody {
  margin-top: 12rpx;
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}
.fl-quote {
  font-size: 25rpx;
  color: var(--ink2);
  background: #faf8f5;
  border-radius: 14rpx;
  padding: 14rpx 18rpx;
  line-height: 1.5;
}
.fl-unq {
  margin-top: 22rpx;
}
.unq-label {
  font-size: 25rpx;
  font-weight: 800;
  color: var(--ink);
}
.unq-txt {
  display: block;
  margin-top: 8rpx;
  font-size: 24rpx;
  color: var(--ink2);
  line-height: 1.55;
}
.fl-lowconf {
  margin-top: 10rpx;
  font-size: 22rpx;
  color: var(--ink3);
}
.fl-revision {
  margin-top: 18rpx;
  padding-top: 16rpx;
  border-top: 2rpx solid #f6f3ee;
}
.revision-label {
  font-size: 24rpx;
  color: var(--ink3);
}
.fl-trnote {
  margin-top: 6rpx;
  font-size: 24rpx;
  color: var(--ink2);
}
.fl-recbar {
  flex-shrink: 0;
  background: #fff;
  border-top: 2rpx solid #f4f1ec;
  padding: 14rpx 28rpx calc(20rpx + env(safe-area-inset-bottom));
}
.fl-optgrid {
  display: flex;
  gap: 14rpx;
  margin-bottom: 12rpx;
}
.fl-opt {
  flex: 1;
  height: 76rpx;
  border-radius: 38rpx;
  border: 2rpx solid var(--border);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 25rpx;
  color: var(--ink2);
}
.fl-opt.picked {
  background: #fff0eb;
  border-color: #ff8c69;
  color: #e8755a;
}
.opt-hover {
  opacity: 0.8;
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
.fl-mask {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  z-index: 400;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48rpx;
}
.fl-modal {
  width: 100%;
  background: #fff;
  border-radius: 26rpx;
  padding: 32rpx 30rpx 26rpx;
}
.modal-b {
  font-size: 32rpx;
  font-weight: 800;
  color: var(--ink);
}
.modal-p {
  display: block;
  margin: 12rpx 0 24rpx;
  font-size: 25rpx;
  color: var(--ink3);
  line-height: 1.55;
}
.modal-actions {
  display: flex;
  gap: 16rpx;
}
.modal-btn {
  flex: 1;
  height: 84rpx;
  border-radius: 42rpx;
  background: #f4f1ec;
  color: var(--ink2);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 27rpx;
}
.modal-btn.primary {
  background: #ff8c69;
  color: #fff;
}
</style>
