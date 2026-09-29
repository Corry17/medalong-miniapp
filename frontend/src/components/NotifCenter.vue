<script setup lang="ts">
/**
 * 通知中心（对应线上 #notifCenter）。
 * full-screen overlay：铃铛打开；点通知跳转伴诊页对应视图；全部已读。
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
  <view class="center-mask anim-fade-in" @click.self="emit('close')">
    <view class="notif-center" @click.stop>
      <view class="notif-nav">
        <view class="sheet-close" @click="emit('close')">
          <SvgIcon name="icons/x-ink3.svg" :size="16" />
        </view>
        <text class="notif-nav-title">通知</text>
        <text class="notif-readall" @click="readAll">全部已读</text>
      </view>

      <scroll-view scroll-y class="notif-scroll">
        <view class="notif-list">
          <view
            v-for="n in list"
            :key="n.id"
            class="notif-card"
            hover-class="card-hover"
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
                :size="18"
              />
            </view>
            <view class="notif-body">
              <view class="notif-title">{{ n.title }}</view>
              <view class="notif-sub">{{ n.sub }}</view>
              <view class="notif-time">{{ n.time }}</view>
            </view>
            <view v-if="n.dot" class="notif-unread"></view>
          </view>
        </view>
      </scroll-view>
    </view>
  </view>
</template>
