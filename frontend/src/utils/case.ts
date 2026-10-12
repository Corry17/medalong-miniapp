/**
 * 接口字段命名转换。
 *
 * 线上 JSON 统一 snake_case（对齐后端 pydantic 模型），页面里的类型保持 camelCase。
 * 只在请求边界转一次，页面代码不感知线上格式——否则 57 个页面都要跟着后端命名走。
 *
 * 只处理对象的键名，不动值：值里出现下划线是业务数据（如 speaker_label 的内容），
 * 转换它会把用户的文本改坏。
 */

function snake(key: string): string {
  return key.replace(/[A-Z]/g, (ch) => '_' + ch.toLowerCase())
}

function camel(key: string): string {
  return key.replace(/_([a-z0-9])/g, (_m, ch: string) => ch.toUpperCase())
}

function isPlainObject(value: unknown): value is Record<string, unknown> {
  if (value === null || typeof value !== 'object') return false
  if (Array.isArray(value)) return false
  // Date / 类实例不是「接口数据」，原样传下去
  const proto = Object.getPrototypeOf(value)
  return proto === Object.prototype || proto === null
}

function mapKeys(value: unknown, rename: (key: string) => string): unknown {
  if (Array.isArray(value)) return value.map((item) => mapKeys(item, rename))
  if (!isPlainObject(value)) return value
  const out: Record<string, unknown> = {}
  for (const key of Object.keys(value)) out[rename(key)] = mapKeys(value[key], rename)
  return out
}

/** 出参：页面里的 camelCase → 线上 snake_case */
export function keysToSnake<T>(value: T): unknown {
  return mapKeys(value, snake) as unknown
}

/** 入参：线上 snake_case → 页面里的 camelCase */
export function keysToCamel<T>(value: unknown): T {
  return mapKeys(value, camel) as T
}
