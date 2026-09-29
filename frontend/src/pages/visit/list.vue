<template>
  <view class="banzhen-page">
    <scroll-view class="bz-scroll" scroll-y>
      <view class="bz-hero">
        <view class="bz-hleft">
          <text class="bz-h1">就诊档案</text>
          <text class="bz-hsub">{{ familyName }}</text>
        </view>
        <view class="bz-newbtn" hover-class="new-hover" @click="openNew">
          <SvgIcon :name="8" color="#fff" />
          <text>新就诊</text>
        </view>
      </view>

      <!-- 1. 进行中卡片 -->
      <view v-if="ongoing" class="bz-vcard live">
        <view class="bz-vc-top">
          <text class="bz-vc-dept">{{ ongoing.dept }}</text>
          <text class="bz-vc-stage" :class="ongoing.stage">
            {{ ongoing.stage === 'pre' ? '候诊中' : ongoing.stage === 'intra' ? '就诊中' : '已结束' }}
          </text>
        </view>
        <view class="bz-sh-row">{{ ongoing.date }} · {{ ongoing.doctor }}</view>
        <view class="bz-steps">
          <view class="step" :class="{ done: ongoing.chief, cur: !ongoing.chief }">
            <text class="step-no">1</text><text class="step-txt">主诉</text>
          </view>
          <view class="step-line"></view>
          <view class="step" :class="{ done: ongoing.stage === 'done', cur: ongoing.stage === 'intra' }">
            <text class="step-no">2</text><text class="step-txt">就诊</text>
          </view>
          <view class="step-line"></view>
          <view class="step" :class="{ done: ongoing.stage === 'done', cur: ongoing.stage === 'done' }">
            <text class="step-no">3</text><text class="step-txt">摘要</text>
          </view>
        </view>
        <view class="bz-vc-meta">
          <text class="bz-vc-who">就诊人：{{ ongoing.patientName }}</text>
          <text class="bz-p-av" hover-class="av-hover" @click.stop="openPerm(ongoing.id)">
            <SvgIcon :name="permIconId" color="#9a9aab" />
          </text>
        </view>
        <view class="bz-vc-cta ghost" hover-class="ghost-hover" @click="continueOngoing">进入就诊 →</view>
      </view>

      <view v-else class="bz-hrow">
        <view class="bz-h-empty">暂无进行中的就诊，点右上角「新就诊」开始</view>
      </view>

      <!-- 2. 历史档案 -->
      <text class="bz-seclabel">历史就诊</text>
      <view v-if="historyList.length === 0" class="bz-hrow">
        <view class="bz-h-empty">还没有历史就诊记录</view>
      </view>
      <view v-for="v in historyList" :key="v.id" class="bz-vcard-ro" hover-class="ro-hover" @click="openRo(v.id)">
        <view class="bz-vcard-ro-top">
          <text class="bz-vcard-ro-dept">{{ v.dept }}</text>
          <text class="bz-vcard-ro-date">{{ v.date }}</text>
        </view>
        <view class="bz-vcard-ro-sub">{{ v.summary[0] ? v.summary[0] : v.doctor + ' · ' + v.place }}</view>
        <view class="bz-ro-mini">
          <text class="ro-mini-who">{{ v.patientName }}</text>
          <view class="ro-mini-actions">
            <text
              v-if="perm(v) !== 'readonly'"
              class="ro-mini-link"
              hover-class="link-hover"
              @click.stop="clone(v.id)"
            >复制复诊</text>
            <text class="ro-mini-link" hover-class="link-hover" @click.stop="openRo(v.id)">查看</text>
          </view>
        </view>
      </view>
    </scroll-view>

    <!-- 新就诊弹层 -->
    <view v-if="newMask" class="bz-mask">
      <view class="bz-sheet">
        <view class="bz-sheet-h">
          <text class="sheet-h1">发起新就诊</text>
          <text class="sheet-x" @click="closeNew">✕</text>
        </view>
        <scroll-view class="bz-sheet-body" scroll-y>
          <text class="bz-opt-label">为谁就诊</text>
          <view class="bz-fam-opt" :class="{ sel: form.patientId === 'self' }" hover-class="opt-hover" @click="pickPatient('self')">
            <view class="bz-opt-av">我</view>
            <text class="bz-opt-name">我自己</text>
            <view class="bz-opt-radio" :class="{ on: form.patientId === 'self' }"></view>
          </view>

          <text class="bz-opt-label" style="margin-top:24rpx">同步到哪个家庭</text>
          <view
            v-for="f in families"
            :key="f.id"
            class="bz-fam-opt"
            :class="{ sel: form.familyId === f.id }"
            hover-class="opt-hover"
            @click="pickFamily(f.id)"
          >
            <view class="bz-opt-av fam">{{ f.avatar }}</view>
            <view class="bz-opt-body">
              <text class="bz-opt-name">{{ f.name }}</text>
              <text class="bz-opt-sub">{{ f.role }}</text>
            </view>
            <view class="bz-opt-radio" :class="{ on: form.familyId === f.id }"></view>
          </view>

          <text class="bz-opt-label" style="margin-top:24rpx">就诊信息</text>
          <picker mode="date" :value="form.date" @change="onDate">
            <view class="bz-dept-sel">{{ form.date || '选择日期' }}</view>
          </picker>
          <input v-model="form.dept" class="bz-dept-sel" placeholder="科室，如 老年医学科" />
          <input v-model="form.doctor" class="bz-dept-sel" placeholder="医生（可不填）" />
          <input v-model="form.place" class="bz-dept-sel" placeholder="医院（可不填）" />

          <view class="bz-conflict soft">同家庭已有进行中就诊，新就诊会作为当前进行中卡片。</view>

          <view class="bzNewOk" :class="{ 'fbtn-disabled': !canCreate }" hover-class="ok-hover" @click="confirmCreate">创建并整理主诉</view>
        </scroll-view>
      </view>
    </view>

    <!-- 权限设置弹层 -->
    <view v-if="permMask" class="bz-mask">
      <view class="bz-sheet">
        <view class="bz-sheet-h">
          <text class="sheet-h1">谁能看到这份档案</text>
          <text class="sheet-x" @click="permMask = false">✕</text>
        </view>
        <view class="bz-perm-card">
          <view class="bz-perm-head">
            <text class="perm-h-name">{{ permVisit ? permVisit.dept : '' }}</text>
            <text class="perm-h-sub">{{ permVisit ? permVisit.patientName + ' · ' + permVisit.date : '' }}</text>
          </view>
          <view class="bz-perm-row">
            <text class="perm-row-name">同家庭可见范围</text>
            <text class="perm-row-val">家庭成员</text>
          </view>
          <view class="bz-perm-row">
            <text class="perm-row-name">我的权限</text>
            <text class="perm-row-val">{{ permText }}</text>
          </view>
        </view>
      </view>
    </view>

    <!-- 只读详情弹层 -->
    <view v-if="roMask" class="bz-mask">
      <view class="bz-sheet ro-sheet">
        <view class="bz-sheet-h">
          <text class="sheet-h1">就诊详情</text>
          <text class="sheet-x" @click="roMask = false">✕</text>
        </view>
        <scroll-view class="bz-sheet-body" scroll-y>
          <view v-if="roVisit" class="ro-card">
            <view class="ro-vtop">
              <text class="ro-dept">{{ roVisit.dept }}</text>
              <text class="ro-tag">{{ roVisit.date }}</text>
            </view>
            <view class="ro-meta">{{ roVisit.doctor }} · {{ roVisit.place }}</view>
            <view class="ro-sec">大白话摘要</view>
            <view v-for="(p, i) in roVisit.summary" :key="i" class="ro-li">{{ p }}</view>
            <view v-if="roVisit.meds.length" class="ro-sec">用药</view>
            <view v-for="(m, i) in roVisit.meds" :key="i" class="ro-li">{{ m.name }} {{ m.dose }} · {{ m.freq }}</view>
            <view class="ro-bar">
              <view class="ro-bar-btn" hover-class="bar-hover" @click="clone(roVisit.id)">复制为复诊</view>
            </view>
          </view>
        </scroll-view>
      </view>
    </view>

    <AppTabBar :active="1" />
    <GlobalToast />
  </view>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import AppTabBar from '@/components/AppTabBar.vue'
import GlobalToast from '@/components/GlobalToast.vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'
import { toast } from '@/utils/toast'
import type { Visit } from '@/types/patient'

/* 页面当前按「我的小家」展示档案（源 HTML 中档案中心默认家庭） */
const currentFid = ref<string>('wang')
const familyName = computed<string>(() => store.family(currentFid.value)?.name ?? '我的小家')

const list = computed<Visit[]>(() => store.visitsOf(currentFid.value))
const ongoing = computed<Visit | null>(() => list.value.find((v) => v.stage !== 'done') ?? null)
const historyList = computed<Visit[]>(() => list.value.filter((v) => v.stage === 'done'))

function perm(v: Visit): 'creator' | 'patient' | 'readonly' {
  return store.permissionOf(v)
}

const permIconId = 14

/* ---------- 新就诊 ---------- */
const newMask = ref(false)
const form = reactive({
  patientId: 'self',
  familyId: currentFid.value,
  date: '',
  dept: '',
  doctor: '',
  place: ''
})
const canCreate = computed<boolean>(() => form.dept.trim().length > 0)

const families = computed(() => store.state.families)

function openNew(): void {
  newMask.value = true
}
function closeNew(): void {
  newMask.value = false
}
function pickPatient(id: string): void {
  form.patientId = id
}
function pickFamily(id: string): void {
  form.familyId = id
}
function onDate(e: { detail: { value: string } }): void {
  form.date = e.detail.value
}
function confirmCreate(): void {
  if (!canCreate.value) {
    toast('请先填写科室')
    return
  }
  const v = store.createVisit({
    familyId: form.familyId,
    patientId: form.patientId,
    dept: form.dept.trim(),
    date: form.date || '今天',
    doctor: form.doctor.trim(),
    place: form.place.trim()
  })
  newMask.value = false
  store.setCurrent(v.id)
  uni.navigateTo({ url: '/pages/prepare/chief?id=' + v.id })
}

function continueOngoing(): void {
  const v = ongoing.value
  if (!v) return
  store.setCurrent(v.id)
  if (!v.chief) uni.navigateTo({ url: '/pages/prepare/chief?id=' + v.id })
  else if (v.stage === 'pre') uni.navigateTo({ url: '/pages/prepare/card?id=' + v.id })
  else uni.navigateTo({ url: '/pages/visit/transcribe?id=' + v.id })
}

/* ---------- 权限 ---------- */
const permMask = ref(false)
const permVisit = ref<Visit | null>(null)
const permText = computed<string>(() => {
  if (!permVisit.value) return ''
  const p = store.permissionOf(permVisit.value)
  return p === 'creator' ? '可编辑/删除' : p === 'patient' ? '可看改，不可删' : '仅查看'
})
function openPerm(id: string): void {
  permVisit.value = store.state.visits.find((v) => v.id === id) ?? null
  permMask.value = true
}

/* ---------- 只读详情 ---------- */
const roMask = ref(false)
const roVisit = ref<Visit | null>(null)
function openRo(id: string): void {
  roVisit.value = store.state.visits.find((v) => v.id === id) ?? null
  roMask.value = true
}
function clone(id: string): void {
  const v = store.cloneAsFollowup(id)
  roMask.value = false
  if (v) {
    store.setCurrent(v.id)
    toast('已复制为复诊草稿')
    uni.navigateTo({ url: '/pages/prepare/chief?id=' + v.id })
  }
}
</script>

<style lang="scss" scoped>
/* 使用源 global.css 中 bz- 体系样式（非 scoped 以保持与源选择器一致） */
.banzhen-page {
  width: 100%;
  padding: 0;
  overflow: hidden;
  min-height: 0;
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.bz-scroll {
  flex: 1;
  min-height: 0;
}
.bz-hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 30rpx 32rpx 20rpx;
}
.bz-h1 {
  font-size: 40rpx;
  font-weight: 800;
  color: var(--ink);
}
.bz-hsub {
  display: block;
  margin-top: 6rpx;
  font-size: 24rpx;
  color: var(--ink3);
}
.bz-newbtn {
  display: flex;
  align-items: center;
  gap: 8rpx;
  padding: 16rpx 26rpx;
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
  border-radius: 40rpx;
  font-size: 26rpx;
  font-weight: 700;
}
.bz-newbtn .svg-ic {
  width: 30rpx;
  height: 30rpx;
}
.new-hover {
  opacity: 0.85;
}
.bz-vcard {
  width: auto;
  margin: 10rpx 32rpx;
  background: #fff;
  border-radius: 24rpx;
  padding: 28rpx;
}
.bz-vcard.live {
  background: linear-gradient(150deg, #fff, #fff7f4);
  border: 2rpx solid #ffe4da;
}
.bz-vc-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.bz-vc-dept {
  font-size: 32rpx;
  font-weight: 800;
  color: var(--ink);
}
.bz-vc-stage {
  font-size: 22rpx;
  padding: 6rpx 16rpx;
  border-radius: 20rpx;
}
.bz-vc-stage.pre {
  background: #fff0eb;
  color: #e8755a;
}
.bz-vc-stage.intra {
  background: #e7f8f1;
  color: #10b981;
}
.bz-vc-stage.done {
  background: #f0f0f4;
  color: #9a9aab;
}
.bz-sh-row {
  margin-top: 12rpx;
  font-size: 25rpx;
  color: var(--ink2);
}
.bz-steps {
  display: flex;
  align-items: center;
  margin: 24rpx 0 18rpx;
}
.step {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}
.step-no {
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  background: #f0ece6;
  color: #9a9aab;
  font-size: 24rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.step.done .step-no {
  background: #ff8c69;
  color: #fff;
}
.step.cur .step-no {
  background: #fff;
  border: 3rpx solid #ff8c69;
  color: #ff8c69;
}
.step-txt {
  font-size: 21rpx;
  color: var(--ink3);
}
.step-line {
  flex: 1;
  height: 3rpx;
  background: #f0ece6;
  margin: 0 12rpx;
  margin-bottom: 30rpx;
}
.bz-vc-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 8rpx 0 18rpx;
}
.bz-vc-who {
  font-size: 24rpx;
  color: var(--ink3);
}
.bz-p-av {
  width: 56rpx;
  height: 56rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}
.bz-p-av .svg-ic {
  width: 36rpx;
  height: 36rpx;
}
.av-hover {
  opacity: 0.6;
}
.bz-vc-cta {
  height: 84rpx;
  border-radius: 42rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28rpx;
  font-weight: 700;
}
.bz-vc-cta.ghost {
  border: 2rpx solid #ff8c69;
  color: #ff8c69;
}
.ghost-hover {
  background: #fff0eb;
}
.bz-hrow {
  margin: 6rpx 32rpx;
}
.bz-h-empty {
  padding: 40rpx 24rpx;
  text-align: center;
  color: var(--ink3);
  font-size: 25rpx;
  background: #fff;
  border-radius: 20rpx;
}
.bz-seclabel {
  display: block;
  margin: 24rpx 32rpx 10rpx;
  font-size: 25rpx;
  font-weight: 800;
  color: var(--ink2);
}
.bz-vcard-ro {
  margin: 10rpx 32rpx;
  background: #fff;
  border-radius: 22rpx;
  padding: 24rpx 26rpx;
}
.ro-hover {
  background: #faf8f5;
}
.bz-vcard-ro-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.bz-vcard-ro-dept {
  font-size: 29rpx;
  font-weight: 800;
  color: var(--ink);
}
.bz-vcard-ro-date {
  font-size: 23rpx;
  color: var(--ink3);
}
.bz-vcard-ro-sub {
  margin-top: 10rpx;
  font-size: 24rpx;
  color: var(--ink2);
  line-height: 1.5;
}
.bz-ro-mini {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 16rpx;
}
.ro-mini-who {
  font-size: 22rpx;
  color: var(--ink3);
}
.ro-mini-actions {
  display: flex;
  gap: 20rpx;
}
.ro-mini-link {
  font-size: 24rpx;
  color: #ff8c69;
}
.link-hover {
  opacity: 0.6;
}

/* sheets */
.bz-mask {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.45);
  z-index: 300;
  display: flex;
  align-items: flex-end;
}
.bz-sheet {
  width: 100%;
  max-height: 86vh;
  background: var(--warm);
  border-radius: 30rpx 30rpx 0 0;
  display: flex;
  flex-direction: column;
  padding-bottom: env(safe-area-inset-bottom);
}
.bz-sheet-h {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 30rpx 32rpx 16rpx;
}
.sheet-h1 {
  font-size: 32rpx;
  font-weight: 800;
  color: var(--ink);
}
.sheet-x {
  font-size: 30rpx;
  color: var(--ink3);
  padding: 8rpx;
}
.bz-sheet-body {
  flex: 1;
  min-height: 0;
  padding: 6rpx 32rpx 30rpx;
}
.bz-opt-label {
  display: block;
  font-size: 25rpx;
  font-weight: 700;
  color: var(--ink2);
  margin-bottom: 12rpx;
}
.bz-fam-opt {
  display: flex;
  align-items: center;
  gap: 18rpx;
  background: #fff;
  border-radius: 20rpx;
  padding: 22rpx 24rpx;
  margin-bottom: 14rpx;
  border: 3rpx solid transparent;
}
.bz-fam-opt.sel {
  border-color: #ff8c69;
  background: #fff8f5;
}
.bz-opt-av {
  width: 64rpx;
  height: 64rpx;
  border-radius: 50%;
  background: #ffe0d6;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28rpx;
  color: #e8755a;
}
.bz-opt-av.fam {
  background: #fff0eb;
}
.bz-opt-name {
  font-size: 28rpx;
  font-weight: 700;
  color: var(--ink);
}
.bz-opt-body {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}
.bz-opt-sub {
  font-size: 22rpx;
  color: var(--ink3);
}
.bz-opt-radio {
  width: 36rpx;
  height: 36rpx;
  border-radius: 50%;
  border: 3rpx solid #d8d4ce;
  position: relative;
}
.bz-opt-radio.on {
  border-color: #ff8c69;
}
.bz-opt-radio.on::after {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  width: 18rpx;
  height: 18rpx;
  border-radius: 50%;
  background: #ff8c69;
}
.opt-hover {
  opacity: 0.8;
}
.bz-dept-sel {
  width: 100%;
  height: 86rpx;
  background: #fff;
  border-radius: 18rpx;
  padding: 0 24rpx;
  margin-bottom: 14rpx;
  font-size: 27rpx;
  display: flex;
  align-items: center;
  color: var(--ink);
}
.bz-conflict {
  background: #fff8f0;
  border-radius: 16rpx;
  padding: 18rpx 22rpx;
  font-size: 24rpx;
  color: #5c5c6d;
  margin: 10rpx 0 20rpx;
}
.bzNewOk {
  height: 92rpx;
  border-radius: 46rpx;
  background: linear-gradient(135deg, #ff8c69, #f56a44);
  color: #fff;
  font-size: 29rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
}
.bzNewOk.fbtn-disabled {
  background: #f0d9d0;
}
.ok-hover {
  opacity: 0.85;
}
.bz-perm-card {
  margin: 0 32rpx 30rpx;
  background: #fff;
  border-radius: 22rpx;
  padding: 26rpx;
}
.bz-perm-head {
  padding-bottom: 18rpx;
  border-bottom: 2rpx solid #f4f1ec;
}
.perm-h-name {
  font-size: 29rpx;
  font-weight: 800;
  color: var(--ink);
}
.perm-h-sub {
  display: block;
  margin-top: 8rpx;
  font-size: 23rpx;
  color: var(--ink3);
}
.bz-perm-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 22rpx 0;
}
.perm-row-name {
  font-size: 26rpx;
  color: var(--ink2);
}
.perm-row-val {
  font-size: 26rpx;
  font-weight: 700;
  color: var(--ink);
}
.ro-sheet {
  background: #fff;
}
.ro-card {
  padding: 4rpx 0 20rpx;
}
.ro-vtop {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.ro-dept {
  font-size: 34rpx;
  font-weight: 800;
  color: var(--ink);
}
.ro-tag {
  font-size: 23rpx;
  color: var(--ink3);
}
.ro-meta {
  margin-top: 10rpx;
  font-size: 25rpx;
  color: var(--ink2);
}
.ro-sec {
  margin: 26rpx 0 12rpx;
  font-size: 26rpx;
  font-weight: 800;
  color: var(--ink);
}
.ro-li {
  font-size: 26rpx;
  color: var(--ink2);
  line-height: 1.65;
  margin-bottom: 10rpx;
}
.ro-bar {
  margin-top: 20rpx;
}
.ro-bar-btn {
  height: 88rpx;
  border-radius: 44rpx;
  background: #fff0eb;
  color: #ff8c69;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28rpx;
  font-weight: 700;
}
.bar-hover {
  opacity: 0.8;
}
</style>
