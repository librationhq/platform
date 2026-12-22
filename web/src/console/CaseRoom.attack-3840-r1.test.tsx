// Independent adversarial attack witnesses for CaseRoom.tsx (PR 3840 Round 1, head 0b49fb78).
//
// Targets THREE BLOCKING life-safety / issue 961 defects in ActCeremony on BOTH
// SignPanel and RefusePanel:
//   FINDING 1 (Shared useInFlight Copy 2 .confirmstep stranding & dual-armed confirm steps —
//     CaseRoom.tsx:1321-1325, 1114-1239, 1528-1549):
//     When two mounted CaseRoom views share useInFlight under SeatMemoryScope
//     (session.ts, ConsolePending.test.tsx, CaseRoom.attack-3834-r3.test.tsx) and
//     Copy 1 commits POST /approve or POST /reject while Copy 2 has .confirmstep open
//     (inFlightRef.current === false, sending === true -> busy === true):
//       (1a) Unlike an active hold (aborted at line 1323), Copy 2's pre-flight
//            .confirmstep is NOT closed when busy becomes true, AND every dismissal
//            guard on Copy 2 gates on !busyRef.current (silently dropping hidden tab
//            visibilitychange, pagehide, popstate/Back, window.blur, Escape,
//            contextmenu, outside pointerdown/focusin, and onBlur). When Copy 1
//            settles 409 (Copy 1 refreshes in place to v2 while Copy 2 still displays
//            stale v1 words/audience/rendering_hash), Copy 2's .confirmstep silently
//            re-arms Confirm: sign / Confirm: refuse on the stale pre-409 notice.
//       (1b) Because Copy 2 ignores outside focusin/pointerdown while busy, opening
//            the sibling panel's .confirmstep on Copy 2 during Copy 1's flight leaves
//            BOTH Confirm: sign AND Confirm: refuse simultaneously open and armed
//            once Copy 1 settles 409, breaking the single-open-step invariant.
//   FINDING 2 (Incomplete seatEpoch transient click suppression preservation —
//     CaseRoom.tsx:1279-1289):
//     Commit 0b49fb785 added hadActiveCompatWindow in the seatEpoch useLayoutEffect
//     with `suppressClickUntilRef.current > 0`, which preserves 450ms touch/disabled
//     windows yet unconditionally discards every active single-frame rAF suppression
//     (`armTransientClickSuppression(undefined)`, where suppressNextClickRef === true
//     and suppressClickUntilRef === 0). When SEAT_A lifts a mouse pointer on an
//     enabled trigger after an aborted >= 250ms hold (onWindowPointerUp:873) OR after
//     a 900ms commit whose fast 409 already re-enabled the button (watchPointerRelease:787),
//     a direct single-mount SEAT_A -> SEAT_B switch before the trailing click wipes
//     suppression and lets SEAT_A's trailing click pop SEAT_B's .confirmstep unasked.
//   FINDING 3 (Unchecked >4px shift/drag on <250ms pointer release & multi-touch
//     secondary touchend breaking primary hold tracking —
//     CaseRoom.tsx:866-875, 1379-1386, 1403-1411):
//       (3a) onWindowPointerUp, button.onPointerUp, and button.onTouchEnd call stopHold()
//            (discarding startRectRef and startPointRef) without checking rectShifted or
//            pointMoved against SHIFT_TOLERANCE_PX (4px). An unannounced >4px layout
//            shift under a stationary touch (no pointermove, no ResizeObserver size
//            change) or a coalesced >4px drag released under 250ms fails to suppress the
//            trailing click and pops .confirmstep open unasked on the shifted target.
//       (3b) button.onTouchEnd ignores ev.touches.length > 0 and calls stopHold() without
//            arming watchPointerRelease(pid). When a secondary finger/palm lifts while
//            the primary touch finger remains on the trigger, primary hold tracking is
//            silently destroyed so the primary finger's later release (>250ms) and
//            trailing touch click pop .confirmstep open unasked.
//
// Fictional data only. Deterministic fake timers and deferred promises.
// Zero colour literals, zero inline styles, zero raw setTimeout delays.
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom, HOLD_MS } from './CaseRoom'
import type { CardNotice, CardNotices, Seat } from './CaseRoom'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const CARD = '11111111-2222-4333-8444-5555a5553840'
const N1 = 'aaaaaaaa-0000-4000-8000-0000a0003840'
const SEAT_A: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const SEAT_B: Seat = { handle: 'provost-chen', display_name: 'Provost Chen' }
const DIGEST_V1 = 'a'.repeat(64)
const DIGEST_V2 = 'b'.repeat(64)

const WORDS_V1 = {
  source: 'notice_columns' as const,
  body: 'Advisory for Cadwell Commons: avoid the north stairwell until facilities clears the steam line. — Meridian Ridge College',
  refusal: null,
  instruction: 'Avoid the north stairwell until facilities clears the steam line.',
}

const WORDS_V2 = {
  source: 'notice_columns' as const,
  body: 'URGENT EVACUATION for all Meridian Ridge residence halls: exit immediately to the south quad. — Meridian Ridge College',
  refusal: null,
  instruction: 'Exit immediately to the south quad.',
}

function makeDraftNotice(over: Partial<CardNotice> = {}): CardNotice {
  return {
    notice_id: N1,
    state: 'draft',
    owner_ref: 'ops-lead',
    urgency: 'urgent',
    harm_correction: false,
    expiry: '2026-12-22T20:00:00.000Z',
    approval: null,
    recipient_count: 143,
    deliveries: [],
    confession: null,
    words: WORDS_V1,
    approvable: true,
    unapprovable_reason: null,
    rendering_hash: DIGEST_V1,
    approvable_detail: null,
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

function makeRect(left: number, top: number, width = 180, height = 44): DOMRect {
  return {
    x: left,
    y: top,
    left,
    top,
    width,
    height,
    right: left + width,
    bottom: top + height,
    toJSON: () => ({}),
  } as DOMRect
}

async function flushMicrotasks() {
  for (let i = 0; i < 12; i += 1) {
    await Promise.resolve()
  }
}

function SeatHarness({ seat, children }: { seat: Seat | null; children: React.ReactNode }) {
  const store = useSeatMemory(seat ? seat.handle : null)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

const PANELS = [
  {
    name: 'SignPanel',
    selector: '.theact:not(.refuseact)',
    otherSelector: '.theact.refuseact',
    confirmName: /Confirm: sign/,
    reason: 'Facilities confirmed Cadwell Commons steam line isolation',
  },
  {
    name: 'RefusePanel',
    selector: '.theact.refuseact',
    otherSelector: '.theact:not(.refuseact)',
    confirmName: /Confirm: refuse/,
    reason: 'Draft names the wrong stairwell for Cadwell Commons',
  },
] as const

function panelParts(root: Element, selector: string) {
  const panel = root.querySelector<HTMLElement>(selector)
  expect(panel, `missing panel ${selector}`).toBeTruthy()
  const input = panel!.querySelector<HTMLInputElement>('input.reasonin')
  const trigger = panel!.querySelector<HTMLButtonElement>('button.signhold')
  expect(input).toBeTruthy()
  expect(trigger).toBeTruthy()
  return { panel: panel!, input: input!, trigger: trigger! }
}

afterEach(() => {
  Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
  Object.defineProperty(document, 'hidden', { value: false, configurable: true })
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('FINDING 1 [BLOCKING · Life-safety / issue 961 confirm-step stranding under shared useInFlight] — peer mount sending=true must close non-owning pre-flight .confirmstep instead of stranding and re-arming it across dismissal events or leaving dual-armed confirm steps', () => {
  it.each(PANELS)(
    '$name (1a): Copy 1 committing via shared useInFlight closes Copy 2 pre-flight .confirmstep so tab-hide/popstate/blur/Escape and 409 refusal never re-arm stale v1 Confirm on Copy 2',
    async ({ selector, confirmName, reason }) => {
      const pending = deferred<Response>()
      let getCount = 0
      const posts: string[] = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (init?.method === 'POST') {
          posts.push(url)
          return pending.promise
        }
        getCount += 1
        const notice = getCount <= 2
          ? makeDraftNotice()
          : makeDraftNotice({ words: WORDS_V2, recipient_count: 1400, rendering_hash: DIGEST_V2 })
        return jsonResponse({ card_id: CARD, notices: [notice] } satisfies CardNotices)
      })

      const { container } = render(
        <SeatMemoryScope>
          <SeatHarness seat={SEAT_A}>
            <main className="console">
              <div data-testid="copy1"><CaseRoom cardId={CARD} seat={SEAT_A} /></div>
              <div data-testid="copy2"><CaseRoom cardId={CARD} seat={SEAT_A} /></div>
            </main>
          </SeatHarness>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(container.querySelectorAll('.casenote')).toHaveLength(2))
      const c1 = panelParts(container.querySelector('[data-testid="copy1"]')!, selector)
      const c2 = panelParts(container.querySelector('[data-testid="copy2"]')!, selector)
      fireEvent.change(c1.input, { target: { value: reason } })
      await waitFor(() => expect(c2.trigger.disabled).toBe(false))

      vi.useFakeTimers()

      // Copy 1 starts 900ms hold; Copy 2 opens .confirmstep via Enter at t=200ms
      fireEvent.pointerDown(c1.trigger, { button: 0, pointerId: 101, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(200) })
      fireEvent.keyDown(c2.trigger, { key: 'Enter' })
      expect(c2.panel.querySelector('.confirmstep')).toBeTruthy()
      expect(c1.trigger.className).toContain('holding')

      // Copy 1 commits at t=900ms -> shared sending=true disables Copy 2
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS - 200)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)
      expect(c2.trigger.disabled).toBe(true)

      // During Copy 1's flight, operator hides tab, hits Back, blurs window, and presses Escape
      Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
      Object.defineProperty(document, 'hidden', { value: true, configurable: true })
      act(() => { document.dispatchEvent(new Event('visibilitychange')) })
      Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
      Object.defineProperty(document, 'hidden', { value: false, configurable: true })
      act(() => { document.dispatchEvent(new Event('visibilitychange')) })
      act(() => { window.dispatchEvent(new PopStateEvent('popstate')) })
      act(() => { window.dispatchEvent(new FocusEvent('blur')) })
      fireEvent.keyDown(document.body, { key: 'Escape' })

      // Copy 1 settles with 409 (Copy 1 refreshes to v2; Copy 2 still displays stale v1)
      await act(async () => {
        pending.resolve(jsonResponse({ detail: 'This notice changed since review.' }, 409))
        await flushMicrotasks()
      })
      expect(c2.trigger.disabled).toBe(false)

      const stranded = c2.panel.querySelector<HTMLElement>('.confirmstep')
      const confirmBtn = stranded
        ? within(stranded).getByRole('button', { name: confirmName }) as HTMLButtonElement
        : null
      expect(
        stranded,
        `Copy 2 pre-flight .confirmstep stayed open and re-armed after Copy 1 flight + dismissal + 409 (disabled=${confirmBtn?.disabled})`,
      ).toBeNull()

      // Control: a fresh deliberate Enter on Copy 2 opens .confirmstep cleanly
      fireEvent.keyDown(c2.trigger, { key: 'Enter' })
      expect(c2.panel.querySelector('.confirmstep')).toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name (1b): opening sibling panel .confirmstep on Copy 2 during Copy 1 flight must never leave TWO simultaneously armed .confirmstep groups (Sign + Refuse) after Copy 1 409',
    async ({ selector, otherSelector, reason }) => {
      const pending = deferred<Response>()
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
        if (init?.method === 'POST') return pending.promise
        return jsonResponse({ card_id: CARD, notices: [makeDraftNotice()] } satisfies CardNotices)
      })

      const { container } = render(
        <SeatMemoryScope>
          <SeatHarness seat={SEAT_A}>
            <main className="console">
              <div data-testid="copy1"><CaseRoom cardId={CARD} seat={SEAT_A} /></div>
              <div data-testid="copy2"><CaseRoom cardId={CARD} seat={SEAT_A} /></div>
            </main>
          </SeatHarness>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(container.querySelectorAll('.casenote')).toHaveLength(2))
      const c1 = panelParts(container.querySelector('[data-testid="copy1"]')!, selector)
      const c2 = panelParts(container.querySelector('[data-testid="copy2"]')!, selector)
      const c2Other = panelParts(container.querySelector('[data-testid="copy2"]')!, otherSelector)
      fireEvent.change(c1.input, { target: { value: reason } })
      fireEvent.change(c2Other.input, { target: { value: 'Independent sibling reason' } })
      await waitFor(() => expect(c2.trigger.disabled).toBe(false))

      vi.useFakeTimers()
      fireEvent.pointerDown(c1.trigger, { button: 0, pointerId: 102, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(200) })
      fireEvent.keyDown(c2.trigger, { key: 'Enter' })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS - 200)
        await flushMicrotasks()
      })
      expect(c2.trigger.disabled).toBe(true)

      // Operator moves focus to the opposing panel on Copy 2 and opens its .confirmstep
      act(() => { c2Other.trigger.focus() })
      fireEvent.keyDown(c2Other.trigger, { key: 'Enter' })

      await act(async () => {
        pending.resolve(jsonResponse({ detail: 'refused' }, 409))
        await flushMicrotasks()
      })

      const openSteps = [...container.querySelector('[data-testid="copy2"]')!.querySelectorAll<HTMLElement>('.confirmstep')]
      const armedConfirms = openSteps.filter((s) => !s.querySelector<HTMLButtonElement>('button.fill')!.disabled)
      expect(
        armedConfirms.length,
        'both SignPanel and RefusePanel .confirmstep groups ended up simultaneously open and armed on Copy 2',
      ).toBeLessThanOrEqual(1)
    },
  )
})

describe('FINDING 2 [BLOCKING · Life-safety / issue 961 incomplete seatEpoch suppression preservation] — direct SEAT_A -> SEAT_B switch must preserve active single-frame mouse click suppression across pointerup', () => {
  it.each(PANELS)(
    '$name: SEAT_A aborted >=250ms mouse pointerUp or post-commit 409 mouse pointerUp -> immediate SEAT_A -> SEAT_B switch must suppress SEAT_A trailing click while next frame allows SEAT_B deliberate click',
    async ({ selector, reason }) => {
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
        if (init?.method === 'POST') return jsonResponse({ detail: 'refused' }, 409)
        return jsonResponse({ card_id: CARD, notices: [makeDraftNotice()] } satisfies CardNotices)
      })
      const tree = (s: Seat) => (
        <SeatMemoryScope>
          <SeatHarness seat={s}>
            <main className="console">
              <CaseRoom cardId={CARD} seat={s} />
            </main>
          </SeatHarness>
        </SeatMemoryScope>
      )
      const { container, rerender } = render(tree(SEAT_A))
      await waitFor(() => expect(container.querySelector('.casenote')).toBeTruthy())
      const seatA = panelParts(container, selector)
      fireEvent.change(seatA.input, { target: { value: reason } })
      vi.useFakeTimers()

      // 2a: SEAT_A holds mouse >=250ms (300ms) -> pointerUp arms single-frame rAF suppression
      //     (suppressClickUntilRef === 0) -> direct SEAT_A -> SEAT_B switch before trailing click
      fireEvent.pointerDown(seatA.trigger, { button: 0, pointerId: 201, pointerType: 'mouse', isPrimary: true })
      act(() => { vi.advanceTimersByTime(300) })
      fireEvent.pointerUp(seatA.trigger, { button: 0, pointerId: 201, pointerType: 'mouse', isPrimary: true })

      rerender(tree(SEAT_B))
      const seatB = panelParts(container, selector)
      fireEvent.change(seatB.input, { target: { value: 'Provost Chen independent reason' } })
      expect(seatB.trigger.disabled).toBe(false)

      fireEvent.click(seatB.trigger)
      expect(
        seatB.panel.querySelector('.confirmstep'),
        'SEAT_A >=250ms mouse release trailing click popped SEAT_B .confirmstep after seatEpoch switch',
      ).toBeNull()

      // 2b: SEAT_A 900ms mouse commit + fast 409 while held -> pointerUp on enabled button
      //     -> direct SEAT_A -> SEAT_B switch before trailing click
      rerender(tree(SEAT_A))
      const seatA2 = panelParts(container, selector)
      fireEvent.change(seatA2.input, { target: { value: `${reason} (second cycle)` } })
      fireEvent.pointerDown(seatA2.trigger, { button: 0, pointerId: 202, pointerType: 'mouse', isPrimary: true })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(seatA2.trigger.disabled).toBe(false)
      fireEvent.pointerUp(seatA2.trigger, { button: 0, pointerId: 202, pointerType: 'mouse', isPrimary: true })

      rerender(tree(SEAT_B))
      const seatB2 = panelParts(container, selector)
      fireEvent.change(seatB2.input, { target: { value: 'Provost Chen post-commit review' } })
      fireEvent.click(seatB2.trigger)
      expect(
        seatB2.panel.querySelector('.confirmstep'),
        'SEAT_A post-commit mouse release trailing click popped SEAT_B .confirmstep after seatEpoch switch',
      ).toBeNull()

      // Control: advancing past single rAF (50ms) with no trailing click clears suppression cleanly
      rerender(tree(SEAT_A))
      const seatA3 = panelParts(container, selector)
      fireEvent.change(seatA3.input, { target: { value: `${reason} (control)` } })
      fireEvent.pointerDown(seatA3.trigger, { button: 0, pointerId: 203, pointerType: 'mouse', isPrimary: true })
      act(() => { vi.advanceTimersByTime(300) })
      fireEvent.pointerUp(seatA3.trigger, { button: 0, pointerId: 203, pointerType: 'mouse', isPrimary: true })
      rerender(tree(SEAT_B))
      const seatB3 = panelParts(container, selector)
      fireEvent.change(seatB3.input, { target: { value: 'Provost Chen deliberate bare click' } })
      act(() => { vi.advanceTimersByTime(50) })
      fireEvent.click(seatB3.trigger)
      expect(
        seatB3.panel.querySelector('.confirmstep'),
        'single-frame mouse suppression failed to expire cleanly after rAF for SEAT_B deliberate click',
      ).toBeTruthy()
    },
  )
})

describe('FINDING 3 [BLOCKING · Life-safety / issue 961 shifted-target <250ms release & multi-touch secondary touchend bypass] — pointerUp must enforce SHIFT_TOLERANCE_PX (4px) and onTouchEnd must ignore secondary lifts while primary touch stays down', () => {
  it.each(PANELS)(
    '$name (3a): unannounced >4px layout shift or coalesced >4px pointer drag released under 250ms suppresses trailing click while stationary <=4px tap still opens .confirmstep',
    async ({ selector, reason }) => {
      vi.spyOn(globalThis, 'fetch').mockImplementation(async () =>
        jsonResponse({ card_id: CARD, notices: [makeDraftNotice()] } satisfies CardNotices),
      )
      const { container } = render(
        <main className="console">
          <CaseRoom cardId={CARD} seat={SEAT_A} />
        </main>,
      )
      await waitFor(() => expect(container.querySelector('.casenote')).toBeTruthy())
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })

      let rect = makeRect(100, 200)
      vi.spyOn(trigger, 'getBoundingClientRect').mockImplementation(() => rect)
      vi.useFakeTimers()

      // 3a-1: Unannounced 20px target rect shift during 100ms stationary touch press
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 301, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      act(() => { vi.advanceTimersByTime(100) })
      rect = makeRect(100, 220)
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 301, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'unannounced 20px target shift during 100ms stationary touch popped .confirmstep unasked',
      ).toBeNull()

      // 3a-2: Coalesced 40px pointer drag between pointerDown and pointerUp (<250ms, no pointermove)
      rect = makeRect(100, 200)
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 302, pointerType: 'touch', isPrimary: true, clientX: 110, clientY: 210,
      })
      act(() => { vi.advanceTimersByTime(100) })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 302, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 210,
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'coalesced 40px pointer drag under 250ms popped .confirmstep unasked',
      ).toBeNull()

      // Control: stationary short tap (<=4px shift & movement, <250ms) still opens .confirmstep cleanly
      rect = makeRect(100, 200)
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 303, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      act(() => { vi.advanceTimersByTime(50) })
      rect = makeRect(100, 202)
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 303, pointerType: 'touch', isPrimary: true, clientX: 122, clientY: 210,
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'stationary short tap (<=4px) failed to open .confirmstep',
      ).toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name (3b): secondary finger touchend (ev.touches.length > 0) while primary touch stays down must preserve primary hold tracking so primary release >250ms suppresses trailing click',
    async ({ selector, reason }) => {
      vi.spyOn(globalThis, 'fetch').mockImplementation(async () =>
        jsonResponse({ card_id: CARD, notices: [makeDraftNotice()] } satisfies CardNotices),
      )
      const { container } = render(
        <main className="console">
          <CaseRoom cardId={CARD} seat={SEAT_A} />
        </main>,
      )
      await waitFor(() => expect(container.querySelector('.casenote')).toBeTruthy())
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      fireEvent.pointerDown(trigger, { button: 0, pointerId: 311, pointerType: 'touch', isPrimary: true })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(100) })

      // Secondary palm/finger lifts while primary touch remains down (touches.length === 1)
      fireEvent.touchEnd(trigger, { touches: [{ identifier: 311 }] as unknown as TouchList })
      expect(trigger.className, 'secondary finger touchend silently killed primary touch hold').toContain('holding')

      // Primary finger remains down until 600ms (>250ms), then lifts + trailing touch click
      act(() => { vi.advanceTimersByTime(500) })
      fireEvent.pointerUp(trigger, { button: 0, pointerId: 311, pointerType: 'touch', isPrimary: true })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'primary touch release after secondary touchend popped .confirmstep unasked',
      ).toBeNull()
    },
  )
})
