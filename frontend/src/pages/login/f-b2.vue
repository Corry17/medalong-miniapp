<template>
  <view class="gate-screen gate-b2">
    <GateTop title="选择联系人">
      <template #right>
        <view class="ceg-side">
          <text class="ceg-cancel" @click="cancel">取消</text>
        </view>
      </template>
    </GateTop>

    <scroll-view scroll-y class="gate-scroll">
      <view class="ceg-search">
        <SvgIcon name="icons/search-gray.svg" :size="30" />
        <text>搜索</text>
      </view>

      <view
        v-for="(c, i) in contacts"
        :key="i"
        class="ceg-contact"
        :class="{ on: selected[i] }"
        hover-class="contact-hover"
        @click="toggle(i)"
      >
        <view class="ceg-ava-sm" :style="{ background: c.color }">{{ c.short }}</view>
        <view class="ci">
          <text class="contact-b">{{ c.name }}</text>
          <text class="contact-span">{{ c.desc }}</text>
        </view>
        <text v-if="selected[i]" class="ceg-picked">已选</text>
      </view>
    </scroll-view>

    <view class="ceg-cta-stick">
      <view class="ceg-btn" hover-class="ceg-btn-hover" @click="send">发送邀请（{{ selectedCount }}）</view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, reactive } from 'vue'
import GateTop from '@/components/GateTop.vue'
import SvgIcon from '@/components/SvgIconF.vue'

const contacts = [
  { short: '妈', color: '#F5B971', name: '李秀兰', desc: '选择角色：患者 ▾' },
  { short: '爸', color: '#7FB3D5', name: '李建国', desc: '这个人' },
  { short: '姐', color: '#E8A0BF', name: '李小红', desc: '周末回家吃饭吗' },
  { short: '姨', color: '#B4A0E0', name: '王阿姨', desc: '好的好的' },
]

const selected = reactive<boolean[]>([true, false, false, false])

const selectedCount = computed(() => selected.filter(Boolean).length)

function toggle(i: number) {
  selected[i] = !selected[i]
}

function cancel() {
  uni.navigateBack({ delta: 1 })
}

function send() {
  uni.navigateTo({ url: '/pages/login/f-b3' })
}
</script>

<style scoped lang="scss">
.contact-hover {
  opacity: 0.8;
}

.contact-b {
  display: block;
  font-size: 30rpx;
  color: #2b2530;
  font-weight: bold;
}

.contact-span {
  display: block;
  font-size: 25rpx;
  color: #5e5760;
  margin-top: 4rpx;
}
</style>
