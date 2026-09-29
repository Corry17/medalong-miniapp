<script setup lang="ts">
/**
 * 诊前协同整理（对应源 HTML #pre-consult-view）。
 * 勾选观察卡（支持自定义症状补充）+「同步给家人/好友·作为主诉补充」按钮（复用 SupplementSheet）
 * + 主诉草稿卡。注意：源文件底部「汇总生成主诉草稿」按钮已删除，本页不含。
 */
import { computed, ref } from 'vue'
import SupplementSheet from '@/components/SupplementSheet.vue'
import { mockSupplementFriends } from '@/mock/family'

interface CustomSymptom {
  id: number
  text: string
  checked: boolean
}

const customSymptoms = ref<CustomSymptom[]>([])
const newSymptom = ref('')
const supplementVisible = ref(false)
let customSeq = 0

// 症状勾选状态：key 与源 HTML data-key 一致
const checked = ref<Record<string, boolean>>({
  chest: true,
  dizzy: true,
  bp: false,
  sleep: false,
  appetite: false,
  thirsty: false,
})

function toggle(key: string) {
  checked.value[key] = !checked.value[key]
}

function addCustom() {
  const text = newSymptom.value.trim()
  if (!text) return
  customSymptoms.value.push({ id: ++customSeq, text, checked: true })
  newSymptom.value = ''
}

function toggleCustom(item: CustomSymptom) {
  item.checked = !item.checked
}

// 已勾选观察项条数（含自定义），用于 sheet 内文案
const observationCount = computed(
  () =>
    Object.values(checked.value).filter(Boolean).length +
    customSymptoms.value.filter((item) => item.checked).length
)

function openSupplement() {
  supplementVisible.value = true
}

function closeSupplement() {
  supplementVisible.value = false
}

function onSupplemented(count: number) {
  closeSupplement()
  uni.showToast({ title: `已同步给 ${count} 位家人/好友`, icon: 'none' })
}

function back() {
  uni.navigateBack({ delta: 1 })
}
</script>

<template>
  <view class="page-root">
    <scroll-view scroll-y class="page-scroll">
      <view style="padding: 4rpx 26rpx 24rpx">
        <view class="sub-navbar">
          <button class="sub-back" @click="back">
            <image src="/static/icons/back-ink.svg" mode="aspectFit" style="width: 42rpx; height: 42rpx" />
          </button>
          <text class="sub-title">诊前协同整理</text>
          <view class="sub-side"></view>
        </view>

        <!-- 门诊信息 -->
        <view
          style="background: #fff; border-radius: 24rpx; padding: 20rpx 26rpx; margin-bottom: 16rpx; display: flex; align-items: center; gap: 22rpx"
        >
          <view
            style="width: 76rpx; height: 76rpx; border-radius: 22rpx; background: #FFEDE8; display: flex; align-items: center; justify-content: center; flex-shrink: 0"
          >
            <image src="/static/icons/heart-coral.svg" mode="aspectFit" style="width: 38rpx; height: 38rpx" />
          </view>
          <view style="flex: 1; min-width: 0">
            <text style="font-size: 28rpx; font-weight: 800; color: #1A1410">老年医学科 · 张明主任</text>
            <view style="font-size: 22rpx; color: #6B625B; margin-top: 4rpx">09:30 · 明天 · 帮妈整理症状</view>
          </view>
        </view>

        <!-- 症状观察卡 -->
        <view
          style="background: #fff; border-radius: 28rpx; padding: 24rpx 26rpx; margin-bottom: 16rpx; border: 3rpx solid #F0E9E2"
        >
          <view style="font-size: 28rpx; font-weight: 800; color: #1A1410; margin-bottom: 6rpx">症状观察卡</view>
          <view style="font-size: 22rpx; color: #A79E97; margin-bottom: 16rpx">
            勾选妈最近两周的症状，家人可共同补充
          </view>
          <view class="obs-grid">
            <view class="obs-row" :class="{ on: checked.chest }" data-key="chest" @click="toggle('chest')">
              <text class="emoji">💓</text><text class="label">胸闷心慌</text><text class="meta">近2周</text>
            </view>
            <view class="obs-row" :class="{ on: checked.dizzy }" data-key="dizzy" @click="toggle('dizzy')">
              <text class="emoji">😵</text><text class="label">头晕头痛</text><text class="meta">近2周</text>
            </view>
            <view class="obs-row" :class="{ on: checked.bp }" data-key="bp" @click="toggle('bp')">
              <text class="emoji">📈</text><text class="label">血压波动</text><text class="meta">近2周</text>
            </view>
            <view class="obs-row" :class="{ on: checked.sleep }" data-key="sleep" @click="toggle('sleep')">
              <text class="emoji">😴</text><text class="label">睡眠不佳</text><text class="meta">近2周</text>
            </view>
            <view class="obs-row" :class="{ on: checked.appetite }" data-key="appetite" @click="toggle('appetite')">
              <text class="emoji">🍚</text><text class="label">食欲下降</text><text class="meta">近2周</text>
            </view>
            <view class="obs-row" :class="{ on: checked.thirsty }" data-key="thirsty" @click="toggle('thirsty')">
              <text class="emoji">💧</text><text class="label">口渴多尿</text><text class="meta">近2周</text>
            </view>

            <!-- 自定义补充症状 -->
            <view v-for="item in customSymptoms" :key="item.id" class="obs-row on" @click="toggleCustom(item)">
              <text class="emoji">✏️</text>
              <text class="label">{{ item.text }}</text>
              <text class="meta">我补充</text>
            </view>
          </view>

          <view style="display: flex; gap: 12rpx; margin-top: 14rpx">
            <input
              v-model="newSymptom"
              placeholder="自定义症状，如：腿肿"
              placeholder-class="obs-add-ph"
              confirm-type="done"
              style="flex: 1; padding: 16rpx 22rpx; border: 3rpx dashed #D8CFC6; border-radius: 18rpx; font-size: 24rpx; background: #FAF7F3"
              @confirm="addCustom"
            />
            <button
              style="padding: 16rpx 32rpx; background: #FF8C69; color: #fff; border: none; border-radius: 18rpx; font-size: 24rpx; font-weight: 700"
              @click="addCustom"
            >＋ 添加</button>
          </view>
        </view>

        <!-- 主诉草稿卡 -->
        <view class="pre-draft">
          <view class="hd">
            <text class="t">AI 整理主诉草稿</text>
            <text class="tag">可编辑</text>
          </view>
          <view class="bd">
            近两周出现胸闷、心慌，活动后明显，伴头晕、头痛，偶有血压波动。睡眠及食欲欠佳，口渴、多尿症状较前明显。
          </view>
          <view class="ft">
            <view class="chip">😵 头晕头痛</view>
            <view class="chip">💓 胸闷心慌</view>
            <text class="more">等 3 项已纳入</text>
          </view>
        </view>
      </view>
    </scroll-view>

    <!-- 底部CTA（源文件底部「汇总生成主诉草稿」按钮已删除，仅保留主诉补充） -->
    <view class="bottom-cta">
      <button
        style="background: #fff; color: #FF8C69; border: 3rpx solid #FF8C69; border-radius: 22rpx; padding: 16rpx 26rpx; font-size: 24rpx; font-weight: 700"
        @click="openSupplement"
      >同步给家人/好友 · 作为主诉补充</button>
    </view>

    <SupplementSheet
      v-if="supplementVisible"
      :friends="mockSupplementFriends"
      :observation-count="observationCount"
      @cancel="closeSupplement"
      @confirm="onSupplemented"
    />
  </view>
</template>

<style scoped lang="scss">
.obs-add-ph {
  color: $ink-3;
}
</style>
