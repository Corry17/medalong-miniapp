<script setup lang="ts">
/**
 * 长连接尖刺验证页 —— 一次性代码，结论写进 docs/spike-websocket.md 后整页删除。
 *
 * 按真实诊中场景压测：16kHz/16bit/单声道 PCM 约 32KB/s，按 200ms 一片 ≈ 6.4KB，
 * 所以默认每 200ms 发一个 6KB 的模拟分片。只发心跳不发数据测出来的稳定性不算数。
 */
import { computed, onUnmounted, ref } from 'vue'

import { API_MODE } from '@/utils/env'
import { ReconnectingSocket } from '@/utils/socket'

const CHUNK_INTERVAL_MS = 200
const CHUNK_BYTES = 6 * 1024
const HEARTBEAT_MS = 10000
const MAX_RTT_SAMPLES = 3000

const filler = 'x'.repeat(CHUNK_BYTES)

interface DisconnectRecord {
  atMinute: number
  code: number
  reason: string
  uptimeSec: number
}

const running = ref(false)
const startedAt = ref(0)
const elapsedSec = ref(0)
const connectCount = ref(0)
const sentCount = ref(0)
const echoCount = ref(0)
const maxSeq = ref(0)
const disconnects = ref<DisconnectRecord[]>([])
const reconnectDelays = ref<number[]>([])
const lastError = ref('')

const rtts: number[] = []
const pending = new Map<number, number>()

let socket: ReconnectingSocket | null = null
let chunkTimer: ReturnType<typeof setInterval> | null = null
let clockTimer: ReturnType<typeof setInterval> | null = null
let seq = 0

const lostCount = computed(() => Math.max(0, maxSeq.value - echoCount.value))

function percentile(p: number): number {
  if (rtts.length === 0) return 0
  const sorted = [...rtts].sort((a, b) => a - b)
  const index = Math.min(sorted.length - 1, Math.floor((sorted.length - 1) * p))
  return sorted[index]
}

const rttP50 = computed(() => percentile(0.5))
const rttP95 = computed(() => percentile(0.95))
const elapsedText = computed(() => {
  const m = Math.floor(elapsedSec.value / 60)
  const s = elapsedSec.value % 60
  return `${m} 分 ${String(s).padStart(2, '0')} 秒`
})

function handleMessage(raw: string | ArrayBuffer) {
  if (typeof raw !== 'string' || raw === 'pong') return
  let body: { type?: string; seq?: number } = {}
  try {
    body = JSON.parse(raw)
  } catch {
    return
  }
  if (body.type !== 'echo' || typeof body.seq !== 'number') return

  echoCount.value += 1
  maxSeq.value = Math.max(maxSeq.value, body.seq)
  const sentAt = pending.get(body.seq)
  if (sentAt !== undefined) {
    pending.delete(body.seq)
    rtts.push(Date.now() - sentAt)
    if (rtts.length > MAX_RTT_SAMPLES) rtts.shift()
  }
}

function start() {
  reset()
  running.value = true
  startedAt.value = Date.now()

  socket = new ReconnectingSocket({
    path: '/spike/ws/echo',
    heartbeatMs: HEARTBEAT_MS,
    onOpen: () => {
      connectCount.value += 1
    },
    onMessage: handleMessage,
    onClose: ({ code, reason, uptimeMs, expected }) => {
      if (expected) return
      disconnects.value.unshift({
        atMinute: Math.round((Date.now() - startedAt.value) / 60000),
        code,
        reason: reason || '-',
        uptimeSec: Math.round(uptimeMs / 1000),
      })
    },
    onError: (message) => {
      lastError.value = message
    },
    onReconnectScheduled: ({ delayMs }) => {
      reconnectDelays.value.push(delayMs)
    },
  })
  socket.connect()

  chunkTimer = setInterval(() => {
    seq += 1
    const ok = socket?.send(
      JSON.stringify({ type: 'chunk', seq, client_ms: Date.now(), filler }),
    )
    if (ok) {
      sentCount.value += 1
      pending.set(seq, Date.now())
      // 只保留最近的待回执，避免长跑内存增长
      if (pending.size > MAX_RTT_SAMPLES) {
        const oldest = pending.keys().next().value
        if (oldest !== undefined) pending.delete(oldest)
      }
    }
  }, CHUNK_INTERVAL_MS)

  clockTimer = setInterval(() => {
    elapsedSec.value = Math.floor((Date.now() - startedAt.value) / 1000)
  }, 1000)
}

function stop() {
  running.value = false
  if (chunkTimer) clearInterval(chunkTimer)
  if (clockTimer) clearInterval(clockTimer)
  chunkTimer = null
  clockTimer = null
  socket?.close()
  socket = null
}

function reset() {
  elapsedSec.value = 0
  connectCount.value = 0
  sentCount.value = 0
  echoCount.value = 0
  maxSeq.value = 0
  disconnects.value = []
  reconnectDelays.value = []
  lastError.value = ''
  rtts.length = 0
  pending.clear()
  seq = 0
}

function copyResult() {
  const avgReconnect = reconnectDelays.value.length
    ? Math.round(
        reconnectDelays.value.reduce((a, b) => a + b, 0) / reconnectDelays.value.length,
      )
    : 0
  const lines = [
    `模式: ${API_MODE}`,
    `时长: ${elapsedText.value}`,
    `分片: ${CHUNK_BYTES / 1024}KB / ${CHUNK_INTERVAL_MS}ms，心跳 ${HEARTBEAT_MS / 1000}s`,
    `连接建立次数: ${connectCount.value}`,
    `非预期断开: ${disconnects.value.length}`,
    `发送/回执: ${sentCount.value}/${echoCount.value}，疑似丢失 ${lostCount.value}`,
    `RTT p50/p95: ${rttP50.value}ms / ${rttP95.value}ms`,
    `平均重连等待: ${avgReconnect}ms`,
    ...disconnects.value.map(
      (d) => `断开 @${d.atMinute}min code=${d.code} 连接存活 ${d.uptimeSec}s ${d.reason}`,
    ),
  ]
  uni.setClipboardData({ data: lines.join('\n') })
}

onUnmounted(stop)
</script>

<template>
  <view class="page">
    <text class="title">长连接尖刺验证</text>
    <text class="desc">
      模式 {{ API_MODE }}／每 {{ CHUNK_INTERVAL_MS }}ms 发 {{ CHUNK_BYTES / 1024 }}KB／心跳
      {{ HEARTBEAT_MS / 1000 }}s。真机跑满 30 分钟，中途请手动息屏、切后台、切换 WiFi 与 4G。
    </text>

    <view class="actions">
      <button class="btn" :type="running ? 'warn' : 'primary'" @tap="running ? stop() : start()">
        {{ running ? '停止' : '开始压测' }}
      </button>
      <button class="btn" plain @tap="copyResult">复制结果</button>
    </view>

    <view class="card">
      <view class="row"><text class="k">已运行</text><text class="v">{{ elapsedText }}</text></view>
      <view class="row"><text class="k">连接建立次数</text><text class="v">{{ connectCount }}</text></view>
      <view class="row">
        <text class="k">非预期断开</text>
        <text class="v" :class="{ bad: disconnects.length > 0 }">{{ disconnects.length }}</text>
      </view>
      <view class="row"><text class="k">发送 / 回执</text><text class="v">{{ sentCount }} / {{ echoCount }}</text></view>
      <view class="row">
        <text class="k">疑似丢失</text>
        <text class="v" :class="{ bad: lostCount > 0 }">{{ lostCount }}</text>
      </view>
      <view class="row"><text class="k">往返延迟 p50 / p95</text><text class="v">{{ rttP50 }} / {{ rttP95 }} ms</text></view>
    </view>

    <text v-if="lastError" class="error">最近错误：{{ lastError }}</text>

    <text class="subtitle">断开记录</text>
    <view v-if="disconnects.length === 0" class="empty">暂无断开，继续观察</view>
    <view v-for="(d, i) in disconnects" :key="i" class="log">
      第 {{ d.atMinute }} 分钟 · code {{ d.code }} · 连接存活 {{ d.uptimeSec }}s · {{ d.reason }}
    </view>
  </view>
</template>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  padding: 40rpx;
}

.title {
  font-size: 44rpx;
  font-weight: 600;
  color: #1f2329;
}

.desc {
  margin-top: 16rpx;
  font-size: 26rpx;
  line-height: 1.6;
  color: #8a9099;
}

.actions {
  display: flex;
  gap: 24rpx;
  margin-top: 40rpx;
}

.btn {
  flex: 1;
  height: 88rpx;
  line-height: 88rpx;
  font-size: 30rpx;
}

.card {
  margin-top: 40rpx;
  padding: 8rpx 24rpx;
  background-color: #ffffff;
  border-radius: 16rpx;
}

.row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24rpx 0;
  border-bottom: 1rpx solid #f0f1f3;
}

.row:last-child {
  border-bottom: none;
}

.k {
  font-size: 28rpx;
  color: #8a9099;
}

.v {
  font-size: 32rpx;
  font-weight: 600;
  color: #1f2329;
}

.v.bad {
  color: #d93026;
}

.error {
  margin-top: 24rpx;
  font-size: 26rpx;
  color: #d93026;
}

.subtitle {
  margin-top: 48rpx;
  font-size: 32rpx;
  font-weight: 600;
  color: #1f2329;
}

.empty {
  margin-top: 16rpx;
  font-size: 26rpx;
  color: #8a9099;
}

.log {
  margin-top: 16rpx;
  padding: 20rpx 24rpx;
  font-size: 26rpx;
  color: #1f2329;
  background-color: #ffffff;
  border-left: 6rpx solid #d93026;
  border-radius: 8rpx;
}
</style>
