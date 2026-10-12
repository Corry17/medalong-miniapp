<script setup lang="ts">
/**
 * 我的（对应线上 #page-me，注册版 0929）。
 * 7 个页内视图（ref，不拆路由）：
 *   main     主视图：用户卡 / 角色切换 / 反馈与账户入口
 *   settings 设置：隐私（授权可见）/ 通知 / 关于
 *   member   我的套餐：4 档 + CTA
 *   fb       纠正反馈：问题类型 chips + 补充说明
 *   log      操作记录
 *   edit     编辑资料
 *   phone    绑定手机
 * 退出登录用 LogoutSheet 组件（页内 ref）。
 */
import { onHide } from '@dcloudio/uni-app'
import { computed, ref } from 'vue'
import SvgIcon from '@/components/SvgIconF.vue'
import NotifCenter from '@/components/NotifCenter.vue'
import LogoutSheet from '@/components/LogoutSheet.vue'
import { familyContext, ensureFamily } from '@/store/family'
import {
  fetchLogs,
  fetchPlans,
  fetchProfile,
} from '@/utils/api-family'
import type { LogEntry, PlanId, PlanOption, UserProfile } from '@/types/family'

type MeView = 'main' | 'settings' | 'member' | 'fb' | 'log' | 'edit' | 'phone'

const view = ref<MeView>('main')
const profile = ref<UserProfile | null>(null)
const plans = ref<PlanOption[]>([])
const logs = ref<LogEntry[]>([])
const showNotif = ref(false)
const showLogout = ref(false)

fetchProfile().then((d) => (profile.value = d))
fetchPlans().then((d) => (plans.value = d.map((p) => ({ ...p }))))
void (async () => {
  if (await ensureFamily()) logs.value = await fetchLogs(familyContext.familyId)
})()

onHide(() => {
  // 与线上 go() 一致：离开我的页回到主视图
  view.value = 'main'
})

function goView(v: MeView) {
  view.value = v
}

/* ============ 角色切换 ============ */
const role = ref<'family' | 'patient'>('family')
function switchRole(r: 'family' | 'patient') {
  if (r === 'patient') {
    // 演示：患者端不在本工程，弹提示并自动切回家属
    uni.showModal({
      title: '提示',
      content: '已切换到患者视角（演示：玉兔伴诊患者端）',
      showCancel: false,
      success: () => (role.value = 'family'),
    })
  }
  role.value = r
}

/* ============ 套餐 ============ */
const PLAN_CTA: Record<PlanId, string> = {
  trial: '免费体验',
  single: '立即开通 · ¥19.9/次',
  quarter: '立即开通 · ¥99/季度',
  year: '立即开通 · ¥299/年',
}
const selectedPlanId = ref<PlanId>('single')
const ctaText = computed(() => PLAN_CTA[selectedPlanId.value])
function pickPlan(p: PlanOption) {
  selectedPlanId.value = p.id
}
function pay() {
  uni.showToast({ title: '演示环境：支付流程暂未接入', icon: 'none' })
}

/* ============ 纠正反馈 ============ */
const fbTags = ['药名/剂量记错', '说话人认错了', '医嘱理解反了', '诊断标签不对', '其他']
const pickedFb = ref<Set<string>>(new Set())
const fbText = ref('')
const submitBtn = ref<{ done: boolean }>({ done: false })
function toggleFb(tag: string) {
  if (pickedFb.value.has(tag)) pickedFb.value.delete(tag)
  else pickedFb.value.add(tag)
  pickedFb.value = new Set(pickedFb.value)
}
function submitFb() {
  submitBtn.value.done = true
  setTimeout(() => {
    submitBtn.value.done = false
    view.value = 'main'
  }, 1200)
}

/* ============ 编辑资料 ============ */
const editName = ref('小敏')
const editRelation = ref('王秀兰的女儿')
const saveBtn = ref<{ done: boolean }>({ done: false })
function saveProfile() {
  if (profile.value) profile.value.nickname = editName.value || '小敏'
  saveBtn.value.done = true
  setTimeout(() => {
    saveBtn.value.done = false
    view.value = 'main'
  }, 900)
}

/* ============ 手机 ============ */
function sendCode() {
  uni.showToast({ title: '验证码已发送（演示）', icon: 'none' })
}
function confirmBind() {
  uni.showToast({ title: '手机号已更新（演示）', icon: 'none' })
  view.value = 'main'
}

/* ============ 设置开关 ============ */
const switches = ref({
  medRemind: true,
  visitRemind: true,
  emergency: true,
})

/* ============ 退出 ============ */
function doLogout() {
  showLogout.value = false
  // 回到门禁入口（授权撤回生效）
  uni.reLaunch({ url: '/pages/login/f-a1' })
}
</script>

<template>
  <view class="page-root">
    <!-- ================= 主视图 main ================= -->
    <scroll-view v-if="view === 'main'" scroll-y class="page-scroll">
      <view class="page-body">
        <view class="navbar">
          <view style="width: 64rpx"></view>
          <text class="brand">我的</text>
          <view
            class="bell-btn"
            hover-class="card-hover"
            :hover-stay-time="40"
            @click="showNotif = true"
          >
            <SvgIcon name="icons/bell-ink.svg" :size="20" />
            <view class="bell-dot"></view>
          </view>
        </view>

        <!-- 用户信息卡 -->
        <view class="card" style="background: linear-gradient(135deg, #fff0eb, #ffe0d6); padding: 40rpx" @click="goView('edit')">
          <view style="display: flex; align-items: center; gap: 28rpx; margin-bottom: 32rpx">
            <view
              style="width: 112rpx; height: 112rpx; border-radius: 50%; background: #f56a44; color: #fff; display: flex; align-items: center; justify-content: center; font-size: 44rpx; font-weight: 700; flex-shrink: 0"
            >
              我
            </view>
            <view style="flex: 1; min-width: 0">
              <view style="display: flex; align-items: center; gap: 16rpx; margin-bottom: 8rpx; flex-wrap: wrap">
                <text style="font-size: 40rpx; font-weight: 700; color: #1a1a2e">{{ profile ? profile.nickname : '小敏' }}</text>
                <text class="vis-tag" style="background: #f0f0f0">{{ profile ? profile.planLabel : '免费体验版' }}</text>
                <view @click="goView('edit')">
                  <SvgIcon name="icons/edit-coral.svg" :size="16" />
                </view>
              </view>
              <view style="font-size: 24rpx; color: #5c5c6d">
                {{ profile ? profile.phoneMasked : '138****3800' }} · {{ profile ? profile.relation : '王秀兰的女儿' }} · 家属端账号
              </view>
            </view>
          </view>
          <button
            style="width: 100%; padding: 24rpx; background: linear-gradient(135deg, #ff8c69, #f5603d); color: #fff; border: none; border-radius: 24rpx; font-size: 28rpx; font-weight: 700; display: flex; align-items: center; justify-content: center"
            @click.stop="goView('member')"
          >
            升级套餐
            <text style="margin-left: auto; font-size: 24rpx; font-weight: 600">
              本月体验剩 {{ profile ? profile.trialLeft : 1 }} 次
            </text>
          </button>
        </view>

        <!-- 角色切换 -->
        <view style="display: flex; gap: 18rpx; margin-bottom: 28rpx">
          <button
            style="flex: 1; padding: 22rpx; font-size: 26rpx; font-weight: 700; border-radius: 24rpx; border: none; background: #f56a44; color: #fff"
            :style="role === 'family' ? 'background:#f56a44;color:#fff;border:none' : 'background:#fff;color:#1a1a2e;border:3rpx solid #e8e2db'"
            @click="switchRole('family')"
          >
            我是家属
          </button>
          <button
            style="flex: 1; padding: 22rpx; font-size: 26rpx; font-weight: 700; border-radius: 24rpx"
            :style="role === 'patient' ? 'background:#f56a44;color:#fff;border:none' : 'background:#fff;color:#1a1a2e;border:3rpx solid #e8e2db'"
            @click="switchRole('patient')"
          >
            我要就诊
          </button>
        </view>

        <view style="font-size: 30rpx; font-weight: 700; color: #1a1a2e; margin-bottom: 24rpx">反馈与账户</view>

        <!-- 操作记录 -->
        <view class="card" style="display: flex; align-items: center; gap: 28rpx; padding: 28rpx 32rpx" @click="goView('log')">
          <view style="width: 72rpx; height: 72rpx; border-radius: 20rpx; background: #ebf5ff; display: flex; align-items: center; justify-content: center; flex-shrink: 0">
            <SvgIcon name="icons/file-coral.svg" :size="18" />
          </view>
          <view style="flex: 1">
            <view style="font-size: 28rpx; font-weight: 700; color: #1a1a2e">操作记录</view>
            <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 4rpx">查看家人的修改与核对记录</view>
          </view>
          <SvgIcon name="icons/chevron-gray.svg" :size="18" />
        </view>

        <!-- 设置 -->
        <view class="card" style="display: flex; align-items: center; gap: 28rpx; padding: 28rpx 32rpx" @click="goView('settings')">
          <view style="width: 72rpx; height: 72rpx; border-radius: 20rpx; background: #fff0eb; display: flex; align-items: center; justify-content: center; flex-shrink: 0">
            <SvgIcon name="icons/settings-coral.svg" :size="18" />
          </view>
          <view style="flex: 1">
            <view style="font-size: 28rpx; font-weight: 700; color: #1a1a2e">设置</view>
            <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 4rpx">隐私 · 通知 · 关于</view>
          </view>
          <SvgIcon name="icons/chevron-gray.svg" :size="18" />
        </view>

        <!-- 绑定手机 -->
        <view class="card" style="display: flex; align-items: center; gap: 28rpx; padding: 28rpx 32rpx" @click="goView('phone')">
          <view style="width: 72rpx; height: 72rpx; border-radius: 20rpx; background: #ebf5ff; display: flex; align-items: center; justify-content: center; flex-shrink: 0">
            <SvgIcon name="icons/phone-blue.svg" :size="18" />
          </view>
          <view style="flex: 1">
            <view style="font-size: 28rpx; font-weight: 700; color: #1a1a2e">绑定手机</view>
            <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 4rpx">用于登录和家人联系</view>
          </view>
          <text class="vis-tag" style="letter-spacing: 1rpx">{{ profile ? profile.phoneMasked : '138****3800' }}</text>
        </view>

        <!-- 纠正反馈 -->
        <view class="card" style="display: flex; align-items: center; gap: 28rpx; padding: 28rpx 32rpx" @click="goView('fb')">
          <view style="width: 72rpx; height: 72rpx; border-radius: 20rpx; background: #fff0eb; display: flex; align-items: center; justify-content: center; flex-shrink: 0">
            <SvgIcon name="icons/chat-coral.svg" :size="18" />
          </view>
          <view style="flex: 1">
            <view style="font-size: 28rpx; font-weight: 700; color: #1a1a2e">玉兔AI 说得不对？</view>
            <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 4rpx">纠正 AI 摘要 / 反馈问题</view>
          </view>
          <SvgIcon name="icons/chevron-gray.svg" :size="18" />
        </view>

        <!-- 退出登录 -->
        <view class="card" style="display: flex; align-items: center; gap: 28rpx; padding: 28rpx 32rpx" @click="showLogout = true">
          <view style="width: 72rpx; height: 72rpx; border-radius: 20rpx; background: #fdecec; display: flex; align-items: center; justify-content: center; flex-shrink: 0">
            <SvgIcon name="icons/logout-red.svg" :size="18" />
          </view>
          <view style="flex: 1">
            <view style="font-size: 28rpx; font-weight: 700; color: #1a1a2e">退出登录</view>
            <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 4rpx">退出后需要重新登录</view>
          </view>
          <SvgIcon name="icons/chevron-gray.svg" :size="18" />
        </view>
      </view>
    </scroll-view>

    <!-- ================= 设置 settings ================= -->
    <scroll-view v-if="view === 'settings'" scroll-y class="page-scroll">
      <view class="page-body">
        <view class="navbar">
          <button class="back-btn" @click="goView('main')">
            <SvgIcon name="icons/back-ink.svg" :size="22" />
          </button>
          <text class="brand">设置</text>
          <view style="width: 80rpx"></view>
        </view>

        <!-- 隐私 -->
        <view class="set-group-title">隐私 · 谁能看到家人的就诊信息</view>
        <view class="card" style="padding: 8rpx 32rpx">
          <view class="set-row">
            <view style="flex: 1">
              <view style="font-size: 28rpx; font-weight: 700; color: #1a1a2e">就诊卡 · 主诉</view>
              <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 6rpx">看病原因、症状，进诊室前给医生看</view>
            </view>
            <text class="vis-tag">家人可见</text>
          </view>
          <view class="set-row">
            <view style="flex: 1">
              <view style="font-size: 28rpx; font-weight: 700; color: #1a1a2e">诊室转写文字</view>
              <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 6rpx">诊中说的话（只有文字，不存录音）</view>
            </view>
            <text class="vis-tag">家人可见</text>
          </view>
          <view class="set-row" style="border-bottom: none">
            <view style="flex: 1">
              <view style="font-size: 28rpx; font-weight: 700; color: #1a1a2e">就诊摘要</view>
              <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 6rpx">看完病的大白话总结</view>
            </view>
            <text class="vis-tag">家人可见</text>
          </view>
        </view>

        <!-- 通知提醒 -->
        <view class="set-group-title">通知提醒</view>
        <view class="card" style="padding: 8rpx 32rpx">
          <view class="set-row">
            <view style="flex: 1">
              <view style="font-size: 28rpx; font-weight: 700; color: #1a1a2e">吃药提醒</view>
              <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 6rpx">到点提醒，没确认会通知家人</view>
            </view>
            <view
              style="position: relative; width: 84rpx; height: 48rpx; border-radius: 48rpx; background: #d4ccc4; transition: 0.25s; flex-shrink: 0"
              :style="{ background: switches.medRemind ? '#f56a44' : '#d4ccc4' }"
              @click="switches.medRemind = !switches.medRemind"
            >
              <view
                style="position: absolute; top: 4rpx; left: 4rpx; width: 40rpx; height: 40rpx; border-radius: 50%; background: #fff; transition: 0.25s; box-shadow: 0 2rpx 6rpx rgba(0, 0, 0, 0.15)"
                :style="{ transform: switches.medRemind ? 'translateX(36rpx)' : 'translateX(0)' }"
              ></view>
            </view>
          </view>
          <view class="set-row">
            <view style="flex: 1">
              <view style="font-size: 28rpx; font-weight: 700; color: #1a1a2e">检查 · 复诊提醒</view>
              <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 6rpx">提前 3 天 / 1 天 / 当天三次</view>
            </view>
            <view
              style="position: relative; width: 84rpx; height: 48rpx; border-radius: 48rpx; background: #d4ccc4; transition: 0.25s; flex-shrink: 0"
              :style="{ background: switches.visitRemind ? '#f56a44' : '#d4ccc4' }"
              @click="switches.visitRemind = !switches.visitRemind"
            >
              <view
                style="position: absolute; top: 4rpx; left: 4rpx; width: 40rpx; height: 40rpx; border-radius: 50%; background: #fff; transition: 0.25s; box-shadow: 0 2rpx 6rpx rgba(0, 0, 0, 0.15)"
                :style="{ transform: switches.visitRemind ? 'translateX(36rpx)' : 'translateX(0)' }"
              ></view>
            </view>
          </view>
          <view class="set-row" style="border-bottom: none">
            <view style="flex: 1">
              <view style="font-size: 28rpx; font-weight: 700; color: #1a1a2e">紧急情况联系家人</view>
              <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 6rpx">提到危险信号时提醒女儿</view>
            </view>
            <view
              style="position: relative; width: 84rpx; height: 48rpx; border-radius: 48rpx; background: #d4ccc4; transition: 0.25s; flex-shrink: 0"
              :style="{ background: switches.emergency ? '#f56a44' : '#d4ccc4' }"
              @click="switches.emergency = !switches.emergency"
            >
              <view
                style="position: absolute; top: 4rpx; left: 4rpx; width: 40rpx; height: 40rpx; border-radius: 50%; background: #fff; transition: 0.25s; box-shadow: 0 2rpx 6rpx rgba(0, 0, 0, 0.15)"
                :style="{ transform: switches.emergency ? 'translateX(36rpx)' : 'translateX(0)' }"
              ></view>
            </view>
          </view>
        </view>

        <!-- 关于 -->
        <view class="set-group-title">关于</view>
        <view class="card" style="padding: 8rpx 32rpx">
          <view class="set-row">
            <view style="flex: 1">
              <view style="font-size: 28rpx; font-weight: 700; color: #1a1a2e">版本信息</view>
              <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 6rpx">广州 AI+ 软件应用赛演示原型</view>
            </view>
            <text class="vis-tag">v2.0.0</text>
          </view>
          <view class="set-row" style="border-bottom: none">
            <view style="flex: 1">
              <view style="font-size: 28rpx; font-weight: 700; color: #1a1a2e">用户协议 · 隐私政策</view>
              <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 6rpx">不录音不保存音频 · 文本可删</view>
            </view>
            <SvgIcon name="icons/chevron-gray.svg" :size="18" />
          </view>
        </view>
      </view>
    </scroll-view>

    <!-- ================= 我的套餐 member ================= -->
    <scroll-view v-if="view === 'member'" scroll-y class="page-scroll">
      <view class="page-body">
        <view class="navbar" style="padding: 4rpx 4rpx 16rpx">
          <button class="back-btn" style="width: 72rpx; height: 72rpx; border-radius: 22rpx" @click="goView('main')">
            <SvgIcon name="icons/back-ink.svg" :size="20" />
          </button>
          <text class="brand" style="font-size: 36rpx">我的套餐</text>
          <view style="width: 72rpx"></view>
        </view>

        <!-- 当前套餐 -->
        <view class="card" style="padding: 30rpx 32rpx; margin-bottom: 20rpx; background: linear-gradient(135deg, #fff3ed, #ffe8de)">
          <view style="display: flex; align-items: center; justify-content: space-between">
            <text style="font-size: 32rpx; font-weight: 800; color: #1a1a2e">当前：免费体验版</text>
            <text style="background: #f56a44; color: #fff; padding: 6rpx 18rpx; border-radius: 18rpx; font-size: 20rpx; font-weight: 700">含 1 次完整就诊协同</text>
          </view>
          <view style="font-size: 24rpx; color: #5c5c6d; margin-top: 14rpx; line-height: 1.6">就诊卡 · 30 分钟转写 · 家属协同 · 摘要及待办</view>
        </view>

        <!-- 四档 -->
        <view class="card" style="padding: 30rpx 32rpx; margin-bottom: 20rpx">
          <view style="font-size: 26rpx; font-weight: 800; color: #1a1a2e; margin-bottom: 22rpx">升级会员，家人就医全程有人帮</view>
          <view
            v-for="(p, i) in plans"
            :key="p.id"
            class="plan-opt"
            :style="[
              i > 0 ? 'margin-top: 18rpx' : '',
              p.id === selectedPlanId
                ? 'border: 4rpx solid #f56a44; background: #fff6f3'
                : 'border: 4rpx solid #e8e2db; background: #fff',
            ]"
            @click="pickPlan(p)"
          >
            <view style="flex: 1; min-width: 0">
              <text style="font-size: 26rpx; font-weight: 800; color: #1a1a2e">{{ p.name }}</text>
              <view style="font-size: 22rpx; color: #5c5c6d; margin-top: 4rpx; line-height: 1.55">{{ p.desc }}</view>
            </view>
            <text style="font-size: 32rpx; font-weight: 800; color: #f56a44; flex-shrink: 0">
              {{ p.price }}<text style="font-size: 20rpx; color: #9a9aab; font-weight: 600">{{ p.priceSuffix }}</text>
            </text>
          </view>
        </view>

        <button
          style="width: 100%; background: #f56a44; color: #fff; border: none; border-radius: 26rpx; padding: 26rpx; font-size: 28rpx; font-weight: 700"
          @click="pay"
        >
          {{ ctaText }}
        </button>
        <view style="text-align: center; padding: 20rpx 40rpx 28rpx; color: #9a9aab; font-size: 20rpx">
          到期前 3 天提醒，不自动扣费 · 可随时取消
        </view>
      </view>
    </scroll-view>

    <!-- ================= 纠正反馈 fb ================= -->
    <scroll-view v-if="view === 'fb'" scroll-y class="page-scroll">
      <view class="page-body">
        <view class="navbar" style="padding: 4rpx 4rpx 16rpx">
          <button class="back-btn" style="width: 72rpx; height: 72rpx; border-radius: 22rpx" @click="goView('main')">
            <SvgIcon name="icons/back-ink.svg" :size="20" />
          </button>
          <text class="brand" style="font-size: 36rpx">玉兔AI 说得不对？</text>
          <view style="width: 72rpx"></view>
        </view>

        <view style="font-size: 24rpx; color: #5c5c6d; padding: 4rpx 4rpx 18rpx; line-height: 1.6">
          选一条有问题的记录，告诉我们哪里不对，玉兔会越用越准。
        </view>

        <view class="card" style="padding: 26rpx 30rpx; margin-bottom: 18rpx">
          <view style="font-size: 22rpx; color: #9a9aab; margin-bottom: 10rpx">8月15日 · 就诊摘要</view>
          <view style="font-size: 26rpx; color: #1a1a2e; line-height: 1.6">
            记录为「氨氯地平 5mg 每天两次」，实际是每天一次
          </view>
        </view>

        <view class="card" style="padding: 28rpx 30rpx; margin-bottom: 20rpx">
          <view style="font-size: 26rpx; font-weight: 800; margin-bottom: 20rpx">问题出在哪？</view>
          <view style="display: flex; flex-wrap: wrap; gap: 14rpx">
            <button
              v-for="tag in fbTags"
              :key="tag"
              class="fb-chip"
              :class="pickedFb.has(tag) ? 'fb-chip-on' : ''"
              @click="toggleFb(tag)"
            >
              {{ tag }}
            </button>
          </view>
          <textarea
            v-model="fbText"
            placeholder="补充说明正确的内容…（选填）"
            placeholder-style="color: #9a9aab"
            style="width: 100%; margin-top: 22rpx; border: 3rpx solid #e8e2db; border-radius: 22rpx; padding: 20rpx 24rpx; font-size: 24rpx; min-height: 136rpx; background: #faf7f3; box-sizing: border-box"
          />
        </view>

        <button
          style="width: 100%; color: #fff; border: none; border-radius: 26rpx; padding: 26rpx; font-size: 28rpx; font-weight: 700"
          :style="{ background: submitBtn.done ? '#10b981' : '#f56a44' }"
          @click="submitFb"
        >
          {{ submitBtn.done ? '✓ 已收到，我们会尽快核对' : '提交纠正' }}
        </button>
      </view>
    </scroll-view>

    <!-- ================= 操作记录 log ================= -->
    <scroll-view v-if="view === 'log'" scroll-y class="page-scroll">
      <view class="page-body">
        <view class="navbar" style="padding: 4rpx 4rpx 16rpx">
          <button class="back-btn" style="width: 72rpx; height: 72rpx; border-radius: 22rpx" @click="goView('main')">
            <SvgIcon name="icons/back-ink.svg" :size="20" />
          </button>
          <text class="brand" style="font-size: 36rpx">操作记录</text>
          <view style="width: 72rpx"></view>
        </view>

        <view class="card" style="padding: 6rpx 30rpx">
          <view
            v-for="(l, i) in logs"
            :key="l.id"
            class="log-row"
            :style="i === logs.length - 1 ? 'border-bottom: none' : ''"
          >
            <view class="log-dot" :style="{ background: l.dotBg }">
              <SvgIcon
                :name="
                  i === 0
                    ? 'icons/check-coral-small.svg'
                    : i === 1
                      ? 'icons/edit-amber-small.svg'
                      : i === 2
                        ? 'icons/eye-blue-small.svg'
                        : 'icons/user-green-small.svg'
                "
                :size="14"
              />
            </view>
            <view style="flex: 1; min-width: 0">
              <view style="font-size: 24rpx; font-weight: 700; color: #1a1a2e">{{ l.action }}</view>
              <view style="font-size: 22rpx; color: #9a9aab; margin-top: 4rpx">{{ l.detail }}</view>
            </view>
            <text style="font-size: 20rpx; color: #9a9aab; flex-shrink: 0">{{ l.time }}</text>
          </view>
        </view>
      </view>
    </scroll-view>

    <!-- ================= 编辑资料 edit ================= -->
    <scroll-view v-if="view === 'edit'" scroll-y class="page-scroll">
      <view class="page-body">
        <view class="navbar" style="padding: 4rpx 4rpx 16rpx">
          <button class="back-btn" style="width: 72rpx; height: 72rpx; border-radius: 22rpx" @click="goView('main')">
            <SvgIcon name="icons/back-ink.svg" :size="20" />
          </button>
          <text class="brand" style="font-size: 36rpx">编辑资料</text>
          <view style="width: 72rpx"></view>
        </view>

        <view class="card" style="padding: 36rpx 32rpx; margin-bottom: 20rpx; text-align: center">
          <view
            style="width: 128rpx; height: 128rpx; border-radius: 50%; background: #f56a44; color: #fff; display: flex; align-items: center; justify-content: center; font-size: 52rpx; font-weight: 700; margin: 0 auto 16rpx"
          >
            我
          </view>
          <text style="font-size: 24rpx; color: #f56a44; font-weight: 700">更换头像</text>
        </view>

        <view class="card" style="padding: 8rpx 32rpx; margin-bottom: 20rpx">
          <view class="set-row">
            <text style="flex: 1; font-size: 26rpx; font-weight: 700; color: #1a1a2e">昵称</text>
            <input v-model="editName" style="border: none; background: none; text-align: right; font-size: 26rpx; color: #5c5c6d; width: 240rpx" />
          </view>
          <view class="set-row" style="border-bottom: none">
            <text style="flex: 1; font-size: 26rpx; font-weight: 700; color: #1a1a2e">与家人的关系</text>
            <input v-model="editRelation" style="border: none; background: none; text-align: right; font-size: 26rpx; color: #5c5c6d; width: 280rpx" />
          </view>
        </view>

        <button
          style="width: 100%; color: #fff; border: none; border-radius: 26rpx; padding: 26rpx; font-size: 28rpx; font-weight: 700"
          :style="{ background: saveBtn.done ? '#10b981' : '#f56a44' }"
          @click="saveProfile"
        >
          {{ saveBtn.done ? '✓ 已保存' : '保存' }}
        </button>
      </view>
    </scroll-view>

    <!-- ================= 绑定手机 phone ================= -->
    <scroll-view v-if="view === 'phone'" scroll-y class="page-scroll">
      <view class="page-body">
        <view class="navbar" style="padding: 4rpx 4rpx 16rpx">
          <button class="back-btn" style="width: 72rpx; height: 72rpx; border-radius: 22rpx" @click="goView('main')">
            <SvgIcon name="icons/back-ink.svg" :size="20" />
          </button>
          <text class="brand" style="font-size: 36rpx">绑定手机</text>
          <view style="width: 72rpx"></view>
        </view>

        <view class="card" style="padding: 36rpx 32rpx; margin-bottom: 20rpx">
          <view style="font-size: 24rpx; color: #5c5c6d; margin-bottom: 24rpx">
            手机号用于登录、接收家人提醒和紧急联系
          </view>
          <view style="display: flex; gap: 16rpx; align-items: center; border: 3rpx solid #e8e2db; border-radius: 22rpx; padding: 0 24rpx; background: #faf7f3">
            <text style="font-size: 26rpx; color: #9a9aab">+86</text>
            <input
              :value="profile ? profile.phoneMasked : '138****3800'"
              style="flex: 1; border: none; background: none; padding: 24rpx 0; font-size: 28rpx; color: #1a1a2e"
            />
          </view>
          <view style="display: flex; gap: 16rpx; margin-top: 22rpx">
            <input
              v-model="fbText"
              placeholder="短信验证码"
              placeholder-style="color: #9a9aab"
              style="flex: 1; border: 3rpx solid #e8e2db; border-radius: 22rpx; padding: 22rpx 24rpx; font-size: 26rpx; background: #faf7f3"
            />
            <button
              style="background: #fff0eb; color: #f56a44; border: none; border-radius: 22rpx; padding: 0 28rpx; font-size: 24rpx; font-weight: 700; white-space: nowrap"
              @click="sendCode"
            >
              获取验证码
            </button>
          </view>
        </view>

        <button
          style="width: 100%; background: #f56a44; color: #fff; border: none; border-radius: 26rpx; padding: 26rpx; font-size: 28rpx; font-weight: 700"
          @click="confirmBind"
        >
          确认绑定
        </button>
      </view>
    </scroll-view>

    <!-- ================= 弹层 ================= -->
    <NotifCenter
      v-if="showNotif"
      @close="showNotif = false"
      @go="(t) => { showNotif = false; goView(t as MeView) }"
    />
    <LogoutSheet v-if="showLogout" @cancel="showLogout = false" @confirm="doLogout" />
  </view>
</template>
