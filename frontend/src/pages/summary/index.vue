<template>
  <view class="fl-screen">
    <view class="sm-nav">
      <view class="sm-back" hover-class="tap-dim" @click="back">‹</view>
      <text class="sm-brand">就诊摘要</text>
      <view class="sm-navact" hover-class="tap-dim" @click="shareMask = true">分享给家人</view>
      <view class="sm-navact" hover-class="tap-dim" @click="speakAll">念给我听</view>
    </view>

    <scroll-view class="sm-scroll" scroll-y>
      <view class="sm-card main">
        <view class="sm-sumhead">大白话摘要 · 8 项</view>
        <view class="sm-sumsub">老年医学科 · 张明主任 · 今天 09:42 · 女儿小敏已同步</view>

        <view
          v-for="(f, i) in folds"
          :key="f.no"
          class="sm-fold"
          :class="{ open: f.open }"
        >
          <view class="sm-fhead" @click="toggleFold(i)">
            <text class="sm-fno">{{ f.no }}</text>
            <text class="sm-flab">{{ f.lab }}</text>
            <text class="sm-tag" :class="tagCls(f)">{{ tagText(f) }}</text>
            <text class="sm-fchev">⌄</text>
          </view>
          <view class="sm-fdigest">{{ f.digest }}</view>
          <view class="sm-fbody">
            <template v-if="f.quote">
              <view class="sm-quote">{{ f.quote }}</view>
            </template>
            <view v-for="(p, pi) in f.paras" :key="pi" class="sm-para" :class="{ 'is-coral': f.coralParas && f.coralParas.includes(pi) }">
              {{ p }}
            </view>
            <view v-if="f.lowconf" class="sm-lowconf">⚠ {{ f.lowconf }}</view>
            <view v-if="f.unq" class="sm-unq-list">
              <view v-for="(u, ui) in f.unq" :key="ui" class="sm-unq">{{ u }}</view>
            </view>
            <view v-if="f.canConfirm" class="sm-confrow">
              <view
                class="sm-confirm"
                :class="{ done: f.confirmed }"
                @click="confirmField(i)"
              >{{ f.confirmed ? '✓ 已确认' : '✓ 确认无误' }}</view>
              <view class="sm-confirm green" @click="notifyDaughter">通知女儿</view>
            </view>
            <view v-if="f.src" class="sm-src">📖 {{ f.src }}</view>
            <view v-if="f.anchor" class="sm-origlink" @click="openTranscript(f.anchor)">📄 查看原文</view>
          </view>
        </view>
      </view>

      <view class="sm-card notice">
        <view class="sm-notice-tx">
          第 4、7 项标注「待家属确认」，<text class="b">女儿小敏确认后，用药和复诊提醒才会生效</text>；超过 24 小时未确认，玉兔AI会再提醒她一次。
        </view>
      </view>

      <view class="sm-card">
        <view class="sm-rev-title">修订记录</view>
        <view class="sm-rev">· 10:02 玉兔AI自动生成（来源：诊室转写文字）<br />· 待女儿小敏确认第 4、7 项</view>
      </view>

      <view class="sm-note">
        本摘要由玉兔AI整理，仅供参考，不构成诊断或用药建议；转写文字加密保存 90 天可删；每条内容都能点「查看原文」回溯；低置信内容（置信度 &lt; 0.75）已请人工复核；科普仅引用权威来源。
      </view>

      <view class="sm-btn p" hover-class="tap-dim" @click="finish">看完了，返回伴诊</view>
    </scroll-view>

    <!-- 分享弹层 -->
    <view v-if="shareMask" class="sm-mask" @click.self="shareMask = false">
      <view class="sm-sheet" @click.stop>
        <view class="sm-sheet-title">分享给家人</view>
        <view class="sm-sheet-sub">选择要分享的家人，他们会收到这份就诊摘要</view>
        <view class="sm-friend-list">
          <view v-for="fr in friends" :key="fr.id" class="sm-friend" @click="fr.picked = !fr.picked">
            <view class="sm-fava">{{ fr.avatar }}</view>
            <view class="sm-finfo">
              <view class="sm-fname">{{ fr.name }}</view>
              <view class="sm-frel">{{ fr.relation }}</view>
            </view>
            <view class="sm-box" :class="{ on: fr.picked }"></view>
          </view>
        </view>
        <view class="sm-sheet-btns">
          <view class="sm-sbtn ghost" @click="shareMask = false">取消</view>
          <view class="sm-sbtn primary" :class="{ disabled: !pickedCount }" @click="confirmShare">确认分享</view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { toast } from '@/utils/toast'

interface Fold {
  no: number
  lab: string
  tag: 'coral' | 'green' | 'gray' | 'pending'
  tagText: string
  digest: string
  paras?: string[]
  coralParas?: number[]
  quote?: string
  lowconf?: string
  unq?: string[]
  src?: string
  anchor?: string
  canConfirm?: boolean
  confirmed?: boolean
  open?: boolean
}

const folds = ref<Fold[]>([
  {
    no: 1,
    lab: '这次为什么来',
    tag: 'coral',
    tagText: 'AI整理',
    digest: '高血压、糖尿病复诊，最近血压血糖不太稳，想调药。',
    paras: ['高血压、糖尿病常规复诊。最近早上血压偏高（150 左右）、餐后血糖偏高，用药不太规律，这次主要想请医生评估要不要调整用药。'],
    anchor: 't-reason'
  },
  {
    no: 2,
    lab: '医生怎么说',
    tag: 'green',
    tagText: '医生原话',
    digest: '“血压控制不好、血糖也偏高，用药不规律是主要原因。”',
    quote: '“血压控制不好，血糖也偏高，用药不规律是主要原因。”',
    anchor: 't-diagnosis'
  },
  {
    no: 3,
    lab: '检查项目',
    tag: 'coral',
    tagText: 'AI整理',
    digest: '今天不用额外做检查，回家每天量血压记下来。',
    paras: ['今天不用额外做检查。回家以后每天量一次血压、记在本子上，下次复诊带给医生看。'],
    lowconf: '本次没有识别到明确的检查项目，请家属再核实一下。',
    anchor: 't-check'
  },
  {
    no: 4,
    lab: '开的药怎么吃',
    tag: 'pending',
    tagText: '待家属确认',
    digest: '氨氯地平 10mg 每天早 1 次长期吃；二甲双胍 500mg 早晚饭时各 1 次。',
    quote: '“降压药换成氨氯地平，10 毫克，每天早上吃一次，长期吃，不能自己停。二甲双胍 500 毫克，早、晚吃饭的时候各吃一次。”',
    paras: ['降压药更换为氨氯地平；二甲双胍跟着饭吃，对胃会好一些。'],
    canConfirm: true,
    anchor: 't-med'
  },
  {
    no: 5,
    lab: '平时要注意',
    tag: 'coral',
    tagText: 'AI整理',
    digest: '吃得清淡、少盐少糖，每天量血压，按时吃药。',
    paras: ['吃得清淡一点，盐少放、糖少吃；每天量血压记下来；二甲双胍跟着饭吃，对胃会好一些；降压药按时吃，别自己停。'],
    src: '科普来源：腾讯医典 · 高血压日常管理'
  },
  {
    no: 6,
    lab: '下次什么时候来',
    tag: 'coral',
    tagText: 'AI整理',
    digest: '下个月同一天，老年医学科复诊，已自动建好提醒。',
    paras: ['下个月再来复诊，看看血压血糖控制得怎么样，到时可能还要复查、调药。', '玉兔AI已自动建好「下月复诊」提醒，会提前通知您和小敏。'],
    coralParas: [1],
    anchor: 't-followup'
  },
  {
    no: 7,
    lab: '这些情况马上就医',
    tag: 'pending',
    tagText: '待家属确认',
    digest: '头晕厉害、胸闷、说话不清楚，赶紧来医院或直接打 120。',
    quote: '“有不舒服随时来医院。要是头晕得厉害、胸闷、说话不清楚，赶紧来，或者直接打 120。”',
    canConfirm: true,
    anchor: 't-redflag'
  },
  {
    no: 8,
    lab: '还没问清楚的',
    tag: 'gray',
    tagText: '未问清单',
    digest: '还有 3 个问题这次没问到，下次记得问。',
    unq: [
      '① 二甲双胍胃不舒服，有没有可以替代的药？',
      '② 新药和降压药会不会冲突、剂量怎么吃？',
      '③ 下次复诊来之前要做什么检查、要不要空腹？'
    ]
  }
])

function tagCls(f: Fold): string {
  return f.tag === 'coral' ? 'coral' : f.tag === 'green' ? 'green' : f.tag === 'pending' ? 'pending' : 'gray'
}
function tagText(f: Fold): string {
  if (f.tag === 'pending' && f.confirmed) return '已确认'
  return f.tagText
}

function toggleFold(i: number): void {
  folds.value[i].open = !folds.value[i].open
}

function confirmField(i: number): void {
  folds.value[i].confirmed = true
  toast('已确认第 ' + folds.value[i].no + ' 项')
}

function notifyDaughter(): void {
  toast('已通知女儿小敏核对')
}

function speakAll(): void {
  toast('正在为您朗读摘要…')
}

function openTranscript(anchor: string): void {
  uni.navigateTo({ url: '/pages/summary/transcript?anchor=' + anchor })
}

function finish(): void {
  uni.reLaunch({ url: '/pages/visit/list' })
}

function back(): void {
  uni.reLaunch({ url: '/pages/visit/list' })
}

/* ---------- 分享弹层 ---------- */
interface ShareFriend {
  id: string
  avatar: string
  name: string
  relation: string
  picked: boolean
}
const shareMask = ref(false)
const friends = ref<ShareFriend[]>([
  { id: 'f1', avatar: '敏', name: '女儿 · 小敏', relation: '家庭管理员', picked: false },
  { id: 'f2', avatar: '勇', name: '儿子 · 小勇', relation: '家庭成员', picked: false }
])
const pickedCount = computed(() => friends.value.filter((f) => f.picked).length)

function confirmShare(): void {
  if (!pickedCount.value) return
  shareMask.value = false
  toast('摘要已分享给 ' + pickedCount.value + ' 位家人')
  friends.value.forEach((f) => (f.picked = false))
}
</script>

<style lang="scss" scoped>
.fl-screen {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
}
.sm-nav {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
  padding: 24rpx 28rpx 20rpx;
}
.sm-back {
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
.sm-brand {
  font-size: 36rpx;
  font-weight: 800;
  color: var(--ink);
}
.sm-navact {
  color: var(--coral, #ff8c69);
  font-size: 28rpx;
  font-weight: 800;
  padding: 12rpx;
  white-space: nowrap;
}
.sm-navact:first-of-type {
  margin-left: auto;
}
.sm-scroll {
  flex: 1;
  min-height: 0;
  padding: 8rpx 32rpx 56rpx;
}
.sm-card {
  background: #fff;
  border-radius: 28rpx;
  padding: 26rpx 30rpx;
  box-shadow: 0 4rpx 14rpx rgba(60, 40, 20, 0.05);
  margin-bottom: 24rpx;
}
.sm-card.main {
  border: 4rpx solid #ffd6cc;
  padding: 30rpx 26rpx;
}
.sm-sumhead {
  font-size: 36rpx;
  font-weight: 900;
  color: var(--ink);
  margin-bottom: 8rpx;
}
.sm-sumsub {
  font-size: 25rpx;
  color: var(--ink3);
  margin-bottom: 24rpx;
}
.sm-fold {
  background: #fff;
  border-radius: 26rpx;
  box-shadow: 0 4rpx 12rpx rgba(60, 40, 20, 0.05);
  margin-bottom: 20rpx;
  overflow: hidden;
}
.sm-fhead {
  display: flex;
  align-items: center;
  gap: 18rpx;
  padding: 26rpx 28rpx;
}
.sm-fno {
  width: 50rpx;
  height: 50rpx;
  border-radius: 50%;
  background: var(--coral-bg, #ffede8);
  color: #e8755a;
  font-size: 26rpx;
  font-weight: 900;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.sm-flab {
  flex: 1;
  font-size: 29rpx;
  font-weight: 800;
  color: var(--ink);
  min-width: 0;
}
.sm-tag {
  display: inline-block;
  font-size: 22rpx;
  font-weight: 800;
  padding: 4rpx 16rpx;
  border-radius: 20rpx;
  flex-shrink: 0;
}
.sm-tag.coral {
  background: var(--coral-bg, #ffede8);
  color: #e8755a;
}
.sm-tag.green {
  background: #e7f7f0;
  color: #0a8f68;
}
.sm-tag.pending {
  background: #fff0e6;
  color: #c76a12;
}
.sm-tag.gray {
  background: #f0ece6;
  color: var(--ink3);
}
.sm-fchev {
  width: 34rpx;
  color: var(--ink3);
  font-size: 30rpx;
  font-weight: 300;
  text-align: center;
  transition: transform 0.25s;
  flex-shrink: 0;
}
.sm-fold.open .sm-fchev {
  transform: rotate(180deg);
}
.sm-fold.open .sm-fdigest {
  display: none;
}
.sm-fold.open .sm-fbody {
  display: block;
}
.sm-fdigest {
  font-size: 25rpx;
  color: var(--ink3);
  padding: 0 28rpx 24rpx 96rpx;
  line-height: 1.5;
}
.sm-fbody {
  display: none;
  padding: 4rpx 28rpx 28rpx;
}
.sm-para {
  font-size: 29rpx;
  line-height: 1.65;
  color: var(--ink);
  margin-bottom: 12rpx;
}
.sm-para.is-coral {
  color: #e8755a;
  font-weight: 700;
}
.sm-quote {
  background: #faf6f2;
  border-left: 6rpx solid var(--coral, #ff8c69);
  border-radius: 0 20rpx 20rpx 0;
  padding: 20rpx 26rpx;
  font-size: 29rpx;
  line-height: 1.6;
  color: var(--ink2);
  margin-bottom: 16rpx;
}
.sm-lowconf {
  font-size: 24rpx;
  color: #b97a1e;
  background: #fff8ec;
  border-radius: 16rpx;
  padding: 14rpx 20rpx;
  margin-top: 18rpx;
  line-height: 1.5;
}
.sm-unq {
  background: #faf6f2;
  border-radius: 20rpx;
  padding: 20rpx 26rpx;
  margin-top: 16rpx;
  font-size: 28rpx;
  color: var(--ink2);
  line-height: 1.55;
}
.sm-confrow {
  display: flex;
  gap: 16rpx;
  margin-top: 20rpx;
}
.sm-confirm {
  border: 3rpx solid var(--coral, #ff8c69);
  background: #fff;
  color: #e8755a;
  border-radius: 40rpx;
  padding: 16rpx 30rpx;
  font-size: 27rpx;
  font-weight: 800;
}
.sm-confirm.done {
  background: #e7f7f0;
  border-color: #9fe0c6;
  color: #0a8f68;
}
.sm-confirm.green {
  border-color: #bfe8d2;
  color: #0a8f68;
}
.sm-src {
  font-size: 24rpx;
  color: var(--ink3);
  margin-top: 18rpx;
}
.sm-origlink {
  margin-top: 18rpx;
  color: var(--coral, #ff8c69);
  font-size: 26rpx;
  font-weight: 800;
}
.sm-card.notice {
  background: #fff8f0;
  border: 2rpx solid #ffe2b8;
}
.sm-notice-tx {
  font-size: 27rpx;
  color: #8a5a1a;
  line-height: 1.6;
}
.sm-notice-tx .b {
  font-weight: 800;
}
.sm-rev-title {
  font-size: 28rpx;
  font-weight: 800;
  color: var(--ink);
  margin-bottom: 16rpx;
}
.sm-rev {
  font-size: 25rpx;
  color: var(--ink3);
  line-height: 1.7;
}
.sm-note {
  font-size: 25rpx;
  color: var(--ink3);
  line-height: 1.7;
  margin-bottom: 24rpx;
}
.sm-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 28rpx;
  padding: 30rpx;
  font-size: 33rpx;
  font-weight: 800;
}
.sm-btn.p {
  background: var(--coral, #ff8c69);
  color: #fff;
  box-shadow: 0 16rpx 40rpx rgba(255, 140, 105, 0.32);
}
.sm-mask {
  position: fixed;
  inset: 0;
  z-index: 300;
  background: rgba(26, 20, 16, 0.45);
  display: flex;
  align-items: flex-end;
}
.sm-sheet {
  width: 100%;
  background: #fff;
  border-radius: 44rpx 44rpx 0 0;
  padding: 36rpx 36rpx calc(32rpx + env(safe-area-inset-bottom));
}
.sm-sheet-title {
  font-size: 36rpx;
  font-weight: 800;
  color: var(--ink);
  margin-bottom: 12rpx;
}
.sm-sheet-sub {
  font-size: 25rpx;
  color: var(--ink3);
  margin-bottom: 24rpx;
}
.sm-friend {
  display: flex;
  align-items: center;
  gap: 24rpx;
  padding: 22rpx 4rpx;
  border-bottom: 2rpx solid #f0e9e2;
}
.sm-fava {
  width: 80rpx;
  height: 80rpx;
  border-radius: 20rpx;
  background: var(--coral-bg, #ffede8);
  color: var(--coral, #ff8c69);
  font-size: 30rpx;
  font-weight: 800;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.sm-finfo {
  flex: 1;
}
.sm-fname {
  font-size: 28rpx;
  font-weight: 700;
  color: var(--ink);
}
.sm-frel {
  font-size: 22rpx;
  color: var(--ink2);
  margin-top: 2rpx;
}
.sm-box {
  width: 42rpx;
  height: 42rpx;
  border-radius: 50%;
  border: 4rpx solid #ddd2ca;
  flex-shrink: 0;
}
.sm-box.on {
  background: var(--coral, #ff8c69);
  border-color: var(--coral, #ff8c69);
}
.sm-sheet-btns {
  display: flex;
  gap: 20rpx;
  margin-top: 28rpx;
}
.sm-sbtn {
  flex: 1;
  border-radius: 26rpx;
  padding: 26rpx;
  font-size: 30rpx;
  font-weight: 700;
  text-align: center;
}
.sm-sbtn.ghost {
  background: var(--warm);
  color: var(--ink2);
}
.sm-sbtn.primary {
  background: var(--coral, #ff8c69);
  color: #fff;
}
.sm-sbtn.primary.disabled {
  background: #e8e0db;
  color: #b3a8a2;
}
.tap-dim {
  opacity: 0.85;
}
</style>
