import { act, cleanup, fireEvent, render } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'

import { Escalations, type Escalation } from './Escalations'

const queue = '/api/console/escalations'
const seat = { handle: 'fictional-desk', display_name: 'Fictional Desk' }
const row: Escalation = {
  task_id: '43200000-0000-4000-8000-000000000001', member_ref: 'fictional-guest',
  notice_id: '43200000-0000-4000-8000-000000000002', reason: 'channel_failed',
  high_need: false, opened_at: '2026-09-03T11:00:00Z', notice_owner_ref: 'fictional-owner',
  notice_urgency: 'standard', notice_harm_correction: false, notice_state: 'notice_active',
  holding_id: '43200000-0000-4000-8000-000000000003', held_by: seat.handle,
  holder_basis: 'card_assignee', held_since: '2026-09-03T11:05:00Z', ack_due: null,
}
const finger = {
  bubbles: true, pointerId: 7, pointerType: 'touch', isPrimary: true,
  clientX: 180, clientY: 180, button: 0,
}
const post = (at: number) => ({
  at, url: queue + '/' + row.task_id + '/resolve',
  init: { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{"reason":"met"}' },
})

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

async function tick(ms: number) {
  await act(async () => { await vi.advanceTimersByTimeAsync(ms) })
}

async function begin() {
  vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
  const start = Date.now()
  const calls: { at: number; url: string; init: RequestInit | undefined }[] = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    calls.push({ at: Date.now() - start, url: String(input), init })
    return input === queue && !init
      ? new Response(JSON.stringify({ escalations: [row] }))
      : new Response(JSON.stringify({ detail: 'Fictional refusal.' }), { status: 409 })
  })
  const view = render(<main className="console"><Escalations seat={seat} /></main>)
  await act(async () => {})
  expect(calls).toEqual([{ at: 0, url: queue, init: undefined }])
  calls.length = 0
  const button = view.getByRole('button')
  fireEvent.change(view.getByRole('textbox'), { target: { value: 'met' } })
  act(() => { button.focus() })
  const rect = vi.spyOn(button, 'getBoundingClientRect').mockReturnValue(new DOMRect(120, 150, 200, 60))
  fireEvent(button, new PointerEvent('pointerdown', { ...finger, buttons: 1 }))
  fireEvent(button, new PointerEvent('gotpointercapture', { ...finger, button: -1, buttons: 1 }))
  expect(button.classList.contains('holding')).toBe(true)
  return { button, calls, rect, group: () => view.queryByRole('group') }
}

it.each(['steady', 'scrolled away'])('stationary touch with Close %s', async state => {
  const { button, calls, rect, group } = await begin()
  await tick(300)
  if (state === 'scrolled away') {
    // A separate scroll moves the control, while capture keeps the finger stationary.
    rect.mockReturnValue(new DOMRect(120, 40, 200, 60))
    fireEvent.scroll(window)
    expect(button.getBoundingClientRect().bottom).toBeLessThan(finger.clientY)
  }
  await tick(599)
  expect(calls).toEqual([])
  await tick(101)
  expect(calls).toEqual(state === 'steady' ? [post(900)] : [])
  expect(group()).toBeNull()
})

it.each(['none', 'trailing touch', 'assistive'])('fresh Space hold after Escape, click %s', async kind => {
  const { button, calls, group } = await begin()
  await tick(75)
  fireEvent.keyDown(button, { key: 'Escape' })
  fireEvent.keyUp(button, { key: 'Escape' })
  await tick(25)
  fireEvent(button, new PointerEvent('pointerup', finger))
  fireEvent(button, new PointerEvent('lostpointercapture', finger))
  fireEvent(button, new PointerEvent('pointerout', finger))
  fireEvent.touchEnd(button, { touches: [], changedTouches: [{ identifier: 23, clientX: 180, clientY: 180 }] })
  await tick(50)
  expect(document.activeElement).toBe(button)
  fireEvent.keyDown(button, { key: ' ', code: 'Space' })
  expect(button.classList.contains('holding')).toBe(true)
  await tick(200)
  if (kind === 'trailing touch') {
    fireEvent(button, new PointerEvent('click', { ...finger, isPrimary: false, detail: 1 }))
  }
  if (kind === 'assistive') fireEvent.click(button, { detail: 0 })
  const continuing = button.classList.contains('holding')
  await tick(699)
  expect(calls).toEqual([])
  await tick(101)
  const review = group()
  expect({ continuing, reviewing: !!review, calls }).toEqual(kind === 'assistive'
    ? { continuing: false, reviewing: true, calls: [] }
    : { continuing: true, reviewing: false, calls: [post(1050)] })
  if (kind === 'assistive') expect(document.activeElement).toBe(review)
})
