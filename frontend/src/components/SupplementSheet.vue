<script setup lang="ts">
/**
 * 主诉补充弹层（对应源 HTML 动态创建的 #scs-mask，底部 sheet + 微信好友多选）。
 * 每次打开都是全新实例，初始无选中；确认时返回选中数量。
 */
import { computed, ref } from 'vue'
import type { SupplementFriend } from '@/types/family'

const props = defineProps<{
  friends: SupplementFriend[]
  observationCount: number
}>()

const emit = defineEmits<{
  (e: 'cancel'): void
  (e: 'confirm', count: number): void
}>()

// 内部选中集合（不修改传入数据）
const selected = ref<Set<string>>(new Set())

function toggle(f: SupplementFriend) {
  const next = new Set(selected.value)
  if (next.has(f.id)) next.delete(f.id)
  else next.add(f.id)
  selected.value = next
}

const count = computed(() => selected.value.size)

function confirmSend() {
  if (count.value > 0) emit('confirm', count.value)
}
</script>

<template>
  <view class="mask anim-fade-in" @click.self="emit('cancel')">
    <view class="sheet anim-sheet-up">
      <view class="hd-row">
        <text class="hd-title">选择微信家人/好友</text>
        <text class="hd-count">已选 {{ count }} 位</text>
      </view>
      <view class="desc">
        将你观察到的{{ observationCount || '' }}条情况作为主诉补充发送，他们可继续补充后同步给妈妈的就诊卡
      </view>

      <scroll-view scroll-y class="friend-list">
        <view
          v-for="f in props.friends"
          :key="f.id"
          class="scs-row"
          hover-class="scs-row-hover"
          :hover-stay-time="40"
          @click="toggle(f)"
        >
          <view class="fava">{{ f.avatarText }}</view>
          <view class="finfo">
            <view class="fname">{{ f.name }}</view>
            <view class="frel">{{ f.relation }}</view>
          </view>
          <view class="scs-box" :class="{ on: selected.has(f.id) }">
            <text v-if="selected.has(f.id)" class="tick"></text>
          </view>
        </view>
      </scroll-view>

      <view class="btn-row">
        <button class="btn-cancel" @click="emit('cancel')">取消</button>
        <button class="btn-send" :class="{ can: count > 0 }" :disabled="count === 0" @click="confirmSend">
          发送主诉补充
        </button>
      </view>
    </view>
  </view>
</template>

<style scoped lang="scss">
.mask {
  position: absolute;
  inset: 0;
  z-index: 250;
  background: rgba(26, 20, 16, 0.45);
  display: flex;
  align-items: flex-end;
}

.sheet {
  width: 100%;
  background: #fff;
  border-radius: 44rpx 44rpx 0 0;
  padding: 36rpx 36rpx;
  padding-bottom: calc(36rpx + constant(safe-area-inset-bottom));
  padding-bottom: calc(36rpx + env(safe-area-inset-bottom));
}

.hd-row {
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.hd-title {
  font-size: 32rpx;
  font-weight: 800;
  color: #1a1410;
}

.hd-count {
  margin-left: auto;
  font-size: 24rpx;
  color: #a79e97;
}

.desc {
  font-size: 24rpx;
  color: #6b625b;
  padding: 12rpx 0 20rpx;
  line-height: 1.6;
}

.friend-list {
  max-height: 520rpx;
}

.scs-row {
  display: flex;
  align-items: center;
  gap: 24rpx;
  padding: 24rpx 8rpx;
  border-bottom: 1rpx solid #f0e9e2;
}

.scs-row-hover {
  background: #faf7f3;
}

.fava {
  width: 80rpx;
  height: 80rpx;
  border-radius: 20rpx;
  background: #ffede8;
  color: #ff8c69;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 30rpx;
  font-weight: 800;
  flex-shrink: 0;
}

.finfo {
  flex: 1;
}

.fname {
  font-size: 28rpx;
  font-weight: 700;
  color: #1a1410;
}

.frel {
  font-size: 22rpx;
  color: #6b625b;
  margin-top: 2rpx;
}

.scs-box {
  width: 42rpx;
  height: 42rpx;
  border-radius: 50%;
  border: 3rpx solid #ddd2ca;
  flex-shrink: 0;
  position: relative;

  &.on {
    background: #ff8c69;
    border-color: #ff8c69;
  }
}

.tick {
  position: absolute;
  left: 12rpx;
  top: 4rpx;
  width: 10rpx;
  height: 18rpx;
  border: solid #fff;
  border-width: 0 3rpx 3rpx 0;
  transform: rotate(45deg);
}

.btn-row {
  display: flex;
  gap: 20rpx;
  margin-top: 28rpx;
}

.btn-cancel,
.btn-send {
  flex: 1;
  height: 90rpx;
  border: none;
  border-radius: 26rpx;
  font-size: 28rpx;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
}

.btn-cancel {
  background: #faf7f3;
  color: #6b625b;
}

.btn-send {
  background: #e8e0db;
  color: #b3a8a2;

  &.can {
    background: linear-gradient(140deg, #ff9a78, #f56a44);
    color: #fff;
  }
}
</style>
