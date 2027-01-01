import { act, cleanup, fireEvent, render } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'

import { Escalations, type Escalation, type Seat } from './Escalations'

const seat: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const queue = '/api/console/escalations'
const east = 'Follow-up reviewed at the east desk.'
const west = 'Reached them at the west desk.'

function task(side: string, id: number): Escalation {
  return {
    task_id: `bbbbbbbb-0000-4000-8000-00000000af0${id}`,
    member_ref: `member-${side}`,
    notice_id: 'aaaaaaaa-0000-4000-8000-00000000af01',
    reason: 'unreached_timeout',
    high_need: false,
    opened_at: '2026-09-01T12:00:00Z',
    notice_owner_ref: 'duty-safety-lead',
    notice_urgency: 'urgent',
    notice_harm_correction: false,
    notice_state: 'notice_active',
    holding_id: `cccccccc-0000-4000-8000-00000000af0${id}`,
    held_by: seat.handle,
    holder_basis: 'on_call_contact',
    held_since: '2026-09-01T12:01:00Z',
    ack_due: null,
  }
}

const first = task('east', 1)
const second = task('west', 2)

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
  const calls: { at: number; url: string; init?: RequestInit }[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    calls.push({ at: Date.now() - start, url: String(input), init })
    if (input === queue && (init?.method ?? 'GET') === 'GET') {
      return new Response(JSON.stringify({ escalations: [first, second] }), { status: 200 })
    }
    // Observe the attempt even if the server refuses it. No successful close or re-read.
    return new Response('{}', { status: 409 })
  })

  async function mount() {
    const view = render(<main className="console"><Escalations seat={seat} /></main>)
    await act(async () => {})
    expect(calls).toEqual([{ at: Date.now() - start, url: queue, init: undefined }])
    calls.length = 0
    function row(member: Escalation, reason: string) {
      const name = new RegExp('^' + member.member_ref + ' ')
      const field = view.getByRole('textbox', { name }) as HTMLInputElement
      const button = view.getByRole('button', { name }) as HTMLButtonElement
      expect(button.disabled).toBe(true)
      fireEvent.change(field, { target: { value: reason } })
      expect(button.disabled).toBe(false)
      return { field, button }
    }
    return { a: row(first, east), b: row(second, west), unmount: view.unmount }
  }

  return { ...await mount(), mount, calls }
}

function close(row: Escalation, reason: string, at: number) {
  return {
    at, url: `${queue}/${row.task_id}/resolve`,
    init: { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ reason }) },
  }
}

function touch(target: HTMLElement, pointerId = 7) {
  fireEvent.pointerDown(target, { pointerType: 'touch', pointerId, isPrimary: pointerId === 7, button: 0, buttons: 1 })
}

const space = { key: ' ', code: 'Space' }
const finger = { pointerType: 'touch', pointerId: 7, isPrimary: true, button: 0, buttons: 0 }
const holding = (button: HTMLElement) => button.classList.contains('holding')

const interruptions: [string, (button: HTMLButtonElement) => void | Promise<void>][] = [
  ['Escape', button => { fireEvent.keyDown(button, { key: 'Escape' }) }],
  ['a context menu', button => {
    fireEvent(button, new PointerEvent('contextmenu', { ...finger, bubbles: true, cancelable: true, buttons: 1 }))
  }],
  ['window blur and return', async () => {
    const focus = vi.spyOn(document, 'hasFocus').mockReturnValue(false)
    act(() => { window.dispatchEvent(new FocusEvent('blur')) })
    await advance(100)
    focus.mockReturnValue(true)
    act(() => { window.dispatchEvent(new FocusEvent('focus')) })
  }],
  ['the page hiding and returning', async () => {
    const hidden = vi.spyOn(document, 'hidden', 'get').mockReturnValue(true)
    const state = vi.spyOn(document, 'visibilityState', 'get').mockReturnValue('hidden')
    fireEvent(document, new Event('visibilitychange', { bubbles: true }))
    await advance(100)
    hidden.mockReturnValue(false)
    state.mockReturnValue('visible')
    fireEvent(document, new Event('visibilitychange', { bubbles: true }))
  }],
  ['a second touch on Close', button => touch(button, 8)],
  ['a second touch elsewhere', () => touch(document.getElementById(`esc-who-${first.task_id}`)!, 8)],
  ['pointer cancellation', button => { fireEvent.pointerCancel(button, finger) }],
  ['early release', button => { fireEvent.pointerUp(button, finger) }],
  ['focus leaving Close', () => { act(() => { document.getElementById(`walk-${first.task_id}`)!.focus() }) }],
]

it.each(interruptions)('abandons a pending Close on %s', async (_, interrupt) => {
  const { a, calls } = await panel()
  a.button.focus()
  expect(document.activeElement).toBe(a.button)
  touch(a.button)
  await advance(300)
  expect(holding(a.button)).toBe(true)
  await interrupt(a.button)
  const stillHolding = holding(a.button)
  await advance(901)
  expect(calls).toEqual([])
  expect(stillHolding).toBe(false)
  expect(holding(a.button)).toBe(false)
  expect(a.field.value).toBe(east)
})

it.each(['Space', 'touch'])('starting with %s, overlapping holds on different rows close neither', async initial => {
  const { a, b, calls } = await panel()
  // Touch need not move keyboard focus. Keep Space on its own focused row.
  b.button.focus()
  expect(document.activeElement).toBe(b.button)
  const key = () => fireEvent.keyDown(b.button, space)
  const fingerDown = () => touch(a.button)
  if (initial === 'Space') key()
  else fingerDown()
  await advance(300)
  expect(holding(initial === 'Space' ? b.button : a.button)).toBe(true)
  if (initial === 'Space') fingerDown()
  else key()
  const indicators = [holding(a.button), holding(b.button)]
  await advance(901) // past both 900 and 1200 ms
  expect(calls).toEqual([])
  expect(indicators).toEqual([false, false])

  fireEvent.pointerUp(a.button, finger)
  fireEvent.keyUp(b.button, space)
  fireEvent.keyDown(b.button, space)
  await advance(899)
  expect(calls).toEqual([])
  await advance(101)
  expect(calls).toEqual([close(second, west, 2101)])
})

it('ordinary typing in another reason does not interrupt a touch hold', async () => {
  const { a, b, calls } = await panel()
  b.field.focus()
  touch(a.button)
  await advance(300)
  fireEvent.keyDown(b.field, space)
  fireEvent.change(b.field, { target: { value: west + ' ' } })
  fireEvent.keyUp(b.field, space)
  expect(b.field.value).toBe(west + ' ')
  await advance(599)
  expect(calls).toEqual([])
  await advance(101)
  expect(calls).toEqual([close(first, east, 900)])
})

it('unmount abandons the old hold and a new Space hold needs all 900 ms', async () => {
  const { a, mount, unmount, calls } = await panel()
  touch(a.button)
  await advance(300)
  expect(holding(a.button)).toBe(true)
  unmount()
  const { b } = await mount()
  b.button.focus()
  fireEvent.keyDown(b.button, space)
  await advance(899)
  expect(calls).toEqual([])
  await advance(101)
  expect(calls).toEqual([close(second, west, 1200)])
})

it('a single click still waits for the separate confirmation', async () => {
  const { a, calls } = await panel()
  fireEvent.click(a.button)
  await advance(1000)
  expect(calls).toEqual([])
  const confirm = document.getElementById(`close-${first.task_id}-confirm`)!
  expect(document.activeElement).toBe(confirm.closest('[role="group"]'))
  fireEvent.click(confirm)
  await advance(1)
  expect(calls).toEqual([close(first, east, 1000)])
})

it.each(['east', 'west'])('a click alone on %s interrupts the other hold and still allows review', async side => {
  const { a, b, calls } = await panel()
  const held = side === 'east' ? b : a
  const review = side === 'east' ? a : b
  const task = side === 'east' ? first : second
  review.button.focus()
  touch(held.button)
  await advance(899)
  expect(document.activeElement).toBe(review.button)
  expect(holding(held.button)).toBe(true)
  expect(calls).toEqual([])

  // Assistive activation can arrive without a preceding key or pointer event.
  fireEvent.click(review.button, { detail: 0 })
  const confirm = document.getElementById(`close-${task.task_id}-confirm`)!
  expect(document.activeElement).toBe(confirm.closest('[role="group"]'))
  const stillHolding = holding(held.button)
  await advance(901)
  expect(calls).toEqual([])
  expect(stillHolding).toBe(false)

  fireEvent.pointerCancel(held.button, finger)
  fireEvent.click(confirm, { detail: 0 })
  await advance(1)
  expect(calls).toEqual([close(task, side === 'east' ? east : west, 1800)])
})

// Model the events delivered to the button under implicit capture. The
// harness has no layout or physical touch device to produce that stream.
it.each([
  { movement: 'inside', endX: 244, keep: true },
  { movement: 'outside', endX: 404, keep: false },
])('touch moves $movement Close under capture while the other row keeps focus',
  async ({ endX, keep }) => {
    const { a, b, calls } = await panel()
    const box = new DOMRect(120, 150, 200, 60)
    vi.spyOn(a.button, 'getBoundingClientRect').mockReturnValue(box)
    act(() => { b.button.focus() })
    expect(document.activeElement === b.button).toBe(true)

    const contact = {
      bubbles: true, pointerType: 'touch', pointerId: 7, isPrimary: true,
      buttons: 1, clientX: 220, clientY: 180,
    }
    fireEvent(a.button, new PointerEvent('pointerdown', {
      ...contact, button: 0, cancelable: true,
    }))
    await advance(300)
    const holding = () => a.button.classList.contains('holding')
    expect(holding()).toBe(true)
    expect(calls.length).toBe(0)

    // A captured move is delivered to A even after the finger slips past
    // its edge. No pointerleave, cancellation or release precedes the timer.
    fireEvent(a.button, new PointerEvent('gotpointercapture', { ...contact, button: -1 }))
    const move = new PointerEvent('pointermove', {
      ...contact, button: -1, cancelable: true, clientX: endX,
    })
    fireEvent(a.button, move)
    expect(move.target === a.button).toBe(true)
    expect([move.pointerId, move.buttons, move.clientX, move.clientY]).toEqual([7, 1, endX, 180])
    expect(move.clientX < box.right).toBe(keep)
    const heldAfterMove = holding()
    await advance(599)
    expect(calls.length).toBe(0)
    await advance(1)
    const atDeadline = calls.length
    await advance(100)

    // Inspect the attempt even on a refused close. Show only the time and
    // classification in failures. No release click is needed for a send.
    const sent = calls.map(({ at, url, init }) => ({
      at, east: url === queue + '/' + first.task_id + '/resolve'
        && init?.method === 'POST' && init.body === JSON.stringify({ reason: east }),
    }))
    expect({ heldAfterMove, atDeadline, sent }).toEqual({
      heldAfterMove: keep, atDeadline: keep ? 1 : 0,
      sent: keep ? [{ at: 900, east: true }] : [],
    })
    expect(document.activeElement === b.button).toBe(true)
    expect(b.field.value === west).toBe(true)
    expect(b.button.classList.contains('holding')).toBe(false)
  },
)
