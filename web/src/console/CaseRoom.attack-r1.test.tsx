// Independent adversarial attack witnesses for CaseRoom.tsx (PR 3823, head e6fd8aec).
//
// Each test targets a blocking defect in the newly added ActCeremony and
// seatEpoch logic on BOTH SignPanel and RefusePanel:
//   F1 (Life-safety): active 900ms hold ignores window blur (visible side-by-side
//      window, unfocused button), off-button window pointerup/pointercancel, and
//      touchEnd, committing unintended POST /approve or /reject; window blur
//      during post-commit pointer watch also leaves a stuck latch swallowing the
//      next assistive bare click.
//   F2 (Issue 961 route broken on macOS Safari/Firefox): .confirmstep onBlur
//      unmounts Confirm and Cancel on mousedown (relatedTarget: null) before
//      click fires, preventing confirmation and dropping focus on Cancel.
//   F3 (Regression on ABA 200 OK): seatEpochRef guard in sign()/refuse() drops
//      SEAT_A's own 200 OK acceptance across SEAT_A -> null -> SEAT_A and
//      ConsoleShell's mounted SEAT_A -> SEAT_B -> SEAT_A, failing to empty the
//      sealed draft and failing to reload the now-approved/rejected notice.
//
// Fictional data only. Deterministic fake timers and deferred promises.
// Zero colour literals, zero inline styles, zero raw setTimeout delays.
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom, HOLD_MS } from './CaseRoom'
import type { CardNotice, CardNotices, Seat } from './CaseRoom'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const CARD = '11111111-2222-4333-8444-555555550911'
const N1 = 'aaaaaaaa-0000-4000-8000-000000000911'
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
  onStore,
  children,
}: {
  seat: Seat | null
  onStore?: (store: ReturnType<typeof useSeatMemory>) => void
  children: React.ReactNode
}) {
  const store = useSeatMemory(seat ? seat.handle : null)
  onStore?.(store)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

const PANELS = [
  {
    name: 'SignPanel',
    selector: '.theact:not(.refuseact)',
    endpoint: `/api/console/notices/${N1}/approve`,
    draftKey: `sign:${N1}`,
    confirmName: /Confirm: sign/,
    reason: 'Facilities confirmed Cadwell Commons steam line isolation',
    settledState: 'approved',
    settledReply: { approval_id: 'ap-911', state: 'approved', approved_by: SEAT_A.handle },
  },
  {
    name: 'RefusePanel',
    selector: '.theact.refuseact',
    endpoint: `/api/console/notices/${N1}/reject`,
    draftKey: `reject:${N1}`,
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
        ? { approval_id: 'ap-911', state: 'approved', approved_by: SEAT_A.handle }
        : { notice_id: N1, state: 'rejected', held_rows_withdrawn: 0, rejected_by: SEAT_A.handle },
    ),
  seat: Seat | null = SEAT_A,
  withSeatMemory = false,
) {
  const posts: Array<{ url: string; body: unknown }> = []
  const gets: string[] = []
  let currentNotices = notices
  let latestStore: ReturnType<typeof useSeatMemory> = null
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
        <SeatHarness seat={s} onStore={(st) => { latestStore = st }}>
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
    getStore: () => latestStore,
    setNotices: (next: CardNotice[]) => { currentNotices = next },
  }
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('FINDING 1 [BLOCKING · Life-safety] — active 900ms hold and post-commit pointer watch must respect window blur, off-button window pointerup/pointercancel, and touchEnd', () => {
  it.each(PANELS)(
    '$name: window blur mid-hold (browser still visible side-by-side, button unfocused) aborts 900ms timer and NEVER commits POST',
    async ({ selector, reason }) => {
      const { container, posts } = await mountActs()
      const { input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })

      vi.useFakeTimers()
      // macOS Safari / Firefox / touch pattern: focus stays on reason input during pointerDown
      input.focus()
      expect(document.activeElement).toBe(input)
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 101 })
      expect(trigger.className).toContain('holding')

      act(() => { vi.advanceTimersByTime(300) })
      // User Cmd-Tabs or OS dialog steals window focus while browser stays visible (visibilityState='visible')
      act(() => { window.dispatchEvent(new FocusEvent('blur')) })

      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS + 100)
        await flushMicrotasks()
      })
      expect(trigger.className).not.toContain('holding')
      expect(posts).toEqual([])
    },
  )

  it.each(PANELS)(
    '$name: off-button window pointerup, window pointercancel, and touchEnd mid-hold cancel the hold and NEVER commit POST',
    async ({ selector, reason }) => {
      const { container, posts } = await mountActs()
      const { input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })

      vi.useFakeTimers()

      // 1. Off-button window pointerup
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 102 })
      act(() => { vi.advanceTimersByTime(200) })
      act(() => {
        const ev = new Event('pointerup', { bubbles: true })
        Object.defineProperty(ev, 'pointerId', { value: 102 })
        window.dispatchEvent(ev)
      })
      await act(async () => { vi.advanceTimersByTime(HOLD_MS + 100); await flushMicrotasks() })
      expect(posts).toEqual([])

      // 2. Off-button window pointercancel
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 103 })
      act(() => { vi.advanceTimersByTime(200) })
      act(() => {
        const ev = new Event('pointercancel', { bubbles: true })
        Object.defineProperty(ev, 'pointerId', { value: 103 })
        window.dispatchEvent(ev)
      })
      await act(async () => { vi.advanceTimersByTime(HOLD_MS + 100); await flushMicrotasks() })
      expect(posts).toEqual([])

      // 3. touchEnd on trigger without pointerup
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 104 })
      act(() => { vi.advanceTimersByTime(200) })
      fireEvent.touchEnd(trigger)
      await act(async () => { vi.advanceTimersByTime(HOLD_MS + 100); await flushMicrotasks() })
      expect(posts).toEqual([])
    },
  )

  it.each(PANELS)(
    '$name: window blur during in-flight post-commit pointer watch clears latch so subsequent assistive bare click opens .confirmstep after 409',
    async ({ selector, reason }) => {
      const pending = deferred<Response>()
      const { container } = await mountActs([makeDraftNotice()], () => pending.promise)
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })

      vi.useFakeTimers()
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 105 })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      // Window loses focus while POST is in flight and pointer is released outside browser window
      act(() => { window.dispatchEvent(new FocusEvent('blur')) })

      await act(async () => {
        pending.resolve(jsonResponse({ detail: 'notice state changed concurrently' }, 409))
        await flushMicrotasks()
      })
      expect(trigger.disabled).toBe(false)

      // Next deliberate bare click must open .confirmstep cleanly
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
    },
  )
})

describe('FINDING 2 [BLOCKING] — macOS Safari/Firefox mouseDown inside .confirmstep must not unmount Confirm or Cancel via blur(relatedTarget: null) before click', () => {
  it.each(PANELS)(
    '$name: mouseDown -> blur(relatedTarget: null) -> click on Confirm submits exact POST while outside blur still closes .confirmstep',
    async ({ selector, endpoint, confirmName, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })

      // Control: clicking outside .confirmstep (blur with relatedTarget: null, no mouseDown inside) still closes it
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const stepOutside = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(stepOutside).toBeTruthy()
      fireEvent.blur(stepOutside, { relatedTarget: null })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // macOS Safari / Firefox: mouseDown on Confirm button inside .confirmstep blurs <div tabIndex=-1>
      // with relatedTarget === null BEFORE mouseUp / click!
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(document.activeElement).toBe(step)
      const confirmBtn = within(step).getByRole('button', { name: confirmName })

      fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 201 })
      fireEvent.mouseDown(confirmBtn, { button: 0 })
      fireEvent.blur(step, { relatedTarget: null })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 201 })
      fireEvent.mouseUp(confirmBtn, { button: 0 })
      fireEvent.click(confirmBtn)

      await waitFor(() => expect(posts).toHaveLength(1))
      expect(posts[0]).toEqual({ url: endpoint, body: { reason } })
    },
  )

  it.each(PANELS)(
    '$name: macOS Safari/Firefox mouseDown -> blur(relatedTarget: null) -> click on Cancel restores focus to trigger',
    async ({ selector, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })

      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step = panel.querySelector<HTMLElement>('.confirmstep')!
      const cancelBtn = within(step).getByRole('button', { name: 'Cancel' })

      fireEvent.pointerDown(cancelBtn, { button: 0, pointerId: 202 })
      fireEvent.mouseDown(cancelBtn, { button: 0 })
      fireEvent.blur(step, { relatedTarget: null })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      fireEvent.pointerUp(cancelBtn, { button: 0, pointerId: 202 })
      fireEvent.mouseUp(cancelBtn, { button: 0 })
      fireEvent.click(cancelBtn)

      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(document.activeElement).toBe(trigger)
      expect(posts).toEqual([])
    },
  )
})

describe('FINDING 3 [BLOCKING] — ABA seat transition while POST is in flight must not drop SEAT_A own 200 OK acceptance, leave sealed draft armed, or lie that notice is still draft', () => {
  it.each(PANELS)(
    '$name: SEAT_A -> null -> SEAT_A while POST in flight -> 200 OK empties sealed draft and reloads notice state from wire',
    async ({ selector, draftKey, confirmName, reason, settledState, settledReply }) => {
      const pending = deferred<Response>()
      const { container, rerender, tree, gets, getStore, setNotices } = await mountActs(
        [makeDraftNotice()],
        () => pending.promise,
        SEAT_A,
        true,
      )
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })
      fireEvent.keyDown(trigger, { key: 'Enter' })
      fireEvent.click(within(panel.querySelector('.confirmstep')!).getByRole('button', { name: confirmName }))

      const getsBefore = gets.length
      // Seat signs out and same SEAT_A signs back in while POST is still in flight
      rerender(tree(null))
      rerender(tree(SEAT_A))
      const back = panelParts(container, selector)
      expect(back.trigger.disabled).toBe(true)

      setNotices([makeDraftNotice({ state: settledState, approvable: false })])
      await act(async () => {
        pending.resolve(jsonResponse(settledReply, 200))
        await flushMicrotasks()
      })

      await waitFor(() => expect(gets.length).toBeGreaterThan(getsBefore))
      // Sealed draft must be emptied (never left armed) and act panel unmounted after wire reload
      expect(getStore()?.get(draftKey)).toBe('')
      await waitFor(() => expect(container.querySelector(selector)).toBeNull())
    },
  )

  it.each(PANELS)(
    '$name: mounted ConsoleShell ABA SEAT_A -> SEAT_B -> SEAT_A while POST in flight -> 200 OK reloads notice state from wire',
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

      const getsBefore = gets.length
      rerender(tree(SEAT_B))
      rerender(tree(SEAT_A))
      const back = panelParts(container, selector)
      expect(back.trigger.disabled).toBe(true)

      setNotices([makeDraftNotice({ state: settledState, approvable: false })])
      await act(async () => {
        pending.resolve(jsonResponse(settledReply, 200))
        await flushMicrotasks()
      })

      await waitFor(() => expect(gets.length).toBeGreaterThan(getsBefore))
      await waitFor(() => expect(container.querySelector(selector)).toBeNull())
    },
  )
})
