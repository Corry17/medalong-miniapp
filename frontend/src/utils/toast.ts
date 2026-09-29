// 全局 Toast（源 HTML .toast 的等价实现：自定义轻提示，跨页面可用）
import { reactive } from 'vue'

interface ToastState {
  show: boolean
  text: string
}

let timer: ReturnType<typeof setTimeout> | null = null

export const toastState = reactive<ToastState>({
  show: false,
  text: ''
})

/** 显示自定义 toast，默认 2200ms（与源 HTML 体验一致） */
export function toast(text: string, duration = 2200): void {
  toastState.text = text
  toastState.show = true
  if (timer) {
    clearTimeout(timer)
  }
  timer = setTimeout(() => {
    toastState.show = false
    timer = null
  }, duration)
}
