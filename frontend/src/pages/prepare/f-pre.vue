<script setup lang="ts">
/**
 * 诊前协同整理（对齐线上 #pre-consult-view 结构）：
 * 就诊信息条 → 妈妈已说出的主诉 → 勾选您观察到的情况（obs-* 全局样式）→
 * 同步给家人/好友（SupplementSheet）→ AI 主诉草稿（深色卡）。
 */
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import SupplementSheet from '@/components/SupplementSheet.vue'
import { fetchSupplementFriends } from '@/utils/api-family'
import { familyContext } from '@/store/family'
import type { SupplementFriend } from '@/types/family'

interface ObsItem {
  id: string
  label: string
  val: string
}
interface ObsGroup {
  cat: string
  items: ObsItem[]
}

const obsGroups: ObsGroup[] = [
  {
    cat: '用药与身体',
    items: [
      { id: 'med', label: '最近早上忘记吃药', val: '3 次' },
      { id: 'dizzy', label: '头晕 / 起身发晕', val: '本周' },
      { id: 'bp', label: '血压自测偏高', val: '约150' },
    ],
  },
  {
    cat: '日常状态',
    items: [
      { id: 'sleep', label: '睡眠变差', val: '易醒' },
      { id: 'mood', label: '情绪有点低', val: '少出门' },
      { id: 'appetite', label: '饭量减少', val: '胃不适' },
    ],
  },
]

const picked = ref<Record<string, boolean>>({})
const customText = ref('')

function toggle(id: string) {
  picked.value[id] = !picked.value[id]
}

const pickedLabels = computed<string[]>(() => {
  const labels = obsGroups
    .flatMap((g) => g.items)
    .filter((it) => picked.value[it.id])
    .map((it) => it.label)
  if (customText.value.trim()) labels.push(customText.value.trim())
  return labels
})

const pickedCount = computed(() => pickedLabels.value.length)
const countText = computed(() => (pickedCount.value ? `已选 ${pickedCount.value}` : '未选'))

function back() {
  uni.navigateBack()
}

/* ---------- 同步给家人/好友弹层 ---------- */
const supplementVisible = ref(false)
const friends = ref<SupplementFriend[]>([])

onShow(() => {
  if (familyContext.visitId) fetchSupplementFriends(familyContext.visitId).then((d) => (friends.value = d))
})

function openSupplement() {
  supplementVisible.value = true
}
function closeSupplement() {
  supplementVisible.value = false
}
function onSupplemented() {
  supplementVisible.value = false
  uni.showToast({ title: '已同步给家人', icon: 'none' })
}
</script>

<template>
  <view class="fp-screen">
    <view class="fp-nav">
      <view class="fp-back" hover-class="back-hover" @click="back">‹</view>
      <text class="fp-title">诊前协同整理</text>
    </view>

    <scroll-view scroll-y class="fp-scroll">
      <!-- 1. 就诊信息条 -->
      <view
        style="
          background: linear-gradient(135deg, #fff1ea, #ffe7db);
          border-radius: 24rpx;
          padding: 20rpx 26rpx;
          margin-bottom: 18rpx;
          display: flex;
          align-items: center;
          gap: 18rpx;
        "
      >
        <text style="font-size: 34rpx; flex-shrink: 0">🕐</text>
        <view style="font-size: 24rpx; line-height: 1.45">
          <text style="font-weight: 700; color: #1a1a2e">明早 09:30 老年医学科复诊</text>
          <text style="color: #5c5c6d"> · 张明主任。玉兔AI正和妈妈语音整理主诉，您可补充观察。</text>
        </view>
      </view>

      <!-- 2. 妈妈已说出的主诉 -->
      <view class="fp-card">
        <view class="fp-cardhead"><text>💬 妈妈已说出的主诉</text></view>
        <view
          style="
            background: #faf7f3;
            border-radius: 20rpx;
            padding: 20rpx 24rpx;
            font-size: 24rpx;
            line-height: 1.7;
            color: #e8755a;
            font-weight: 600;
          "
        >
          ① 头晕+晨起血压偏高（约150）　② 漏服降压药数次　③ 二甲双胍胃部不适
        </view>
      </view>

      <!-- 3. 勾选您观察到的情况 -->
      <view class="fp-card" style="padding: 8rpx 8rpx 12rpx">
        <view style="display: flex; align-items: center; gap: 14rpx; padding: 22rpx 20rpx 14rpx">
          <text style="font-size: 30rpx">👥</text>
          <text style="font-size: 28rpx; font-weight: 800; color: #1a1a2e">勾选您观察到的情况</text>
          <text style="margin-left: auto; font-size: 22rpx; font-weight: 700; color: #9a9aab">
            {{ countText }}
          </text>
        </view>

        <template v-for="g in obsGroups" :key="g.cat">
          <view class="obs-cat">{{ g.cat }}</view>
          <view
            v-for="it in g.items"
            :key="it.id"
            class="obs-row"
            :class="{ on: picked[it.id] }"
            @click="toggle(it.id)"
          >
            <view class="obs-box"></view>
            <text class="obs-label">{{ it.label }}</text>
            <text class="obs-val">{{ it.val }}</text>
          </view>
        </template>

        <view style="padding: 22rpx 20rpx 8rpx">
          <input
            v-model="customText"
            placeholder="或自己写一句其他观察…"
            style="
              background: #faf7f3;
              border-radius: 20rpx;
              padding: 20rpx 26rpx;
              font-size: 24rpx;
              color: #1a1a2e;
            "
          />
        </view>
      </view>

      <!-- 4. 同步给家人/好友 -->
      <view class="fp-sync" hover-class="sync-hover" @click="openSupplement">
        <text>👥</text>
        <text>同步给家人/好友 · 作为主诉补充</text>
      </view>

      <!-- 5. AI 主诉草稿（深色卡） -->
      <view class="fp-draft">
        <view style="display: flex; align-items: center; gap: 10rpx; margin-bottom: 14rpx">
          <text style="font-size: 26rpx; font-weight: 800">AI 整理主诉草稿</text>
          <text
            style="
              font-size: 20rpx;
              color: #0a8f68;
              background: #e7f7f0;
              padding: 4rpx 14rpx;
              border-radius: 12rpx;
            "
          >
            可编辑
          </text>
        </view>
        <view style="font-size: 24rpx; line-height: 1.85; color: #e9e6f0">
          近两周出现胸闷、心慌，活动后明显，伴头晕、头痛，偶有血压波动。睡眠及食欲欠佳，口渴、多尿症状较前明显。
        </view>
        <view
          v-if="pickedLabels.length"
          style="display: flex; flex-wrap: wrap; gap: 12rpx; margin-top: 16rpx"
        >
          <text
            v-for="l in pickedLabels"
            :key="l"
            style="
              background: rgba(255, 255, 255, 0.14);
              border-radius: 16rpx;
              padding: 6rpx 16rpx;
              font-size: 22rpx;
            "
          >
            {{ l }}
          </text>
          <text style="font-size: 22rpx; opacity: 0.7">等 {{ pickedCount }} 项已纳入</text>
        </view>
      </view>
    </scroll-view>

    <!-- 好友弹层 -->
    <SupplementSheet
      v-if="supplementVisible"
      :friends="friends"
      :observation-count="pickedCount"
      @cancel="closeSupplement"
      @confirm="onSupplemented"
    />
  </view>
</template>

<style scoped lang="scss">
.fp-screen {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #faf7f3;
}
.fp-nav {
  flex-shrink: 0;
  height: 92rpx;
  display: flex;
  align-items: center;
  padding: 0 24rpx;
  gap: 18rpx;
}
.fp-back {
  width: 60rpx;
  height: 60rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 44rpx;
  color: #1a1a2e;
}
.back-hover {
  opacity: 0.6;
}
.fp-title {
  font-size: 30rpx;
  font-weight: 800;
  color: #1a1a2e;
}
.fp-scroll {
  flex: 1;
  min-height: 0;
  padding: 16rpx 28rpx 40rpx;
}
.fp-card {
  background: #fff;
  border-radius: 28rpx;
  padding: 24rpx 26rpx;
  margin-bottom: 18rpx;
}
.fp-cardhead {
  font-size: 28rpx;
  font-weight: 800;
  color: #1a1a2e;
  display: flex;
  align-items: center;
  gap: 12rpx;
  margin-bottom: 16rpx;
}
.fp-sync {
  width: 100%;
  padding: 28rpx;
  background: #fff;
  color: #ff8c69;
  border: 3rpx solid #ff8c69;
  border-radius: 28rpx;
  font-size: 28rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16rpx;
  margin-bottom: 20rpx;
}
.sync-hover {
  opacity: 0.8;
}
.fp-draft {
  background: #2d2a3e;
  border-radius: 28rpx;
  padding: 28rpx;
  color: #fff;
}
</style>
