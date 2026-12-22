// Independent adversarial attack witnesses for CaseRoom.tsx (PR 3823 Round 2, head 3b2bcdb2).
//
// Each test witnesses a blocking defect on BOTH SignPanel and RefusePanel:
//   F1 (Life-safety / issue 961 confirm-step integrity): ActCeremony's
//      stepPointerDownRef guard on .confirmstep strands .confirmstep open and
//      armed with lost focus (Escape dead, outside focus/clicks ignored, and
//      simultaneous dual-armed Sign + Refuse confirm steps) after a macOS
//      Safari/Firefox drag-abort onto <small>/Cancel, window blur, touch
//      pointercancel, or right-click (button 2); and synchronously clears
//      stepPointerDownRef on window pointerup so a touch
//      pointerDown -> pointerUp -> blur(relatedTarget: null) -> click unmounts
//      Confirm before click fires.
//   F2 (Regression against main / untrue screen state): SignPanel.sign() and
//      RefusePanel.refuse() drop SEAT_A's accepted 200 OK from SeatMemoryScope
//      (skipping onSigned/onRefused) when 200 OK settles while SEAT_B is
//      mounted, so returning SEAT_B -> SEAT_A leaves CaseRoom falsely showing
//      the already-approved/already-rejected notice as an unsigned draft with
//      armed Sign and Refuse panels.
//
// Fictional data only. Deterministic deferred promises, zero colour literals,
// zero inline styles, zero raw setTimeout delays.
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom } from './CaseRoom'
import type { CardNotice, CardNotices, Seat } from './CaseRoom'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const CARD = '11111111-2222-4333-8444-555555550922'
const N1 = 'aaaaaaaa-0000-4000-8000-000000000922'
const SEAT_A: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const SEAT_B: Seat = { handle: 'provost-chen', display_name: 'Provost Chen' }

const DRAFT_WORDS = {
  source: 'notice_columns' as const,
  body: 'Campus notice about Cadwell Commons. Avoid the north stairwell until facilities clears the line. — Meridian Ridge College',
  refusal: null,
  instruction: 'Avoid the north stairwell until facilities clears the line.',
}

function makeDraftNotice(over: Partial<CardNotice> = {}): CardNotice {
  return {
    notice_id: N1,
    state: 'draft',
    owner_ref: 'ops-lead',
    urgency: 'urgent',
    harm_correction: false,
    expiry: '2026-12-21T20:00:00.000Z',
    approval: null,
    recipient_count: 143,
    deliveries: [],
    confession: null,
    words: DRAFT_WORDS,
    approvable: true,
    unapprovable_reason: null,
    ...over,
  }
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason?: unknown) => void
  const promise = new Promise<T>((res, rej) => { resolve = res; reject = rej })
  return { promise, resolve, reject }
}

async function flushMicrotasks() {
  for (let i = 0; i < 10; i += 1) {
    await Promise.resolve()
  }
}

function SeatHarness({
  seat,
  children,
}: {
  seat: Seat | null
  children: React.ReactNode
}) {
  const store = useSeatMemory(seat ? seat.handle : null)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

const PANELS = [
  {
    name: 'SignPanel',
    selector: '.theact:not(.refuseact)',
    otherSelector: '.theact.refuseact',
    endpoint: `/api/console/notices/${N1}/approve`,
    confirmName: /Confirm: sign/,
    reason: 'Facilities confirmed Cadwell Commons steam line isolation',
    settledState: 'approved',
    settledReply: { approval_id: 'ap-922', state: 'approved', approved_by: SEAT_A.handle },
  },
  {
    name: 'RefusePanel',
    selector: '.theact.refuseact',
    otherSelector: '.theact:not(.refuseact)',
    endpoint: `/api/console/notices/${N1}/reject`,
    confirmName: /Confirm: refuse/,
    reason: 'Draft cites the wrong stairwell for Cadwell Commons',
    settledState: 'rejected',
    settledReply: { notice_id: N1, state: 'rejected', held_rows_withdrawn: 0, rejected_by: SEAT_A.handle },
  },
] as const

function panelParts(container: HTMLElement, selector: string) {
  const panel = container.querySelector<HTMLElement>(selector)
  expect(panel, `missing panel ${selector}`).toBeTruthy()
  const input = panel!.querySelector<HTMLInputElement>('input.reasonin')
  const trigger = panel!.querySelector<HTMLButtonElement>('button.signhold')
  expect(input).toBeTruthy()
  expect(trigger).toBeTruthy()
  return { panel: panel!, input: input!, trigger: trigger! }
}

async function mountActs(
  notices: CardNotice[] = [makeDraftNotice()],
  postHandler: (url: string, body: unknown) => Promise<Response> | Response = (url) =>
    jsonResponse(
      url.includes('/approve')
        ? { approval_id: 'ap-922', state: 'approved', approved_by: SEAT_A.handle }
        : { notice_id: N1, state: 'rejected', held_rows_withdrawn: 0, rejected_by: SEAT_A.handle },
    ),
  seat: Seat | null = SEAT_A,
  withSeatMemory = false,
) {
  const posts: Array<{ url: string; body: unknown }> = []
  const gets: string[] = []
  let currentNotices = notices
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (init?.method === 'POST') {
      const parsed = init.body ? JSON.parse(String(init.body)) : null
      posts.push({ url, body: parsed })
      return postHandler(url, parsed)
    }
    gets.push(url)
    return jsonResponse({ card_id: CARD, notices: currentNotices } satisfies CardNotices)
  })
  const tree = (s: Seat | null) =>
    withSeatMemory ? (
      <SeatMemoryScope>
        <SeatHarness seat={s}>
          <main className="console">
            <CaseRoom cardId={CARD} seat={s} />
          </main>
        </SeatHarness>
      </SeatMemoryScope>
    ) : (
      <main className="console">
        <CaseRoom cardId={CARD} seat={s} />
      </main>
    )
  const view = render(tree(seat))
  await waitFor(() => expect(view.container.querySelector('.casenote')).toBeTruthy())
  return {
    ...view,
    posts,
    gets,
    tree,
    setNotices: (next: CardNotice[]) => { currentNotices = next },
  }
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('FINDING 1 [BLOCKING · Life-safety / issue 961] — .confirmstep must never orphan armed with dead Escape/outside-blur or unmount Confirm on touch pointerUp -> blur -> click', () => {
  it.each(PANELS)(
    '$name: macOS Safari/Firefox drag-abort from Confirm onto <small> inside .confirmstep preserves Escape dismissal and never leaves dual-armed confirm steps',
    async ({ selector, otherSelector, confirmName, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, selector)
      const other = panelParts(container, otherSelector)
      fireEvent.change(input, { target: { value: reason } })
      fireEvent.change(other.input, { target: { value: 'Independent sibling reason' } })

      // 1. Drag-abort from Confirm onto <small>: Escape must still dismiss and return focus to trigger
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step1 = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(document.activeElement).toBe(step1)
      const confirm1 = within(step1).getByRole('button', { name: confirmName })
      const small1 = step1.querySelector('small')!

      fireEvent.pointerDown(confirm1, { button: 0, pointerId: 301 })
      fireEvent.mouseDown(confirm1, { button: 0 })
      act(() => { step1.blur() })
      fireEvent.blur(step1, { relatedTarget: null })
      fireEvent.pointerUp(small1, { button: 0, pointerId: 301 })
      fireEvent.mouseUp(small1, { button: 0 })
      await act(async () => { await flushMicrotasks() })

      fireEvent.keyDown(document.activeElement || document.body, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(posts).toEqual([])

      // 2. Drag-abort then open sibling panel's .confirmstep: focus-scoped dismissal must leave strictly 1 open step
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step2 = panel.querySelector<HTMLElement>('.confirmstep')!
      const confirm2 = within(step2).getByRole('button', { name: confirmName })
      const small2 = step2.querySelector('small')!

      fireEvent.pointerDown(confirm2, { button: 0, pointerId: 302 })
      fireEvent.mouseDown(confirm2, { button: 0 })
      act(() => { step2.blur() })
      fireEvent.blur(step2, { relatedTarget: null })
      fireEvent.pointerUp(small2, { button: 0, pointerId: 302 })
      fireEvent.mouseUp(small2, { button: 0 })
      await act(async () => { await flushMicrotasks() })

      act(() => { other.trigger.focus() })
      fireEvent.keyDown(other.trigger, { key: 'Enter' })
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(container.querySelectorAll('.confirmstep')).toHaveLength(1)
      expect(posts).toEqual([])
    },
  )

  it.each(PANELS)(
    '$name: window blur, touch pointercancel, and right-click (button 2) inside .confirmstep must close .confirmstep instead of stranding it armed',
    async ({ selector, confirmName, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })

      // 1. Window blur while pressing inside .confirmstep
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step1 = panel.querySelector<HTMLElement>('.confirmstep')!
      const confirm1 = within(step1).getByRole('button', { name: confirmName })
      fireEvent.pointerDown(confirm1, { button: 0, pointerId: 303 })
      fireEvent.mouseDown(confirm1, { button: 0 })
      act(() => { step1.blur() })
      fireEvent.blur(step1, { relatedTarget: null })
      act(() => { window.dispatchEvent(new FocusEvent('blur')) })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 2. Touch pointercancel on Confirm inside .confirmstep
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step2 = panel.querySelector<HTMLElement>('.confirmstep')!
      const confirm2 = within(step2).getByRole('button', { name: confirmName })
      fireEvent.pointerDown(confirm2, { button: 0, pointerId: 304, pointerType: 'touch' })
      act(() => { step2.blur() })
      fireEvent.blur(step2, { relatedTarget: null })
      fireEvent.pointerCancel(confirm2, { pointerId: 304, pointerType: 'touch' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 3. Right-click (button 2) inside .confirmstep must not suppress blur dismissal
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step3 = panel.querySelector<HTMLElement>('.confirmstep')!
      const confirm3 = within(step3).getByRole('button', { name: confirmName })
      fireEvent.pointerDown(confirm3, { button: 2, pointerId: 305 })
      fireEvent.mouseDown(confirm3, { button: 2 })
      act(() => { step3.blur() })
      fireEvent.blur(step3, { relatedTarget: null })
      fireEvent.contextMenu(confirm3)
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(posts).toEqual([])
    },
  )

  it.each(PANELS)(
    '$name: touch pointerDown -> pointerUp -> blur(relatedTarget: null) -> click on Confirm still commits exact POST',
    async ({ selector, endpoint, confirmName, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })

      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step = panel.querySelector<HTMLElement>('.confirmstep')!
      const confirmBtn = within(step).getByRole('button', { name: confirmName })

      fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 306, pointerType: 'touch' })
      fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 306, pointerType: 'touch' })
      act(() => { step.blur() })
      fireEvent.blur(step, { relatedTarget: null })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      fireEvent.click(confirmBtn)

      await waitFor(() => expect(posts).toHaveLength(1))
      expect(posts[0]).toEqual({ url: endpoint, body: { reason } })
    },
  )
})

describe('FINDING 2 [BLOCKING · Regression against main] — SEAT_A 200 OK arriving during SEAT_B must record settled act for SEAT_A without disturbing SEAT_B so returning SEAT_B -> SEAT_A reloads from wire', () => {
  it.each(PANELS)(
    '$name: SEAT_A submits -> SEAT_A -> SEAT_B -> 200 OK settles during SEAT_B (0 reload GETs for SEAT_B) -> SEAT_B -> SEAT_A reloads and unmounts settled act panel',
    async ({ selector, confirmName, reason, settledState, settledReply }) => {
      const pending = deferred<Response>()
      const { container, rerender, tree, gets, setNotices } = await mountActs(
        [makeDraftNotice()],
        () => pending.promise,
        SEAT_A,
        true,
      )
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })
      fireEvent.keyDown(trigger, { key: 'Enter' })
      fireEvent.click(within(panel.querySelector('.confirmstep')!).getByRole('button', { name: confirmName }))

      // Direct switch SEAT_A -> SEAT_B while POST is in flight; SEAT_B types its own draft and opens confirm step
      rerender(tree(SEAT_B))
      const seatB = panelParts(container, selector)
      const seatBReason = 'Provost Chen reviewing independently'
      fireEvent.change(seatB.input, { target: { value: seatBReason } })
      fireEvent.keyDown(seatB.trigger, { key: 'Enter' })
      expect(seatB.panel.querySelector('.confirmstep')).toBeTruthy()
      const getsAtB = gets.length

      // SEAT_A's POST settles 200 OK while SEAT_B is active: SEAT_B stays completely undisturbed
      setNotices([makeDraftNotice({ state: settledState, approvable: false })])
      await act(async () => {
        pending.resolve(jsonResponse(settledReply, 200))
        await flushMicrotasks()
      })
      expect(gets.length).toBe(getsAtB)
      expect(seatB.input.value).toBe(seatBReason)
      expect(seatB.panel.querySelector('.confirmstep')).toBeTruthy()

      // Returning SEAT_B -> SEAT_A must reload from the wire so SEAT_A never sees the already-settled notice as unsigned draft
      rerender(tree(SEAT_A))
      await waitFor(() => expect(gets.length).toBeGreaterThan(getsAtB))
      await waitFor(() => expect(container.querySelector(selector)).toBeNull())
    },
  )
})
