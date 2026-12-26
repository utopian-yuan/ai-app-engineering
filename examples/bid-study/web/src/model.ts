export type Item = 'R1' | 'R2' | 'R3'
export type Entry = {
  kind: 'page' | 'analysis' | 'suggestion' | 'decision'
  material: 'M0' | 'M1' | 'M2'
  request_id: string
  item?: Item
  at: string
  reason?: string
  source?: string
  deadline?: string | null
  revision: number
  late?: boolean
  verdict?: string
  proposal?: { new: string | null; quote: string; page: string }
}
export type View = {
  history: Entry[]
  material: Entry['material']
  deadline: string | null
  revision: number
  pages: Record<string, string>
  decisions: Partial<Record<Item, Entry>>
}
export const items = { R1: '演示方式', R2: '递交截止', R3: '响应文件首页' }
export const samples = {
  B1: '本次仅更正采购包 1 的演示方式和递交时间。现场演示改为提交课程查询功能的演示视频。新截止时间见第 2 页。',
  B2: '采购包 1 递交截止时间改为 6 月 18 日 17 时。',
}
export function choice(view: View, item: Item) {
  const covered = view.decisions[item]?.source
  if (view.material === 'M0') return null
  if (item === 'R1')
    return covered ? null : { action: 'accept', source: 'B1', label: '确认改交视频' }
  if (item === 'R3')
    return covered ? null : { action: 'keep', source: 'A2', label: '确认沿用首页要求' }
  if (view.material === 'M1')
    return covered === 'B1'
      ? null
      : { action: 'pause', source: 'B1', label: '确认改期，暂停旧提醒' }
  return covered === 'B2'
    ? null
    : { action: 'adopt', source: 'B2', label: '确认新时间，启用提醒' }
}

export function display(value?: string | null) {
  if (!value) return '已暂停，待核新时间'
  return new Intl.DateTimeFormat('zh-CN', {
    timeZone: 'Asia/Shanghai',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  }).format(new Date(value))
}
export function summary(view: View, item: Item) {
  if (item === 'R1') return view.decisions.R1 ? '提交演示视频' : '现场演示'
  if (item === 'R3') return '写明采购包编号'
  return display(view.deadline)
}
export class HttpError extends Error {}
export async function request<T>(url: string, body?: object): Promise<T> {
  const r = await fetch(
    url,
    body
      ? {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(body),
        }
      : { cache: 'no-store' },
  )
  if (!r.ok) {
    const info = await r.json().catch(() => ({}))
    const code = info.detail?.code ?? r.status
    if (r.status < 500)
      throw new HttpError(
        code === 'SOURCE_PROJECT_MISMATCH'
          ? '材料来自其他项目，请重新选择。'
          : code === 'CHECK_SOURCE'
            ? '所填时间与原文不符，请核对 B2。错误 CHECK_SOURCE'
            : '操作未完成，请刷新核对。错误 ' + code,
      )
    throw new Error('服务暂不可用，请重新读取')
  }
  return r.json()
}
