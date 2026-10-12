<script setup lang="ts">
/**
 * 首页（对应线上 #page-home）：
 * 品牌导航 + 铃铛通知中心；明天就诊渐变大卡；待办条。
 * 大卡“进入远程陪诊室” → switchTab 到伴诊页远程陪伴视图。
 */
import { ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import SvgIcon from '@/components/SvgIconF.vue'
import NotifCenter from '@/components/NotifCenter.vue'
import { fetchHome } from '@/utils/api-family'
import { familyContext, ensureFamily } from '@/store/family'
import type { HomeData } from '@/types/family'

const home = ref<HomeData | null>(null)
const showNotif = ref(false)

onShow(async () => {
  if (await ensureFamily()) home.value = await fetchHome(familyContext.familyId)
})

function enterRoom() {
  // 线上：进入远程陪诊室。工程内为 tab 页页内视图，经全局参数传递。
  getApp<{ globalData?: Record<string, unknown> }>().globalData = {
    ...(getApp().globalData || {}),
    consultView: 'remote',
  }
  uni.switchTab({ url: '/pages/visit/family' })
}

function onNotifGo(target: string) {
  showNotif.value = false
  getApp<{ globalData?: Record<string, unknown> }>().globalData = {
    ...(getApp().globalData || {}),
    consultView: target,
  }
  uni.switchTab({ url: '/pages/visit/family' })
}
</script>

<template>
  <view class="page-root">
    <scroll-view scroll-y class="page-scroll">
      <view class="page-body">
        <!-- 顶部品牌 + 铃铛 -->
        <view class="nav-brand">
          <text class="brand-name">AI 伴诊</text>
          <view class="bell-btn" @click="showNotif = true">
            <SvgIcon name="icons/bell-ink.svg" :size="18" />
            <view class="bell-dot"></view>
          </view>
        </view>

        <!-- 问候大标题（卡外，对齐线上） -->
        <view v-if="home" class="home-hello">{{ home.greeting }}</view>

        <!-- 明天就诊渐变大卡 -->
        <view v-if="home" class="home-hero">
          <view class="hh-head">
            <SvgIcon name="icons/calendar-white.svg" :size="28" />
            <view class="hh-titles">
              <view class="hero-title">{{ home.heroTitle }}</view>
              <view class="hero-sub">{{ home.heroSub }}</view>
            </view>
          </view>

          <view v-for="(v, i) in home.visits" :key="i" class="visit-row">
            <view class="visit-main">
              <view class="vr-line1">
                <text class="visit-time">{{ v.time }}</text>
                <text class="visit-ava">{{ v.avatarText }}</text>
                <text class="visit-name">{{ v.name }}</text>
                <text class="visit-rel">{{ v.relation }}</text>
              </view>
              <view class="visit-detail">{{ v.detail }}</view>
            </view>
            <view
              v-if="v.primary"
              class="visit-cta"
              hover-class="btn-hover"
              :hover-stay-time="40"
              @click="enterRoom"
            >
              进入陪诊室
            </view>
            <view v-else class="visit-cta is-muted">已设提醒</view>
          </view>
        </view>

        <!-- 待办 -->
        <view v-if="home" class="card todo-card" @click="onNotifGo('summary')">
          <view class="todo-ic">
            <SvgIcon name="icons/info-coral.svg" :size="18" />
          </view>
          <view class="todo-main">
            <view class="todo-title">{{ home.todoTitle }}</view>
            <view class="todo-sub">{{ home.todoSub }}</view>
          </view>
          <SvgIcon name="icons/chevron-gray.svg" :size="18" />
        </view>
      </view>
    </scroll-view>

    <!-- 通知中心 -->
    <NotifCenter v-if="showNotif" @close="showNotif = false" @go="onNotifGo" />
  </view>
</template>
