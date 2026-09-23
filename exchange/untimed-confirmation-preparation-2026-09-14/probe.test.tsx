// Read-only behavioral characterization of the ACTUAL current Escalations
// component. Fake HTTP and fake timer after initial render. No server, database,
// browser, assistive technology or new confirmation implementation is exercised.
import React from '../../web/node_modules/react/index.js'
import { act, cleanup, fireEvent, render, waitFor } from '../../web/node_modules/@testing-library/react/dist/index.js'
import { afterEach, expect, it, vi } from '../../web/node_modules/vitest/dist/index.js'
import { Escalations, HOLD_MS } from '../../web/src/console/Escalations'

const TASK = 'bbbbbbbb-0000-4000-8000-000000000091'
const seat = { handle: 'fictional-operator', display_name: 'Fictional Operator' }

async function ready() {
  const posts: Array<{ url: string; body: unknown }> = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, init) => {
    if (init?.method === 'POST') {
      posts.push({ url: String(url), body: JSON.parse(String(init.body)) })
      // Keep the row present and show a refusal so later pointer events can be
      // tested. This is deliberately not proof of a committed backend act.
      return new Response(JSON.stringify({ detail: 'Fictional probe refusal' }),
        { status: 409, headers: { 'Content-Type': 'application/json' } })
    }
    return new Response(JSON.stringify({ escalations: [{
      task_id: TASK, member_ref: 'fictional-member',
      notice_id: 'aaaaaaaa-0000-4000-8000-000000000091',
      reason: 'unreached_timeout', high_need: false,
      opened_at: '2026-09-14T00:00:00.000Z', notice_owner_ref: 'fictional-owner',
      notice_urgency: 'urgent', notice_harm_correction: false,
      notice_state: 'notice_active',
    }] }), { status: 200, headers: { 'Content-Type': 'application/json' } })
  })
  const view = render(<Escalations seat={seat} />)
  await waitFor(() => expect(view.queryByRole('button', { name: /Hold to close/ })).toBeTruthy())
  const button = view.getByRole('button', { name: /Hold to close/ }) as HTMLButtonElement
  fireEvent.change(view.getByLabelText('How you reached them, in your words'),
    { target: { value: 'Fictional rehearsal contact assertion.' } })
  expect(button.disabled).toBe(false)
  vi.useFakeTimers()
  return { ...view, button, posts }
}

afterEach(() => { cleanup(); vi.useRealTimers(); vi.restoreAllMocks() })
const advance = async (ms: number) => { await act(async () => { await vi.advanceTimersByTimeAsync(ms) }) }

it('an enabled ordinary click produces no POST, even after the hold duration', async () => {
  const { button, posts } = await ready()
  fireEvent.click(button)
  await advance(HOLD_MS + 1)
  expect(posts).toEqual([])
})

it('Enter keydown is cancelled and keydown/up plus click produces no POST', async () => {
  const { button, posts } = await ready()
  button.focus()
  expect(fireEvent.keyDown(button, { key: 'Enter' })).toBe(false)
  fireEvent.keyUp(button, { key: 'Enter' })
  fireEvent.click(button, { detail: 0 })
  await advance(HOLD_MS + 1)
  expect(posts).toEqual([])
})

it('a short Space press produces no POST', async () => {
  const { button, posts } = await ready()
  fireEvent.keyDown(button, { key: ' ' })
  await advance(HOLD_MS - 1)
  fireEvent.keyUp(button, { key: ' ' })
  await advance(HOLD_MS + 1)
  expect(posts).toEqual([])
})

it('pointer cancellation before the timer ends produces no POST', async () => {
  const { button, posts } = await ready()
  fireEvent.pointerDown(button)
  await advance(HOLD_MS - 1)
  fireEvent.pointerCancel(button)
  await advance(HOLD_MS + 1)
  expect(posts).toEqual([])
})

it('the pointer timer sends one exact request BEFORE any pointer release', async () => {
  const { button, posts } = await ready()
  fireEvent.pointerDown(button)
  await advance(HOLD_MS - 1)
  expect(posts).toEqual([])
  await advance(1)
  expect(posts).toEqual([{ url: `/api/console/escalations/${TASK}/resolve`,
    body: { reason: 'Fictional rehearsal contact assertion.' } }])
  fireEvent.pointerUp(button)
  expect(posts).toHaveLength(1)
})

it('the Space timer sends one request BEFORE any key release', async () => {
  const { button, posts } = await ready()
  fireEvent.keyDown(button, { key: ' ' })
  await advance(HOLD_MS - 1)
  expect(posts).toEqual([])
  await advance(1)
  expect(posts).toHaveLength(1)
  fireEvent.keyUp(button, { key: ' ' })
  expect(posts).toHaveLength(1)
})
