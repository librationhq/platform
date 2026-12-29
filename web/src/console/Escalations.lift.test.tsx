import { act, cleanup, fireEvent, render } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'

import { Escalations, type Escalation } from './Escalations'

const seat = { handle: 'fictional-east', display_name: 'Fictional East' }
const queue = '/api/console/escalations'
const row: Escalation = {
  task_id: '48800000-0000-4000-8000-000000000001', member_ref: 'fictional-row-1',
  notice_id: '48800000-0000-4000-8000-000000000004', reason: 'channel_failed',
  high_need: false, opened_at: '2026-12-29T09:00:00Z', notice_owner_ref: 'fictional-owner',
  notice_urgency: 'standard', notice_harm_correction: false, notice_state: 'notice_active',
  holding_id: '48800000-0000-4000-8000-000000000007', held_by: seat.handle,
  holder_basis: 'card_assignee', held_since: '2026-12-29T10:00:00Z', ack_due: null,
}
const refusal = 'Fictional refusal.'

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

async function advance(ms: number) {
  await act(async () => { await vi.advanceTimersByTimeAsync(ms) })
}

async function panel() {
  vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
  const start = Date.now()
  const requests: { at: number; url: string; init?: RequestInit }[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    requests.push({ at: Date.now() - start, url: String(input), init })
    return input === queue && !init
      ? new Response(JSON.stringify({ escalations: [row] }))
      : new Response(JSON.stringify({ detail: refusal }), { status: 409 })
  })
  const view = render(<main className="console"><Escalations seat={seat} /></main>)
  await act(async () => {})
  expect(requests).toEqual([{ at: 0, url: queue, init: undefined }])
  requests.length = 0
  const field = view.getByRole('textbox') as HTMLInputElement
  const button = view.getByRole('button') as HTMLButtonElement
  fireEvent.change(field, { target: { value: 'met' } })
  act(() => { button.focus() })
  expect(button.disabled).toBe(false)
  vi.spyOn(button, 'getBoundingClientRect').mockReturnValue(new DOMRect(120, 150, 200, 60))
  const step = () => view.queryByRole('group')
  const expected = (at: number) => ({
    at, url: queue + '/' + row.task_id + '/resolve',
    init: { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{"reason":"met"}' },
  })

  // Model the stream at the Close button under implicit capture. Touch.identifier
  // and PointerEvent.pointerId belong to separate namespaces.
  function pointer(type: string, x: number, pointerId = 7) {
    const moving = type === 'pointermove' || type === 'gotpointercapture'
    fireEvent(button, new PointerEvent(type, {
      bubbles: true, cancelable: true, pointerType: 'touch', pointerId,
      clientX: x, clientY: 180, button: moving ? -1 : 0,
      isPrimary: type !== 'click', detail: type === 'click' ? 1 : 0,
      buttons: moving || type === 'pointerdown' ? 1 : 0,
    }))
  }
  function down() {
    pointer('pointerdown', 317)
    expect(button.classList.contains('holding')).toBe(true)
    pointer('gotpointercapture', 317)
  }
  function lift(x = 317) {
    pointer('pointerup', x)
    pointer('lostpointercapture', x)
    pointer('pointerout', x)
    fireEvent.touchEnd(button, { touches: [], changedTouches: [{ identifier: 41, clientX: x, clientY: 180 }] })
  }
  function expectReview() {
    expect(step()).not.toBeNull()
    expect(document.activeElement).toBe(step())
  }
  return { view, field, button, requests, step, expected, pointer, down, lift, expectReview }
}

it.each([
  { movement: 'outside and cancelled', x: 323, sent: false },
  { movement: 'inside and refused', x: 311, sent: true },
])('a captured touch $movement does not open Confirm on lift', async ({ x, sent }) => {
  const p = await panel()
  p.down()
  await advance(300)
  p.pointer('pointermove', x)
  expect(p.button.classList.contains('holding')).toBe(sent)
  await advance(599)
  expect(p.requests).toEqual([])
  await advance(401)
  const expected = sent ? [p.expected(900)] : []
  expect(p.requests).toEqual(expected)
  expect(p.view.queryByText(refusal) !== null).toBe(sent)
  expect(p.step()).toBeNull()
  p.lift(x)
  // Touch adjustment can put the click just back inside the button.
  p.pointer('click', 317)
  expect(p.step()).toBeNull()
  await advance(960)
  expect(p.requests).toEqual(expected)
  expect(p.step()).toBeNull()
  expect(p.button.disabled).toBe(false)
  expect(p.field.value).toBe('met')
  expect(p.view.queryByText(refusal) !== null).toBe(sent)
  fireEvent.click(p.button, { detail: 0 })
  p.expectReview()
})

async function interruptedTouch() {
  const p = await panel()
  p.down()
  await advance(75)
  fireEvent.keyDown(p.button, { key: 'Escape' })
  expect(p.button.classList.contains('holding')).toBe(false)
  await advance(1000)
  expect(p.requests).toEqual([])
  p.lift()
  return p
}

it('matches a delayed touch click to the lift even when Escape was much earlier', async () => {
  const p = await interruptedTouch()
  await advance(300)
  p.pointer('click', 317)
  expect(p.step()).toBeNull()
  expect(p.requests).toEqual([])
})

it.each([
  { name: 'near', x: 314, delay: 250, review: false },
  { name: 'elsewhere', x: 170, delay: 250, review: true },
  { name: 'later', x: 314, delay: 500, review: true },
])('a touch-generated mouse click without a pointer ID arrives $name', async ({ x, delay, review }) => {
  const p = await interruptedTouch()
  await advance(delay)
  const click = new MouseEvent('click', { bubbles: true, detail: 1, clientX: x, clientY: 180 })
  Object.defineProperty(click, 'sourceCapabilities', { value: { firesTouchEvents: true } })
  fireEvent(p.button, click)
  if (review) p.expectReview()
  else expect(p.step()).toBeNull()
  expect(p.requests).toEqual([])
})

it.each(['Enter', 'assistive', 'mouse', 'other touch'])(
  'a missing compatibility click does not consume an independent %s action', async action => {
    const p = await interruptedTouch()
    if (action === 'Enter') fireEvent.keyDown(p.button, { key: 'Enter', code: 'Enter' })
    if (action === 'assistive') fireEvent.click(p.button, { detail: 0 })
    if (action === 'mouse') fireEvent.click(p.button, { detail: 1, clientX: 317, clientY: 180 })
    if (action === 'other touch') p.pointer('click', 317, 19)
    p.expectReview()
    expect(p.requests).toEqual([])
  },
)

it.each([75, 899])('a fresh %i ms tap reusing the pointer ID still needs a separate Confirm', async ms => {
  const p = await interruptedTouch()
  p.down()
  await advance(ms)
  p.lift()
  p.pointer('click', 317)
  p.expectReview()
  await advance(1000)
  expect(p.requests).toEqual([])
  const confirm = p.view.getByRole('button', { name: /Confirm: close the last inch/ })
  fireEvent.click(confirm)
  await advance(1)
  expect(p.requests).toEqual([p.expected(2075 + ms)])
})

it.each(['Space', 'touch'])('a fresh %s hold gets its own full 900 ms after cancellation', async input => {
  const p = await interruptedTouch()
  if (input === 'Space') fireEvent.keyDown(p.button, { key: ' ', code: 'Space' })
  else p.down()
  await advance(899)
  expect(p.requests).toEqual([])
  await advance(1)
  expect(p.requests).toEqual([p.expected(1975)])
  if (input === 'Space') fireEvent.keyUp(p.button, { key: ' ', code: 'Space' })
  else {
    p.lift()
    p.pointer('click', 317)
  }
  expect(p.step()).toBeNull()
})
