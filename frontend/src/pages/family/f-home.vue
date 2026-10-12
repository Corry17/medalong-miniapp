<script setup lang="ts">
/**
 * 家庭（对应线上 #page-family，注册版 0929）。
 * 页内两个视图（ref，不拆路由）：
 *   list    我的家庭列表（爸妈家/公婆家/我家 + 创建新家庭）
 *   detail  家庭详情：家庭头 / 邀请 / 本月就诊 / 家庭数据入口
 * 线上的 family/detail 独立页已改为页内视图；保留 src/pages/family/f-detail.vue
 * 仅作历史兼容（pages.json 仍保留可达）。
 */
import { onHide } from '@dcloudio/uni-app'
import { ref } from 'vue'
import SvgIcon from '@/components/SvgIconF.vue'
import { fetchFamilyCards, fetchFamilyDetail } from '@/utils/api-family'
import type { FamilyCardData, FamilyDetailData } from '@/types/family'

type FamilyView = 'list' | 'detail'

const view = ref<FamilyView>('list')
const cards = ref<FamilyCardData[]>([])
const detail = ref<FamilyDetailData | null>(null)
const detailTitle = ref('家庭详情')

fetchFamilyCards().then((d) => (cards.value = d))

onHide(() => {
  // 与线上 go() 逻辑一致：离开家庭页回到列表
  view.value = 'list'
})

function goHome() {
  uni.switchTab({ url: '/pages/home/family' })
}

function showDetail(card: FamilyCardData) {
  fetchFamilyDetail(card.id).then((d) => {
    // 以点击的家庭名为权威头
    detail.value = { ...d, name: card.name, countText: `${card.memberCount} 位家人 · 本月 ${card.visits} 次就诊` }
    detailTitle.value = card.name
    view.value = 'detail'
  })
}
function showList() {
  view.value = 'list'
}
function invite() {
  uni.showToast({ title: '邀请家人/朋友功能开发中', icon: 'none' })
}
function createFamily() {
  uni.showToast({ title: '创建家庭功能开发中（上限 5 个）', icon: 'none' })
}
function onDataEntry(title: string) {
  uni.showToast({ title: `${title}（演示）`, icon: 'none' })
}
</script>

<template>
  <view class="page-root">
    <!-- ================= 家庭列表 ================= -->
    <scroll-view v-if="view === 'list'" scroll-y class="page-scroll">
      <view class="page-body family-body">
        <view class="navbar">
          <view class="sub-back" @click="goHome">
            <SvgIcon name="icons/back-ink.svg" :size="18" />
          </view>
          <text class="brand nav-title">家庭</text>
          <view class="nav-side"></view>
        </view>

        <view class="family-section-h">
          我的家庭 <text class="family-section-sub">（{{ cards.length }}/5）</text>
        </view>

        <view
          v-for="c in cards"
          :key="c.id"
          class="card family-card"
          :class="c.current ? 'is-current' : ''"
          @click="showDetail(c)"
        >
          <view class="fc-head">
            <view class="fc-info">
              <view class="fc-name" :class="c.current ? 'is-coral' : ''">{{ c.name }}</view>
              <view class="fc-sub">
                {{ c.memberCount }} 位家人 · 本月 {{ c.visits }} 次就诊
              </view>
            </view>
            <view class="fc-avatars">
              <view
                v-for="(m, i) in c.members"
                :key="i"
                class="fc-ava"
                :style="{ background: m.color }"
              >
                {{ m.name }}
              </view>
            </view>
          </view>
          <view v-if="c.current" class="fc-current-row">
            <SvgIcon name="icons/check-coral.svg" :size="12" />
            <text>当前家庭</text>
          </view>
        </view>

        <view class="create-family" @click="createFamily">
          <SvgIcon name="icons/plus-gray.svg" :size="20" />
          <text>创建新家庭</text>
        </view>

        <view class="family-limit-tip">每个账号最多创建 5 个家庭</view>
      </view>
    </scroll-view>

    <!-- ================= 家庭详情 ================= -->
    <scroll-view v-else-if="view === 'detail' && detail" scroll-y class="page-scroll">
      <view class="page-body family-body">
        <view class="navbar">
          <view class="sub-back" @click="showList">
            <SvgIcon name="icons/back-ink.svg" :size="18" />
          </view>
          <text class="brand nav-title">{{ detailTitle }}</text>
          <view class="nav-side"></view>
        </view>

        <!-- 家庭信息头 -->
        <view class="family-hero">
          <view class="fh-name">{{ detail.name }}</view>
          <view class="fh-count">{{ detail.countText }}</view>
          <view class="fh-tags">
            <view v-for="(m, i) in detail.members" :key="i" class="fh-tag">
              {{ m.emoji }} {{ m.name }}（{{ m.role }}）
            </view>
          </view>
        </view>

        <!-- 邀请 -->
        <view class="invite-btn" @click="invite">
          <SvgIcon name="icons/userplus-white.svg" :size="18" />
          <text>邀请家人/朋友</text>
        </view>

        <!-- 本月就诊 -->
        <view class="detail-section-h">本月就诊</view>
        <view v-for="v in detail.visits" :key="v.date + v.name" class="card visit-detail-card">
          <view class="vd-head">
            <view class="vd-date" :class="v.statusKind === 'coral' ? 'is-coral' : ''">
              {{ v.date }}
            </view>
            <view class="vd-info">
              <view class="vd-title">{{ v.name }} · {{ v.department }}</view>
              <view class="vd-doctor">{{ v.doctor }}</view>
            </view>
            <view class="vd-status" :class="v.statusKind === 'coral' ? 'is-coral' : ''">
              {{ v.status }}
            </view>
          </view>
          <view class="vd-desc">{{ v.desc }}</view>
        </view>

        <!-- 家庭数据入口 -->
        <view class="detail-section-h has-top-gap">家庭数据</view>
        <view
          v-for="d in detail.dataEntries"
          :key="d.id"
          class="card data-entry-card"
          @click="onDataEntry(d.title)"
        >
          <view class="de-ic" :style="{ background: d.iconBg }">
            <SvgIcon
              :name="
                d.id === 'd1'
                  ? 'icons/users-coral.svg'
                  : d.id === 'd2'
                    ? 'icons/calendar-blue.svg'
                    : 'icons/heart-green.svg'
              "
              :size="18"
            />
          </view>
          <view class="de-body">
            <view class="de-title">{{ d.title }}</view>
            <view class="de-sub">{{ d.sub }}</view>
          </view>
          <SvgIcon name="icons/chevron-gray.svg" :size="18" />
        </view>

        <view class="family-foot-note">就诊记录归属家庭空间，家庭成员共同可见</view>
      </view>
    </scroll-view>
  </view>
</template>
