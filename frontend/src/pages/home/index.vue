<template>
  <view class="yutu-page">
    <view class="yt-bg"></view>

    <view class="yt-wrap">
      <!-- ================= 冷态：无家庭无就诊 ================= -->
      <template v-if="isCold">
        <view class="yc-coldarea">
          <image class="yc-rabbit" src="/static/rabbit.jpg" mode="aspectFit" />
          <view class="yc-txt">
            <view class="yc-h1">{{ greeting }}，{{ user.nick }}</view>
            <view class="yc-p">
              我是你的玉兔AI，看病、吃药、哪儿不舒服，跟我说，我帮你
              <text class="yc-b">记好、整理给医生</text>。
            </view>
          </view>
        </view>

        <view class="yc-cta" hover-class="tap-dim" @click="mainAction">
          <SvgIcon class="plus" :name="12" color="#fff" />
          <text>发起新就诊</text>
        </view>

        <view class="yc-quick" hover-class="tap-dim" @click="quickRecord">
          <SvgIcon class="qc-ic" :name="75" color="#FF8C69" />
          <text>就诊开始，玉兔AI帮我记</text>
        </view>

        <view class="yt-actions">
          <view class="yt-act" hover-class="tap-dim" @click="openCreateFamily">
            <view class="yt-act-ic"><SvgIcon :name="9" color="#fff" /></view>
            <text class="yt-act-t">新建我的家庭</text>
          </view>
          <view class="yt-act is-disabled" hover-class="tap-dim" @click="doInvite">
            <view class="yt-act-ic is-gray"><SvgIcon :name="10" color="#B2ABA0" /></view>
            <text class="yt-act-t is-gray">邀请家人</text>
          </view>
        </view>

        <view class="yc-demo" @click="loadDemo">载入演示数据</view>
      </template>

      <!-- ================= 热态：有家庭/就诊 ================= -->
      <template v-else>
        <!-- 欢迎区（横排：兔子 + 问候） -->
        <view class="yt-hello">
          <image class="yt-rabbit" src="/static/rabbit.jpg" mode="aspectFit" />
          <view class="yt-hello-txt">
            <view class="yt-h1">{{ greeting }}，{{ user.nick }}</view>
            <view class="yt-hellop">
              我是你的玉兔AI，看病、吃药、哪儿不舒服，跟我说，我帮你
              <text class="yt-b">记好、整理给医生</text>。
            </view>
          </view>
        </view>

        <!-- 主 CTA 卡 -->
        <view class="yt-main" :class="{ 'is-cont': hasOngoing }">
          <view class="yt-main-txt">
            <view class="yt-main-h2">{{ hasOngoing ? '您有一份就诊正在进行' : '陪您看病的玉兔AI' }}</view>
            <view class="yt-main-p">
              {{
                hasOngoing
                  ? '接着上次往下走就行，我会把新内容继续记到这份档案里。'
                  : '一次就诊一份档案，诊前整理、诊中转写、诊后摘要都在一起，只属于你选的家庭。'
              }}
            </view>
            <view v-if="hasOngoing && contVisit" class="yt-meta">
              就诊人：{{ user.nick }} · {{ contVisit.dept }} · 归属家庭：{{ curFamilyName }}
            </view>
          </view>
          <view class="yt-cta" hover-class="tap-dim" @click="mainAction">
            <SvgIcon class="plus" :name="12" color="#fff" />
            <text>{{ hasOngoing ? '继续本次就诊' : '发起新就诊' }}</text>
          </view>
        </view>

        <!-- 第二入口：已在诊室 · 直接记录 -->
        <view class="yt-quick" hover-class="tap-dim" @click="quickRecord">
          <view class="yt-quick-ic"><SvgIcon :name="75" color="#FF8C69" /></view>
          <view class="yt-quick-tx">
            <view class="yq-b">就诊开始，玉兔AI帮我记</view>
            <view class="yq-s">不等整理，玉兔马上帮我记诊室里说的话，主诉随时可补</view>
          </view>
          <SvgIcon class="yt-quick-go" :name="18" color="#FF8C69" />
        </view>

        <!-- 底部两个入口 -->
        <view class="yt-actions">
          <view class="yt-act" hover-class="tap-dim" @click="openCreateFamily">
            <view class="yt-act-ic"><SvgIcon :name="9" color="#fff" /></view>
            <text class="yt-act-t">新建我的家庭</text>
          </view>
          <view class="yt-act is-disabled" hover-class="tap-dim" @click="doInvite">
            <view class="yt-act-ic is-gray"><SvgIcon :name="10" color="#B2ABA0" /></view>
            <text class="yt-act-t is-gray">邀请家人</text>
          </view>
        </view>
      </template>
    </view>

    <AppTabBar :active="0" />
    <GlobalToast />
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import AppTabBar from '@/components/AppTabBar.vue'
import GlobalToast from '@/components/GlobalToast.vue'
import SvgIcon from '@/components/SvgIcon.vue'
import { store } from '@/store/patient'
import { toast } from '@/utils/toast'

const user = computed(() => store.state.user)
const hasOngoing = computed<boolean>(() => store.ongoingAll().length > 0)
const contVisit = computed(() => store.ongoingAll()[0] ?? null)
const isCold = computed<boolean>(() => store.state.families.length === 0 && !hasOngoing.value)

const curFamilyName = computed<string>(() => {
  const v = contVisit.value
  if (!v) return ''
  const f = store.family(v.familyId)
  return f ? f.name : '我的小家'
})

const greeting = computed<string>(() => {
  const h = new Date().getHours()
  if (h < 6) return '夜深了'
  if (h < 11) return '早上好'
  if (h < 14) return '中午好'
  if (h < 18) return '下午好'
  return '晚上好'
})

/** 主按钮：无就诊 → 新建（对应线上 bzOpenNew）；有就诊 → 继续（bzResume） */
function mainAction(): void {
  const v = contVisit.value
  if (!v) {
    uni.navigateTo({ url: '/pages/visit/list' })
    return
  }
  continueFlow()
}

function continueFlow(): void {
  const v = contVisit.value
  if (!v) return
  store.setCurrent(v.id)
  if (!v.chief) {
    uni.navigateTo({ url: '/pages/prepare/chief' })
  } else if (v.stage === 'pre') {
    uni.navigateTo({ url: '/pages/prepare/card?id=' + v.id })
  } else if (v.stage === 'intra') {
    uni.navigateTo({ url: '/pages/visit/transcribe?id=' + v.id })
  } else {
    uni.navigateTo({ url: '/pages/summary/index?id=' + v.id })
  }
}

/** 第二入口：已在诊室直接记录（对应线上 aiQuickRecord） */
function quickRecord(): void {
  const v = contVisit.value
  if (v && v.stage === 'intra') {
    store.setCurrent(v.id)
    uni.navigateTo({ url: '/pages/visit/transcribe?id=' + v.id })
    return
  }
  uni.navigateTo({ url: '/pages/visit/list' })
}

function openCreateFamily(): void {
  uni.navigateTo({ url: '/pages/family/index' })
}

function doInvite(): void {
  uni.navigateTo({ url: '/pages/family/index' })
}

function loadDemo(): void {
  store.resetToSeed()
  toast('已载入演示数据，可查看完整页与各 Tab')
}
</script>

<style lang="scss" scoped>
.yutu-page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: var(--warm);
  position: relative;
  overflow: hidden;
}
.yt-bg {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background:
    radial-gradient(120% 70% at 85% -8%, #ffe3d5 0%, rgba(255, 227, 213, 0) 55%),
    radial-gradient(110% 60% at -10% 100%, #fff0e8 0%, rgba(255, 240, 232, 0) 60%),
    var(--warm);
}
.yt-wrap {
  position: relative;
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  padding: 28rpx 32rpx calc(24rpx + env(safe-area-inset-bottom));
}

/* ============ 热态 ============ */
.yt-hello {
  display: flex;
  align-items: center;
  gap: 26rpx;
  padding: 8rpx 4rpx 24rpx;
  flex: 0 0 auto;
}
.yt-rabbit {
  width: 192rpx;
  height: 192rpx;
  flex-shrink: 0;
  filter: drop-shadow(0 16rpx 28rpx rgba(214, 120, 80, 0.18));
  animation: ytWave 3.6s ease-in-out infinite;
  transform-origin: 60% 90%;
}
@keyframes ytWave {
  0%, 100% {
    transform: rotate(-1.5deg) translateY(0);
  }
  50% {
    transform: rotate(1.5deg) translateY(-6rpx);
  }
}
.yt-hello-txt {
  min-width: 0;
}
.yt-h1 {
  font-size: 46rpx;
  font-weight: 800;
  color: var(--ink);
  margin-bottom: 12rpx;
  letter-spacing: 0.4rpx;
}
.yt-hellop {
  font-size: 27rpx;
  color: var(--ink2);
  line-height: 1.6;
}
.yt-b {
  color: var(--coral-dk, #e8755a);
  font-weight: 700;
}

.yt-main {
  /* 不收缩：内容超过一屏时交给 .yt-wrap 滚动，避免卡片被压扁后与上方问候区重叠 */
  flex: 1 0 auto;
  min-height: 0;
  border-radius: 40rpx;
  padding: 34rpx 36rpx;
  margin-bottom: 26rpx;
  background: linear-gradient(150deg, #fff6f1 0%, #ffe7dc 100%);
  border: 2rpx solid #ffd6cc;
  box-shadow: 0 20rpx 48rpx -24rpx rgba(233, 108, 72, 0.35);
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.yt-main.is-cont {
  background: linear-gradient(150deg, #fff1ea 0%, #ffdccb 100%);
}
.yt-main-txt {
  margin-bottom: 28rpx;
}
.yt-main-h2 {
  font-size: 36rpx;
  font-weight: 800;
  color: var(--ink);
  margin-bottom: 16rpx;
}
.yt-main-p {
  font-size: 26rpx;
  color: var(--ink2);
  line-height: 1.65;
}
.yt-meta {
  margin-top: 20rpx;
  font-size: 25rpx;
  font-weight: 700;
  color: var(--coral-dk, #e8755a);
  line-height: 1.5;
}
.yt-cta {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16rpx;
  background: linear-gradient(140deg, #ff8a63 0%, #ef5e38 100%);
  color: #fff;
  font-size: 33rpx;
  font-weight: 800;
  letter-spacing: 1rpx;
  padding: 28rpx;
  border-radius: 30rpx;
  box-shadow: 0 20rpx 40rpx -16rpx rgba(245, 106, 68, 0.55);
}
.plus {
  line-height: 1;
  margin-top: -4rpx;
}
.plus.svg-ic {
  width: 40rpx;
  height: 40rpx;
}

.yt-quick {
  flex: 0 0 auto;
  border-radius: 36rpx;
  padding: 26rpx 30rpx;
  margin-bottom: 26rpx;
  border: 3rpx solid var(--coral, #ff8c69);
  background: #fff;
  display: flex;
  align-items: center;
  gap: 24rpx;
  box-shadow: 0 16rpx 36rpx -24rpx rgba(233, 108, 72, 0.4);
}
.yt-quick-ic {
  flex: 0 0 auto;
  width: 84rpx;
  height: 84rpx;
  border-radius: 24rpx;
  background: var(--coral-bg, #fff0eb);
  display: flex;
  align-items: center;
  justify-content: center;
}
.yt-quick-ic .svg-ic {
  width: 44rpx;
  height: 44rpx;
}
.yt-quick-tx {
  flex: 1;
  min-width: 0;
}
.yq-b {
  font-size: 28rpx;
  font-weight: 800;
  color: var(--ink);
}
.yq-s {
  font-size: 23rpx;
  color: var(--ink2);
  margin-top: 6rpx;
  line-height: 1.5;
}
.yt-quick-go {
  flex: 0 0 auto;
}
.yt-quick-go.svg-ic {
  width: 36rpx;
  height: 36rpx;
}

.yt-actions {
  display: flex;
  gap: 24rpx;
  flex: 0 0 auto;
}
.yt-act {
  flex: 1;
  border: 2rpx solid var(--border, #ffe0d6);
  background: #fff;
  border-radius: 32rpx;
  padding: 26rpx 16rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16rpx;
  box-shadow: 0 12rpx 32rpx -20rpx rgba(120, 80, 50, 0.25);
}
.yt-act-ic {
  width: 76rpx;
  height: 76rpx;
  border-radius: 22rpx;
  background: linear-gradient(140deg, #ff9a78 0%, #f4663f 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 12rpx 24rpx -12rpx rgba(244, 102, 63, 0.6);
}
.yt-act-ic .svg-ic {
  width: 40rpx;
  height: 40rpx;
}
.yt-act-ic.is-gray {
  background: #e3ded7;
  box-shadow: none;
}
.yt-act-t {
  font-size: 27rpx;
  font-weight: 700;
  color: var(--ink);
}
.yt-act-t.is-gray {
  color: #b2aba0;
}

/* ============ 冷态 ============ */
.yc-coldarea {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 3vh 8rpx;
}
.yc-rabbit {
  width: 280rpx;
  height: 280rpx;
  flex: 0 0 auto;
  filter: drop-shadow(0 24rpx 40rpx rgba(214, 120, 80, 0.2));
  animation: ytWave 3.8s ease-in-out infinite;
  transform-origin: 60% 92%;
}
.yc-txt {
  margin-top: 8rpx;
}
.yc-h1 {
  font-size: 48rpx;
  font-weight: 800;
  color: var(--ink);
  margin-bottom: 16rpx;
}
.yc-p {
  font-size: 29rpx;
  color: var(--ink2);
  line-height: 1.7;
  padding: 0 20rpx;
}
.yc-b {
  color: var(--coral-dk, #e8755a);
  font-weight: 700;
}
.yc-cta {
  flex: 0 0 auto;
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 18rpx;
  background: linear-gradient(140deg, #ff9a78 0%, #f56a44 100%);
  color: #fff;
  font-size: 34rpx;
  font-weight: 800;
  padding: 30rpx;
  border-radius: 32rpx;
  box-shadow: 0 28rpx 52rpx -20rpx rgba(245, 106, 68, 0.55);
  margin-bottom: 22rpx;
}
.yc-quick {
  flex: 0 0 auto;
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16rpx;
  border: 3rpx solid var(--coral, #ff8c69);
  background: #fff;
  color: var(--coral-dk, #e8755a);
  font-size: 31rpx;
  font-weight: 800;
  padding: 26rpx;
  border-radius: 30rpx;
  margin-bottom: 30rpx;
}
.qc-ic {
  flex: 0 0 auto;
}
.qc-ic.svg-ic {
  width: 44rpx;
  height: 44rpx;
}
.yc-demo {
  flex: 0 0 auto;
  text-align: center;
  font-size: 25rpx;
  color: #b7afa6;
  padding: 12rpx;
  margin-top: 8rpx;
}
.tap-dim {
  opacity: 0.85;
}
</style>
