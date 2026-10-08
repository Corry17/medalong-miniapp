<script setup lang="ts">
/**
 * 通知中心（对应线上 openNotifCenter 的底部弹出面板）。
 * bottom sheet：铃铛打开；点通知跳转伴诊页对应视图；全部已读 / 关闭。
 */
import { ref } from 'vue'
import SvgIcon from './SvgIconF.vue'
import { fetchNotifications } from '@/utils/api-family'
import type { AppNotification } from '@/types/family'

const emit = defineEmits<{
  (e: 'close'): void
  /** 点击通知：跳到 consult 页对应视图 */
  (e: 'go', target: AppNotification['target']): void
}>()

const list = ref<AppNotification[]>([])

function load() {
  fetchNotifications().then((d) => {
    list.value = d.map((n) => ({ ...n }))
  })
}
load()

function readAll() {
  list.value.forEach((n) => (n.dot = false))
}

function tapItem(n: AppNotification) {
  n.dot = false
  emit('go', n.target)
}
</script>

<template>
  <view class="notif-mask" @click.self="emit('close')">
    <view class="notif-sheet" @click.stop>
      <view class="notif-handle"></view>
      <view class="notif-head">
        <text class="notif-head-title">通知</text>
        <text class="notif-readall" @click="readAll">全部已读</text>
      </view>
      <view class="notif-tip">重要事项在这里提醒，锁屏只显示“有一条通知”，不显示病情细节</view>

      <scroll-view scroll-y class="notif-scroll">
        <view
          v-for="n in list"
          :key="n.id"
          class="notif-row"
          hover-class="row-hover"
          :hover-stay-time="40"
          @click="tapItem(n)"
        >
          <view class="notif-ic" :style="{ background: n.iconBg, color: n.iconColor }">
            <SvgIcon
              :name="
                n.target === 'pre'
                  ? 'icons/edit-coral.svg'
                  : n.target === 'remote'
                    ? 'icons/video-coral.svg'
                    : 'icons/file-coral.svg'
              "
              :size="19"
            />
          </view>
          <view class="notif-body">
            <view class="notif-title">
              <text>{{ n.title }}</text>
              <view v-if="n.dot" class="notif-newdot"></view>
            </view>
            <view class="notif-sub">{{ n.sub }}</view>
          </view>
          <text class="notif-time">{{ n.time }}</text>
        </view>
      </scroll-view>

      <view class="notif-close" hover-class="btn-hover" @click="emit('close')">关闭</view>
    </view>
  </view>
</template>
