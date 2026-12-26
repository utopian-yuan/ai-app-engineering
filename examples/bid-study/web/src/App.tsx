import { useState, useEffect, useRef } from 'react'
import {
  Archive,
  ArrowRight,
  BookOpenText,
  CheckCircle2,
  Circle,
  FilePlus2,
  History,
  Layers,
  RefreshCw,
  Sparkles,
} from 'lucide-react'
import { Button } from './components/ui/button'
import {
  choice,
  display,
  HttpError,
  items,
  request,
  samples,
  summary,
  type Item,
  type View,
} from './model'

const project = new URLSearchParams(location.search).get('project') || 'school'
const root = '/api/projects/' + encodeURIComponent(project) + '/lots/1'
const cacheKey = 'pending:' + project
const titles = { M0: '原公告', M1: '更正缺页', M2: '更正齐件' }
const labels = {
  analysis: '发起分析',
  page: '接收材料',
  suggestion: '固定回放',
  decision: '人工决定',
}
type Pending = { url: string; body: Record<string, unknown>; receipt?: string }

function Header({ busy, start }: { busy: boolean; start: () => void }) {
  return (
    <header className="bg-white border-b border-slate-200">
      <div className="layout flex justify-between items-center h-16">
        <div className="flex items-center gap-3">
          <div className="bg-teal-800 p-2 rounded-lg">
            <Layers size={20} color="white" />
          </div>
          <b>投标工作台</b>
          <span className="hidden sm:block text-slate-400">/</span>
          <span className="hidden sm:block text-sm">公告复核</span>
        </div>
        <div className="flex items-center gap-4">
          <span className="text-xs text-slate-600 hidden sm:block">个人试用　·　固定回放</span>
          <Button variant="outline" disabled={busy} onClick={start}>
            <FilePlus2 size={16} />
            新建练习
          </Button>
        </div>
      </div>
    </header>
  )
}
export function App() {
  const [view, setView] = useState<View>()
  const [item, select] = useState<Item>('R2')
  const [reason, edit] = useState('')
  const [date, setDate] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, tell] = useState('')
  const [pending, hold] = useState<Pending | null>(() =>
    JSON.parse(sessionStorage.getItem(cacheKey) || 'null'),
  )
  const [archive, setArchive] = useState(false)
  const waiting = useRef(false)
  async function refresh() {
    setView(await request<View>(root))
  }
  async function run(job: () => Promise<void>) {
    if (waiting.current) return
    waiting.current = true
    setBusy(true)
    tell('')
    try {
      await job()
    } catch (e) {
      tell(
        e instanceof HttpError ? e.message : '请求未完成。请检查服务并重新读取，保留本次编号。',
      )
    } finally {
      waiting.current = false
      setBusy(false)
    }
  }
  useEffect(() => {
    void run(refresh)
  }, [])
  function send(task: Pending, lookup = false) {
    void run(async () => {
      sessionStorage.setItem(cacheKey, JSON.stringify(task))
      hold(task)
      const clear = () => {
        sessionStorage.removeItem(cacheKey)
        hold(null)
      }
      // 回执丢失时保留原命令，原样重试。明确拒绝时要求人重新读一遍。
      try {
        if (lookup && task.receipt) await request(task.receipt)
        else await request(task.url, task.body)
      } catch (e) {
        if (e instanceof HttpError && !lookup) clear()
        throw e
      }
      clear()
      edit('')
      setDate('')
      await refresh()
    })
  }
  const blocked = busy || !!pending
  const start = () =>
    run(async () => {
      const created = await request<{ project: string }>('/api/projects', {})
      location.assign('?project=' + encodeURIComponent(created.project))
    })
  const header = <Header busy={blocked} start={start} />
  const alerts = (
    <div role="status">
      {error && <p className="text-red-800 bg-red-50 p-3 mb-3 rounded-lg">{error}</p>}
      {pending && !busy && (
        <div className="p-4 mb-4 bg-amber-50 rounded-xl text-sm break-all">
          待核编号　{String(pending.body.request_id)}
          {pending.receipt && (
            <Button variant="ghost" onClick={() => send(pending, true)}>
              查原回执
            </Button>
          )}
          <Button variant="outline" onClick={() => send(pending)}>
            原样重试
          </Button>
        </div>
      )}
    </div>
  )
  if (!view)
    return (
      <>
        {header}
        <main className="layout">
          {alerts}
          <Button disabled={busy} onClick={() => run(refresh)}>
            重新读取
          </Button>
        </main>
      </>
    )
  const step = view.material
  const next = step === 'M0' ? 'B1' : step === 'M1' ? 'B2' : null
  const events = [...view.history].reverse()
  const tip = events.find(
    (e) =>
      e.kind === 'suggestion' && e.material === step && !e.late && e.revision === view.revision,
  )
  const current = view.decisions[item]
  const act = choice(view, item)
  const ready = act?.action !== 'adopt' || date.length === 16
  const refs: Record<string, string[]> = {
    R1: ['A1', 'B1'],
    R2: ['A1', 'B1', 'B2'],
    R3: ['A2', 'B1'],
  }
  function save() {
    if (!view || !act || !reason.trim()) return
    const url = root + '/requirements/' + item + '/decisions'
    const request_id = crypto.randomUUID()
    send({
      url,
      receipt: url + '/by-request/' + request_id,
      body: {
        request_id,
        source_project: project,
        material: step,
        base_revision: current?.revision ?? 1,
        action: act.action,
        source: act.source,
        reason,
        deadline: act.action === 'adopt' ? date + ':00+08:00' : null,
      },
    })
  }
  return (
    <>
      {header}
      <main className="layout">
        <div className="flex items-center justify-between flex-wrap gap-4 mb-6">
          <div>
            <div className="flex items-center gap-2 text-sm text-teal-800 mb-1.5">
              <Archive size={15} />
              甲公司　/　采购包 1
            </div>
            <h1 className="text-[28px] font-semibold">学校软件采购</h1>
            <span className="text-xs text-slate-500">
              练习编号　{project}　·　2026 年，北京时间
            </span>
          </div>
          <div className="flex gap-1 items-center">
            <Button disabled={busy} variant="ghost" onClick={() => run(refresh)}>
              <RefreshCw size={15} />
              重新读取
            </Button>
            <Button
              variant="outline"
              aria-expanded={archive}
              onClick={() => setArchive(!archive)}
            >
              <History size={16} />
              {archive ? '返回复核' : '操作历史'}
            </Button>
          </div>
        </div>
        {alerts}
        <section className="panel p-5 mb-5 flex items-center justify-between gap-4 flex-wrap">
          <div>
            <div className="flex gap-3 items-center text-sm text-slate-500 mb-1">
              站内截止提醒
              <span
                className={
                  'px-2 py-0.5 rounded-md text-xs ' +
                  (view.deadline ? 'bg-teal-50 text-teal-800' : 'bg-orange-50 text-orange-800')
                }
              >
                版本 {view.revision}
              </span>
            </div>
            <b className="text-xl" data-testid="deadline">
              {display(view.deadline)}
            </b>
          </div>
          <div className="text-sm text-slate-600 flex-1 sm:pl-4 sm:border-l border-slate-200 min-w-52">
            <b className="block mb-1 text-slate-800">
              {step}　{titles[step]}
            </b>
            {step === 'M0'
              ? '已登记 A1、A2。接收 B1 后再做一次分析。'
              : step === 'M1'
                ? view.deadline
                  ? '疑似改期，请先核实 B1。'
                  : '等候更正公告第 2 页。'
                : view.decisions.R2?.source === 'B2'
                  ? '已按 B2 恢复。可在历史中回查前一笔决定。'
                  : '已补页，等待人工确认。'}
          </div>
          {next && (
            <Button
              disabled={blocked}
              onClick={() => {
                select('R2')
                edit('')
                setArchive(false)
                send({
                  url: root + '/pages',
                  body: { request_id: crypto.randomUUID(), page: next, body: samples[next] },
                })
              }}
            >
              {next === 'B1' ? '接收更正 B1' : '补入第 2 页 B2'}
              <ArrowRight size={16} />
            </Button>
          )}
        </section>
        {archive ? (
          <section className="panel p-7">
            <h2 className="font-semibold text-lg mb-6">操作历史 · 最新在前</h2>
            {events.map((e) => (
              <div key={e.kind + e.request_id} className="entry break-words">
                <b className="text-sm">
                  {e.material}　{labels[e.kind]}　{e.item} {e.source}{' '}
                  {e.late ? '· 迟到，仅留档' : ''}
                </b>
                <p className="text-sm my-1">
                  {e.reason || e.verdict} {e.item === 'R2' ? ' · ' + display(e.deadline) : ''}{' '}
                  {e.proposal?.new && ' · 建议值 ' + display(e.proposal.new)}
                </p>
                {e.source && (
                  <details className="text-sm text-teal-800">
                    <summary className="cursor-pointer">查看当时的原文 {e.source}</summary>
                    {view.pages[e.source]}
                  </details>
                )}
                <p className="mt-1 flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-500">
                  <time dateTime={e.at}>
                    {new Date(e.at).toLocaleString('zh-CN', { timeZone: 'Asia/Shanghai' })}
                  </time>
                  <span className="break-all">
                    请求号 <code>{e.request_id}</code>
                  </span>
                </p>
              </div>
            ))}
          </section>
        ) : (
          <div className="workspace">
            <nav className="panel p-3" aria-label="复核事项">
              <h2 className="font-semibold px-2 py-3">
                复核事项 <span className="text-slate-400 text-xs ml-1">03</span>
              </h2>
              {(Object.keys(items) as Item[]).map((i) => (
                <button
                  key={i}
                  disabled={blocked}
                  aria-current={i === item}
                  className={
                    'w-full p-3 my-1 text-left rounded-lg ' +
                    (i === item ? 'bg-teal-50 text-teal-900' : 'hover:bg-slate-50')
                  }
                  onClick={() => {
                    if (i !== item) {
                      select(i)
                      edit('')
                      setDate('')
                      tell('')
                    }
                  }}
                >
                  <span className="flex items-center gap-2 mb-1 font-medium text-sm">
                    {step !== 'M0' && !choice(view, i) ? (
                      <CheckCircle2 size={16} color="#097567" />
                    ) : (
                      <Circle size={16} color="#849599" />
                    )}
                    {items[i]}
                  </span>
                  <span className="text-xs text-slate-600 ml-6">{summary(view, i)}</span>
                </button>
              ))}
            </nav>
            <section className="panel p-5">
              <h2 className="flex items-center gap-2 font-semibold mb-5">
                <BookOpenText size={18} />
                原文对照
              </h2>
              {refs[item]
                .filter((k) => k in view.pages)
                .map((k) => (
                  <article key={k} className="mb-5 last:mb-0">
                    <h3 className="text-sm font-medium mb-2 flex justify-between items-center">
                      {k[0] === 'A' ? '原公告' : '更正公告'} · 第 {k[1]} 页
                      <span className="font-mono bg-slate-100 text-slate-600 rounded px-1.5 text-xs">
                        {k}
                      </span>
                    </h3>
                    <p className="text-[15px] leading-8 text-slate-700 border-l-2 border-teal-600 pl-3">
                      {view.pages[k]}
                    </p>
                  </article>
                ))}
              {item === 'R2' && step === 'M1' && (
                <p className="border border-dashed border-orange-300 p-3 text-sm text-orange-900 rounded-lg">
                  B2　尚未收到，请保留补页事项。
                </p>
              )}
            </section>
            <section className="panel p-5">
              <h2 className="font-semibold mb-4">
                {item}　{items[item]}
              </h2>
              {item === 'R2' && step !== 'M0' && (
                <div className="p-4 rounded-xl bg-slate-50 text-sm mb-5">
                  <div className="flex justify-between items-center gap-1">
                    <span className="flex gap-1.5 items-center text-teal-800">
                      <Sparkles size={15} />
                      模型建议 · 回放
                    </span>
                    <Button
                      variant="ghost"
                      disabled={blocked}
                      className="p-1"
                      onClick={() =>
                        send({
                          url: '/api/analyses',
                          body: {
                            project,
                            lot: '1',
                            request_id: crypto.randomUUID(),
                            snapshot: step,
                            mode: 'replay',
                          },
                        })
                      }
                    >
                      {tip ? '再次分析' : '分析截止时间'}
                    </Button>
                  </div>
                  {tip ? (
                    <>
                      <p className="mt-2">
                        {tip.proposal?.page}　
                        {tip.proposal?.new ? display(tip.proposal.new) : '新时间待核'}
                      </p>
                      <p className="text-orange-800 mt-1">{tip.verdict}</p>
                    </>
                  ) : (
                    <p className="text-slate-500 mt-2">建议仅供复核，人工确认后才会更新提醒。</p>
                  )}
                </div>
              )}
              {item === 'R1' && step !== 'M0' && (
                <p className="text-amber-800 text-sm mb-3">
                  请重查正文和附件。确认演示方式不代表视频已经合格。
                </p>
              )}
              {current && (
                <p className="mb-4 text-sm text-slate-600">
                  上次决定　{current.source} · {current.reason}
                </p>
              )}
              {act ? (
                <form
                  onSubmit={(e) => {
                    e.preventDefault()
                    save()
                  }}
                >
                  {act.action === 'adopt' && (
                    <label className="mb-3">
                      新截止时间（北京时间）
                      <input
                        type="datetime-local"
                        value={date}
                        onChange={(e) => setDate(e.target.value)}
                        required
                      />
                    </label>
                  )}
                  <label>
                    核对依据
                    <textarea
                      placeholder="写明你核对了哪一页、哪句话"
                      maxLength={200}
                      rows={3}
                      value={reason}
                      onChange={(e) => edit(e.target.value)}
                      required
                    />
                  </label>
                  <Button
                    type="submit"
                    disabled={blocked || !reason.trim() || !ready}
                    className="w-full mt-3"
                  >
                    {act.label}
                  </Button>
                </form>
              ) : (
                <p className="text-teal-800 text-sm">
                  {step === 'M0' ? '等待更正公告' : '本轮已核实，可回看操作历史。'}
                </p>
              )}
            </section>
          </div>
        )}
      </main>
    </>
  )
}
