/**
 * 带心跳与自动重连的 WebSocket 封装，诊中实时字幕会直接复用它。
 *
 * 为什么必须有心跳：微信云托管的网关在连接空闲 60 秒无数据传输时会主动断开，
 * 官方建议每 10 秒发一次心跳包。诊中会话最长 90 分钟，断线重连是常态而非异常，
 * 所以重连与序号续传要当成正常流程来设计。
 */

import { WX_CLOUD_ENV, WX_CLOUD_SERVICE, getCloud, isCloudRun, toWsUrl } from '@/utils/env'

/** uni.connectSocket 与云托管 connectContainer 返回对象的公共子集 */
type TaskLike = WxCloudSocketTask

export interface SocketOptions {
  /** 相对路径，如 /spike/ws/echo（内部会补上 /api/v1 前缀） */
  path: string
  heartbeatMs?: number
  autoReconnect?: boolean
  maxReconnectAttempts?: number
  onOpen?: (info: { attempt: number }) => void
  onMessage?: (data: string | ArrayBuffer) => void
  onClose?: (info: { code: number; reason: string; uptimeMs: number; expected: boolean }) => void
  onError?: (message: string) => void
  onReconnectScheduled?: (info: { attempt: number; delayMs: number }) => void
}

const HEARTBEAT_TEXT = 'ping'

export class ReconnectingSocket {
  private task: TaskLike | null = null
  private heartbeatTimer: ReturnType<typeof setInterval> | null = null
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null
  private openedAt = 0
  private attempt = 0
  private closedByUser = false

  constructor(private readonly options: SocketOptions) {}

  get connected(): boolean {
    return this.task !== null
  }

  connect(): void {
    this.closedByUser = false
    this.clearReconnectTimer()

    if (isCloudRun) {
      try {
        getCloud()
          .connectContainer({
            config: { env: WX_CLOUD_ENV },
            service: WX_CLOUD_SERVICE,
            path: `/api/v1${this.options.path}`,
          })
          .then(({ socketTask }) => this.bind(socketTask))
          .catch((err: { errMsg?: string }) =>
            this.options.onError?.(err.errMsg || '云托管连接失败'),
          )
      } catch (err) {
        this.options.onError?.((err as Error).message)
      }
      return
    }

    const task = uni.connectSocket({
      url: toWsUrl(this.options.path),
      complete: () => {},
    }) as unknown as TaskLike
    this.bind(task)
  }

  send(data: string | ArrayBuffer): boolean {
    if (!this.task) return false
    try {
      this.task.send({ data })
      return true
    } catch (err) {
      this.options.onError?.((err as Error).message)
      return false
    }
  }

  /** 主动关闭：不再触发重连 */
  close(): void {
    this.closedByUser = true
    this.clearHeartbeat()
    this.clearReconnectTimer()
    this.task?.close({ code: 1000, reason: 'client close' })
    this.task = null
  }

  private bind(task: TaskLike): void {
    this.task = task

    task.onOpen(() => {
      this.openedAt = Date.now()
      this.options.onOpen?.({ attempt: this.attempt })
      this.attempt = 0
      this.startHeartbeat()
    })

    task.onMessage((res) => this.options.onMessage?.(res.data))

    task.onError((res) => this.options.onError?.(res.errMsg || 'socket error'))

    task.onClose((res) => {
      const uptimeMs = this.openedAt ? Date.now() - this.openedAt : 0
      this.clearHeartbeat()
      this.task = null
      this.options.onClose?.({
        code: res.code ?? 0,
        reason: res.reason ?? '',
        uptimeMs,
        expected: this.closedByUser,
      })
      if (!this.closedByUser && (this.options.autoReconnect ?? true)) this.scheduleReconnect()
    })
  }

  private startHeartbeat(): void {
    this.clearHeartbeat()
    const interval = this.options.heartbeatMs ?? 10000
    this.heartbeatTimer = setInterval(() => this.send(HEARTBEAT_TEXT), interval)
  }

  private clearHeartbeat(): void {
    if (this.heartbeatTimer) clearInterval(this.heartbeatTimer)
    this.heartbeatTimer = null
  }

  private clearReconnectTimer(): void {
    if (this.reconnectTimer) clearTimeout(this.reconnectTimer)
    this.reconnectTimer = null
  }

  private scheduleReconnect(): void {
    const max = this.options.maxReconnectAttempts ?? 20
    if (this.attempt >= max) {
      this.options.onError?.(`重连超过 ${max} 次，已停止`)
      return
    }
    this.attempt += 1
    // 指数退避 + 抖动，上限 15s：医院里换网络时避免所有客户端同时重连
    const delayMs = Math.min(1000 * 2 ** (this.attempt - 1), 15000) + Math.random() * 500
    this.options.onReconnectScheduled?.({ attempt: this.attempt, delayMs: Math.round(delayMs) })
    this.reconnectTimer = setTimeout(() => this.connect(), delayMs)
  }
}
