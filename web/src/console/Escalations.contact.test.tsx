import { act, cleanup, fireEvent, render } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'

import { Escalations, type Escalation } from './Escalations'

const queue = '/api/console/escalations'
const seat = { handle: 'fictional-desk', display_name: 'Fictional Desk' }
const refusal = 'Fictional refusal.'
const rows: Escalation[] = [1, 2].map(id => ({
  task_id: `24000000-0000-4000-8000-00000000000${id}`, member_ref: `fictional-row-${id}`,
  notice_id: '24000000-0000-4000-8000-000000000010', reason: 'channel_failed',
  high_need: false, opened_at: '2026-09-03T11:00:00Z', notice_owner_ref: 'fictional-owner',
  notice_urgency: 'standard', notice_harm_correction: false, notice_state: 'notice_active',
  holding_id: `24000000-0000-4000-8000-00000000002${id}`, held_by: seat.handle,
  holder_basis: 'card_assignee', held_since: '2026-09-03T11:05:00Z', ack_due: null,
}))

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

async function advance(ms: number) {
  await act(async () => { await vi.advanceTimersByTimeAsync(ms) })
}

async function panel(pointerType: 'touch' | 'pen' | 'mouse') {
  vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout', 'requestAnimationFrame', 'cancelAnimationFrame'] })
  const start = Date.now()
  const attempts: { at: number; url: string; method?: string; body?: BodyInit | null }[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    if (input === queue && !init) return new Response(JSON.stringify({ escalations: rows }))
    attempts.push({ at: Date.now() - start, url: String(input), method: init?.method, body: init?.body })
    return new Response(JSON.stringify({ detail: refusal }), { status: 409 })
  })
  const view = render(<main className="console"><div data-testid="sibling" /><Escalations seat={seat} /></main>)
  await act(async () => {})
  const [button, other] = rows.map(({ member_ref }) => {
    const name = new RegExp('^' + member_ref + ' ')
    fireEvent.change(view.getByRole('textbox', { name }), { target: { value: 'met' } })
    return view.getByRole('button', { name })
  })
  act(() => { button.focus() })
  // jsdom has no layout. Model the offset from the expanding sibling above the queue.
  const sibling = view.getByTestId('sibling')
  vi.spyOn(button, 'getBoundingClientRect').mockImplementation(() =>
    new DOMRect(80, 150 + (parseFloat(sibling.style.height) || 0), 160, 60))

  const contact = {
    pointerType, pointerId: pointerType === 'mouse' ? 1 : 9, isPrimary: true,
    bubbles: true, composed: true, cancelable: true, clientX: 238, clientY: 180,
  }
  const pressed = { ...contact, buttons: 1, pressure: 0.5 }
  function down() {
    fireEvent(button, new PointerEvent('pointerdown', { ...pressed, button: 0 }))
    if (pointerType !== 'mouse') {
      fireEvent(button, new PointerEvent('gotpointercapture', { ...pressed, button: -1, cancelable: false }))
    }
  }
  function lift() {
    fireEvent(button, new PointerEvent('pointerup', { ...contact, button: 0, buttons: 0 }))
    if (pointerType !== 'mouse') {
      fireEvent(button, new PointerEvent('lostpointercapture', { ...contact, button: -1, cancelable: false }))
    }
    if (pointerType === 'touch') fireEvent.pointerOut(button, { ...contact, button: -1 })
  }
  function click() {
    fireEvent(button, new PointerEvent('click', { ...contact, isPrimary: false, detail: 1, button: 0, buttons: 0 }))
  }
  function escape() {
    fireEvent.keyDown(button, { key: 'Escape' })
    fireEvent.keyUp(button, { key: 'Escape' })
  }
  function expectReview() {
    expect(document.activeElement).toBe(view.getByRole('group', { name: /^fictional-row-1 / }))
  }
  async function finishHold(send: boolean) {
    await advance(899 - (Date.now() - start))
    expect(attempts).toEqual([])
    await advance(101)
    expect(attempts).toEqual(send ? [{
      at: 900, url: queue + '/' + rows[0].task_id + '/resolve', method: 'POST', body: '{"reason":"met"}',
    }] : [])
    expect(!!view.queryByText(refusal)).toBe(send)
    expect(view.queryByRole('group')).toBeNull()
  }
  return { button, other, sibling, view, attempts, pressed, down, lift, click, escape, expectReview, finishHold }
}

it.each([0, 90])('stationary touch while a sibling grows by %i px and returns', async height => {
  const p = await panel('touch')
  p.down()
  await advance(300)
  p.sibling.style.height = height + 'px'
  // Independently sample the frames available to the page, without a scroll, resize or move.
  const tops: number[] = []
  for (const ms of [250, 50]) {
    requestAnimationFrame(() => tops.push(p.button.getBoundingClientRect().top))
    await advance(ms)
  }
  expect(tops).toEqual(height ? [240, 240] : [150, 150])
  p.sibling.style.height = '0px'
  expect(p.button.getBoundingClientRect().top).toBe(150)
  await p.finishHold(height === 0)
})

it.each([234, 242])('pen returns inside after a coalesced sample at x=%i (right edge 240)', async x => {
  const p = await panel('pen')
  p.down()
  expect(p.button.getBoundingClientRect().right).toBe(240)
  await advance(292)
  const move = { ...p.pressed, button: -1 }
  const sample = new PointerEvent('pointermove', { ...move, clientX: x })
  await advance(8)
  // Only the parent move reaches the captured target. The two samples span less than a frame.
  const samples = [sample, new PointerEvent('pointermove', move)]
  const event = new PointerEvent('pointermove', move)
  Object.defineProperty(event, 'getCoalescedEvents', { value: () => samples })
  fireEvent(p.button, event)
  expect(event.getCoalescedEvents().map(point => point.clientX)).toEqual([x, 238])
  await p.finishHold(x < 240)
})

it.each(['mouse', 'pen'] as const)('Escape cancels the %s release click but permits a fresh click', async type => {
  const p = await panel(type)
  p.down()
  await advance(300)
  p.escape()
  await advance(40)
  p.lift()
  p.click()
  expect(p.view.queryByRole('group')).toBeNull()
  expect(document.activeElement).toBe(p.button)
  await advance(700)
  p.down()
  await advance(60)
  p.lift()
  p.click()
  p.expectReview()
  expect(p.attempts).toEqual([])
})

it.each([
  { click: 'reused pointer ID', delay: 5000 },
  { click: 'reused pointer ID', delay: 50 },
  { click: 'touch-generated mouse click', delay: 50 },
])('a new tap interrupting Space on another row still opens review ($click after $delay ms)', async ({ click, delay }) => {
  const p = await panel('touch')
  p.down()
  await advance(100)
  p.escape()
  p.lift() // No click follows this lift.
  await advance(delay)
  act(() => { p.other.focus() })
  const space = { key: ' ', code: 'Space' }
  fireEvent.keyDown(p.other, space)
  await advance(50)
  p.down()
  await advance(60)
  p.lift()
  if (click === 'reused pointer ID') p.click()
  else {
    const event = new MouseEvent('click', { bubbles: true, cancelable: true, detail: 1, clientX: 238, clientY: 180 })
    Object.defineProperty(event, 'sourceCapabilities', { value: { firesTouchEvents: true } })
    fireEvent(p.button, event)
  }
  p.expectReview()
  await advance(1000)
  fireEvent.keyUp(p.view.getByRole('group'), space)
  expect(p.attempts).toEqual([])
})
