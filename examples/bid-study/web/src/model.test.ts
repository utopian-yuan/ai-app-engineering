import { expect, it } from 'vitest'
import { choice, display, summary, type View } from './model'

const snap = (material: string, source: string, deadline: string | null) =>
  ({ material, decisions: { R2: { source } }, deadline }) as View

it('AC02 候选不能改写上次采用的时间', () => {
  const v = snap('M1', 'A1', '2026-06-12T17:00:00+08:00')
  expect(summary(v, 'R2')).toContain('12日')
  expect(choice(v, 'R2')?.action).toBe('pause')
})
it('AC03 暂停不能回填旧值', () => {
  expect(display(null)).toContain('暂停')
  expect(choice(snap('M1', 'B1', null), 'R2')).toBeNull()
})
it('AC04 齐件仍需人工确认，新决定显示北京时间', () => {
  expect(choice(snap('M2', 'B1', null), 'R2')?.action).toBe('adopt')
  expect(display('2026-06-18T09:00:00Z')).toContain('17:00')
  expect(choice(snap('M2', 'B2', '2026-06-18T17:00:00+08:00'), 'R2')).toBeNull()
})
