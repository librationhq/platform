// Independent adversarial attack witnesses for CaseRoom.tsx (PR 3840 Round 2, head b3d8825a).
//
// Targets TWO BLOCKING life-safety / issue 961 x DD-033 (issue 493) defects in
// ActCeremony on BOTH SignPanel and RefusePanel:
//
//   FINDING 1 (Layout-shift bypass of watchPointerRelease under W3C implicit
//     touch capture and disabled-button ancestor retargeting —
//     CaseRoom.tsx:877-901, 940-949, 1141-1163, 1429-1446):
//     Commit 8cc4d87f8 added bounding-rect hit-testing inside isPointerOnButton
//     and added a `layoutShifted && isPointInNonEmptyBox(startRect, pt)` guard
//     to onWindowPointerUp (993-1001), button.onPointerUp (1547-1555), and
//     button.onTouchEnd (1637-1642). However, abortActiveHold (940-949),
//     completeHold (1160-1161), and the seatEpoch handoff (1440-1442) all call
//     stopHold() — wiping startRectRef.current = null (845) — and transition to
//     watchPointerRelease(pid, tid) without passing or preserving startRect.
//     When any layout shift (>4px) moves the trigger button away from the
//     operator's stationary finger before pointerup:
//       (1a) Mid-hold 409 refreshInPlace expanding .draftwell from v1 to longer
//            v2 words (DD-033 / issue 493) aborts the hold into
//            watchPointerRelease via draftKey; lifting the stationary finger
//            under W3C implicit touch capture (ev.target === trigger at old
//            startRect coordinates) fails isPointerOnButton against the shifted
//            rect, drops suppression, and lets the trailing compatibility click
//            pop .confirmstep open unasked over unreviewed v2 words & audience.
//       (1b) Mid-hold scroll, resize, or ResizeObserver layout shift aborts
//            into watchPointerRelease without startRect, so lifting the
//            stationary finger drops suppression and pops .confirmstep unasked.
//       (1c) Post-commit 900ms hold + fast 409 layout shift (both enabled
//            implicit-capture pointerup and disabled ancestor-retargeted
//            pointerup) and direct SEAT_A -> SEAT_B layout shift drop
//            suppression in watchPointerRelease and pop .confirmstep unasked.
//
//   FINDING 2 (Cross-pointer touch hijacking of mouse/pen holds & watchers and
//     multi-touch activeTouchIdRef / pendingTouchIdRef corruption —
//     CaseRoom.tsx:545-566, 725-738, 911-914, 1018-1025, 1518-1665):
//     ActCeremony records holdSourceRef = 'pointer' without tracking
//     pointerType ('mouse' | 'pen' | 'touch'), unconditionally writes
//     activeTouchIdRef in onTouchStart whenever it is null (1585-1590),
//     unconditionally overwrites pendingTouchIdRef (1598), and returns false
//     from isSecondaryTouchEvent whenever ev.touches is empty (554):
//       (2a) During an active mouse/pen hold or mouse/pen watchPointerRelease,
//            a stray touch (touchStart + <250ms touchEnd) or OS stylus
//            palm-rejection touchcancel (touches: []) kills the mouse/pen hold
//            without arming watchPointerRelease — or tears down an active
//            mouse/pen watchPointerRelease — so releasing the mouse/pen (>250ms
//            aborted hold or post-commit 409) pops .confirmstep open unasked.
//       (2b) During an active touch hold with activeTouchIdRef === null, a
//            secondary finger touching and lifting on the trigger (50-100ms)
//            hijacks activeTouchIdRef and calls stopHold() without arming
//            watchPointerRelease, so the primary finger's release at 600ms +
//            trailing click pops .confirmstep open unasked.
//       (2c) When a primary finger fires touchStart before pointerDown and a
//            second finger lands on the trigger before pointerDown, onTouchStart
//            overwrites pendingTouchIdRef with the second finger's identifier.
//            Lifting the primary finger at 100ms (touchEnd) is then ignored as
//            secondary, so the 900ms timer commits POST /approve or POST
//            /reject 800ms after the operator lifted their finger.
//
// Fictional data only. Deterministic fake timers and deferred promises.
// Zero colour literals, zero inline styles, zero raw setTimeout delays.
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom, HOLD_MS } from './CaseRoom'
import type { CardNotice, CardNotices, Seat } from './CaseRoom'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const CARD = '11111111-2222-4333-8444-5555b5553840'
const N1 = 'aaaaaaaa-0000-4000-8000-0000b0003840'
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
  body: 'URGENT EVACUATION for all Meridian Ridge residence halls: exit immediately to the south quad and await further instruction from campus safety. — Meridian Ridge College',
  refusal: null,
  instruction: 'Exit immediately to the south quad and await further instruction.',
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
    endpoint: `/api/console/notices/${N1}/approve`,
    reason: 'Facilities confirmed Cadwell Commons steam line isolation',
  },
  {
    name: 'RefusePanel',
    selector: '.theact.refuseact',
    endpoint: `/api/console/notices/${N1}/reject`,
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

function dispatchTouchCancel(
  target: EventTarget,
  touches: Array<{ identifier: number; clientX?: number; clientY?: number }>,
  changedTouches: Array<{ identifier: number; clientX?: number; clientY?: number }>,
) {
  const ev = new Event('touchcancel', { bubbles: true, cancelable: false })
  Object.defineProperty(ev, 'touches', { value: touches })
  Object.defineProperty(ev, 'changedTouches', { value: changedTouches })
  act(() => { target.dispatchEvent(ev) })
}

const origResizeObserver = globalThis.ResizeObserver

afterEach(() => {
  globalThis.ResizeObserver = origResizeObserver
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('FINDING 1 [BLOCKING · Life-safety / issue 961 x DD-033 layout-shift bypass of watchPointerRelease] — abortActiveHold, completeHold, and seatEpoch handoff must preserve startRect across layout shifts under W3C implicit touch capture and disabled ancestor retargeting', () => {
  it.each(PANELS)(
    '$name (1a): mid-hold 409 refreshInPlace expanding draft words (>4px shift) aborts into watchPointerRelease and must suppress stationary touch release + trailing click over unreviewed v2 notice',
    async ({ selector, reason }) => {
      const slowRefresh = deferred<Response>()
      let reads = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
        if (init?.method === 'POST') {
          return jsonResponse({ detail: 'This notice changed since review.' }, 409)
        }
        reads += 1
        if (reads === 1) {
          return jsonResponse({ card_id: CARD, notices: [makeDraftNotice()] } satisfies CardNotices)
        }
        return slowRefresh.promise
      })

      const { container } = render(
        <main className="console">
          <CaseRoom cardId={CARD} seat={SEAT_A} />
        </main>,
      )
      await waitFor(() => expect(container.querySelector('.casenote')).toBeTruthy())
      const signP = panelParts(container, '.theact:not(.refuseact)')
      const targetP = panelParts(container, selector)
      fireEvent.change(signP.input, { target: { value: 'Checking sign version before action' } })
      fireEvent.change(targetP.input, { target: { value: reason } })

      // Trigger a SignPanel 409 so card-wide slow refreshInPlace (reads === 2) is in flight
      fireEvent.keyDown(signP.trigger, { key: 'Enter' })
      fireEvent.click(within(signP.panel.querySelector('.confirmstep')!).getByRole('button', { name: /Confirm: sign/ }))
      await waitFor(() => expect(reads).toBe(2))
      await waitFor(() => expect(targetP.trigger.disabled).toBe(false))

      let rect = makeRect(100, 200, 180, 44)
      vi.spyOn(targetP.trigger, 'getBoundingClientRect').mockImplementation(() => rect)
      vi.useFakeTimers()

      // Operator starts stationary touch hold at (150, 220) inside startRect (100..280, 200..244)
      fireEvent.pointerDown(targetP.trigger, {
        button: 0, pointerId: 801, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      expect(targetP.trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(400) })

      // Slow refreshInPlace lands longer v2 words (1400 phones, DIGEST_V2) pushing trigger down 80px
      rect = makeRect(100, 280, 180, 44)
      await act(async () => {
        slowRefresh.resolve(jsonResponse({
          card_id: CARD,
          notices: [makeDraftNotice({
            words: WORDS_V2,
            recipient_count: 1400,
            rendering_hash: DIGEST_V2,
          })],
        } satisfies CardNotices))
        await flushMicrotasks()
      })
      expect(targetP.trigger.className).not.toContain('holding')
      expect(signP.panel.querySelector('.draftwell')!.textContent).toContain('URGENT EVACUATION')

      // Operator lifts stationary finger at (150, 220) under W3C implicit touch capture (target === trigger)
      fireEvent.pointerUp(targetP.trigger, {
        button: 0, pointerId: 801, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      act(() => { vi.advanceTimersByTime(30) })
      fireEvent.click(targetP.trigger)
      expect(
        targetP.panel.querySelector('.confirmstep'),
        'stationary touch release after 409 refreshInPlace layout shift bypassed watchPointerRelease and popped .confirmstep over unreviewed v2 notice',
      ).toBeNull()

      // Positive control: after COMPAT_CLICK_MS (> 450ms), a deliberate bare click opens .confirmstep cleanly
      act(() => { vi.advanceTimersByTime(450) })
      fireEvent.click(targetP.trigger)
      expect(targetP.panel.querySelector('.confirmstep')).toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name (1b): mid-hold scroll, resize, and ResizeObserver layout shifts (>4px) abort into watchPointerRelease and must suppress stationary touch release, while stationary-button drag-off still clears suppression',
    async ({ selector, reason }) => {
      let roCallback: ResizeObserverCallback | null = null
      class FakeResizeObserver {
        constructor(cb: ResizeObserverCallback) { roCallback = cb }
        observe() {}
        unobserve() {}
        disconnect() { roCallback = null }
      }
      globalThis.ResizeObserver = FakeResizeObserver as unknown as typeof ResizeObserver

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

      let rect = makeRect(100, 200, 180, 44)
      vi.spyOn(trigger, 'getBoundingClientRect').mockImplementation(() => rect)
      vi.useFakeTimers()

      const shiftAborts: Array<[string, () => void]> = [
        ['scroll', () => {
          rect = makeRect(100, 290, 180, 44)
          act(() => { window.dispatchEvent(new Event('scroll')) })
        }],
        ['resize', () => {
          rect = makeRect(100, 290, 180, 44)
          act(() => { window.dispatchEvent(new Event('resize')) })
        }],
        ['ResizeObserver', () => {
          rect = makeRect(100, 290, 180, 44)
          expect(roCallback).toBeTruthy()
          act(() => { roCallback!([], {} as ResizeObserver) })
        }],
      ]

      let pid = 810
      for (const [label, triggerShift] of shiftAborts) {
        pid += 1
        rect = makeRect(100, 200, 180, 44)
        fireEvent.pointerDown(trigger, {
          button: 0, pointerId: pid, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
        })
        expect(trigger.className, `holding before ${label}`).toContain('holding')
        act(() => { vi.advanceTimersByTime(120) })

        triggerShift()
        expect(trigger.className, `aborted on ${label}`).not.toContain('holding')

        fireEvent.pointerUp(trigger, {
          button: 0, pointerId: pid, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
        })
        act(() => { vi.advanceTimersByTime(30) })
        fireEvent.click(trigger)
        expect(
          panel.querySelector('.confirmstep'),
          `stationary touch release after ${label} layout shift bypassed watchPointerRelease and popped .confirmstep unasked`,
        ).toBeNull()
        act(() => { vi.advanceTimersByTime(450) })
      }

      // Positive control: dragging off a STATIONARY button to (10, 10) must NOT arm suppression
      rect = makeRect(100, 200, 180, 44)
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 819, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      fireEvent.pointerLeave(trigger, { pointerId: 819, pointerType: 'touch', isPrimary: true })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 819, pointerType: 'touch', isPrimary: true, clientX: 10, clientY: 10,
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'stationary-button drag-off falsely suppressed deliberate bare assistive click',
      ).toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name (1c): post-commit 900ms hold + layout shift (enabled implicit capture and disabled ancestor-retargeted pointerup) and direct SEAT_A -> SEAT_B layout shift preserve startRect in watchPointerRelease',
    async ({ selector, reason }) => {
      const pending = deferred<Response>()
      let postCall = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
        if (init?.method === 'POST') {
          postCall += 1
          if (postCall === 1) return jsonResponse({ detail: 'refused immediately with reflow' }, 409)
          return pending.promise
        }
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

      let rect = makeRect(100, 200, 180, 44)
      vi.spyOn(seatA.trigger, 'getBoundingClientRect').mockImplementation(() => rect)
      vi.useFakeTimers()

      // 1c-1: Post-commit 900ms touch hold -> immediate 409 shifts button down 80px -> stationary release
      fireEvent.pointerDown(seatA.trigger, {
        button: 0, pointerId: 821, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(seatA.trigger.disabled).toBe(false)
      rect = makeRect(100, 280, 180, 44)
      fireEvent.pointerUp(seatA.trigger, {
        button: 0, pointerId: 821, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      act(() => { vi.advanceTimersByTime(30) })
      fireEvent.click(seatA.trigger)
      expect(
        seatA.panel.querySelector('.confirmstep'),
        'post-commit stationary touch release after layout shift popped .confirmstep unasked',
      ).toBeNull()
      act(() => { vi.advanceTimersByTime(450) })

      // 1c-2: Post-commit 900ms touch hold -> still disabled + shifted down 80px -> ancestor-retargeted
      //       pointerup on .actrow at (150, 220) -> fast 25ms 409 re-enables -> trailing compat click
      rect = makeRect(100, 200, 180, 44)
      fireEvent.pointerDown(seatA.trigger, {
        button: 0, pointerId: 822, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(seatA.trigger.disabled).toBe(true)
      rect = makeRect(100, 280, 180, 44)
      const actrow = seatA.trigger.closest('.actrow')!
      fireEvent.pointerUp(actrow, {
        button: 0, pointerId: 822, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      act(() => { vi.advanceTimersByTime(25) })
      await act(async () => {
        pending.resolve(jsonResponse({ detail: 'fast 25ms refusal after disabled shifted release' }, 409))
        await flushMicrotasks()
      })
      expect(seatA.trigger.disabled).toBe(false)
      fireEvent.click(seatA.trigger)
      expect(
        seatA.panel.querySelector('.confirmstep'),
        'disabled ancestor-retargeted pointerup after layout shift bypassed watchPointerRelease and popped .confirmstep',
      ).toBeNull()
      act(() => { vi.advanceTimersByTime(450) })

      // 1c-3: Direct SEAT_A -> SEAT_B switch mid-hold shifts button rect (e.g. refusal banner cleared)
      rect = makeRect(100, 200, 180, 44)
      fireEvent.pointerDown(seatA.trigger, {
        button: 0, pointerId: 823, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      act(() => { vi.advanceTimersByTime(300) })
      rect = makeRect(100, 270, 180, 44)
      rerender(tree(SEAT_B))
      const seatB = panelParts(container, selector)
      vi.spyOn(seatB.trigger, 'getBoundingClientRect').mockImplementation(() => rect)
      fireEvent.change(seatB.input, { target: { value: 'Provost Chen reviewing after switch' } })
      expect(seatB.trigger.disabled).toBe(false)

      fireEvent.pointerUp(seatB.trigger, {
        button: 0, pointerId: 823, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      act(() => { vi.advanceTimersByTime(25) })
      fireEvent.click(seatB.trigger)
      expect(
        seatB.panel.querySelector('.confirmstep'),
        'direct seatEpoch switch + layout shift lost startRect in watchPointerRelease and popped SEAT_B .confirmstep',
      ).toBeNull()
    },
  )
})

describe('FINDING 2 [BLOCKING · Life-safety / issue 961 cross-pointer touch hijacking & multi-touch pendingTouchIdRef/activeTouchIdRef corruption] — mouse/pen holds and watchers must ignore unrelated touch events, and secondary touchStart must never hijack primary touch tracking', () => {
  it.each(PANELS)(
    '$name (2a): stray touchstart/touchend or OS palm-rejection touchcancel during active mouse/pen hold or mouse/pen watchPointerRelease must never destroy hold tracking or pop .confirmstep unasked',
    async ({ selector, reason }) => {
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
        if (init?.method === 'POST') return jsonResponse({ detail: 'refused for mouse/pen check' }, 409)
        return jsonResponse({ card_id: CARD, notices: [makeDraftNotice()] } satisfies CardNotices)
      })
      const { container } = render(
        <main className="console">
          <CaseRoom cardId={CARD} seat={SEAT_A} />
        </main>,
      )
      await waitFor(() => expect(container.querySelector('.casenote')).toBeTruthy())
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      // 2a-1: Active mouse hold + stray finger touchStart/touchEnd (<250ms) on trigger -> mouse lifts at 600ms
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 901, pointerType: 'mouse', isPrimary: true, clientX: 150, clientY: 220,
      })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(100) })
      fireEvent.touchStart(trigger, {
        touches: [{ identifier: 71, clientX: 150, clientY: 220 }] as unknown as TouchList,
        changedTouches: [{ identifier: 71, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      act(() => { vi.advanceTimersByTime(50) })
      fireEvent.touchEnd(trigger, {
        touches: [] as unknown as TouchList,
        changedTouches: [{ identifier: 71, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      const stillHoldingMouse = trigger.className.includes('holding')

      act(() => { vi.advanceTimersByTime(450) })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 901, pointerType: 'mouse', isPrimary: true, clientX: 150, clientY: 220,
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'stray touch during mouse hold destroyed suppression so 600ms aborted mouse release popped .confirmstep',
      ).toBeNull()
      expect(stillHoldingMouse, 'stray touchEnd killed active mouse hold').toBe(true)

      // 2a-2: Active stylus/pen hold + OS palm-rejection touchcancel (touches: []) -> pen lifts at 600ms
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 902, pointerType: 'pen', isPrimary: true, clientX: 150, clientY: 220,
      })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(100) })
      dispatchTouchCancel(document.body, [], [{ identifier: 72, clientX: 10, clientY: 400 }])
      const stillHoldingPen = trigger.className.includes('holding')

      act(() => { vi.advanceTimersByTime(500) })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 902, pointerType: 'pen', isPrimary: true, clientX: 150, clientY: 220,
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'OS palm-rejection touchcancel during pen hold broke 600ms release suppression and popped .confirmstep',
      ).toBeNull()
      expect(stillHoldingPen, 'OS palm-rejection touchcancel killed active pen hold').toBe(true)

      // 2a-3: Post-commit 900ms pen hold + fast 409 -> OS palm-rejection touchcancel while watchPointerRelease active
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 903, pointerType: 'pen', isPrimary: true, clientX: 150, clientY: 220,
      })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(trigger.disabled).toBe(false)
      dispatchTouchCancel(document.body, [], [{ identifier: 73, clientX: 10, clientY: 400 }])
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 903, pointerType: 'pen', isPrimary: true, clientX: 150, clientY: 220,
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'OS palm-rejection touchcancel tore down post-commit pen watchPointerRelease and popped .confirmstep',
      ).toBeNull()

      // Positive control: next frame deliberate bare click opens .confirmstep cleanly
      act(() => { vi.advanceTimersByTime(50) })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name (2b): secondary finger touchStart + touchEnd on trigger during active touch hold with activeTouchIdRef === null must not hijack primary touch hold',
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

      // Primary touch hold starts via pointerDown without a prior touchStart on trigger (activeTouchIdRef === null)
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 911, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(50) })

      // Second finger (id 99) briefly touches and lifts off the trigger while primary finger (911) stays down
      fireEvent.touchStart(trigger, {
        touches: [
          { identifier: 911, clientX: 150, clientY: 220 },
          { identifier: 99, clientX: 165, clientY: 220 },
        ] as unknown as TouchList,
        changedTouches: [{ identifier: 99, clientX: 165, clientY: 220 }] as unknown as TouchList,
      })
      act(() => { vi.advanceTimersByTime(50) })
      fireEvent.touchEnd(trigger, {
        touches: [{ identifier: 911, clientX: 150, clientY: 220 }] as unknown as TouchList,
        changedTouches: [{ identifier: 99, clientX: 165, clientY: 220 }] as unknown as TouchList,
      })
      const stillHoldingTouch = trigger.className.includes('holding')

      // Primary finger remains down until 600ms (>250ms), then lifts + trailing touch click
      act(() => { vi.advanceTimersByTime(500) })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 911, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'primary touch release at 600ms after secondary finger tap popped .confirmstep unasked',
      ).toBeNull()
      expect(stillHoldingTouch, 'secondary touchStart+touchEnd hijacked activeTouchIdRef and killed primary hold').toBe(true)
    },
  )

  it.each(PANELS)(
    '$name (2c): second finger touchStart before pointerDown must not overwrite pendingTouchIdRef and cause primary touchend at 100ms to be ignored and commit POST at 900ms',
    async ({ selector, endpoint, reason }) => {
      const posts: string[] = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        if (init?.method === 'POST') {
          posts.push(String(input))
          return jsonResponse(
            String(input).includes('/approve')
              ? { approval_id: 'ap-3840', state: 'approved', approved_by: SEAT_A.handle }
              : { notice_id: N1, state: 'rejected', held_rows_withdrawn: 0, rejected_by: SEAT_A.handle },
          )
        }
        return jsonResponse({ card_id: CARD, notices: [makeDraftNotice()] } satisfies CardNotices)
      })
      const { container } = render(
        <main className="console">
          <CaseRoom cardId={CARD} seat={SEAT_A} />
        </main>,
      )
      await waitFor(() => expect(container.querySelector('.casenote')).toBeTruthy())
      const { input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      // Primary finger (id 10) touches trigger -> second finger (id 11) lands on trigger BEFORE pointerDown
      fireEvent.touchStart(trigger, {
        touches: [{ identifier: 10, clientX: 150, clientY: 220 }] as unknown as TouchList,
        changedTouches: [{ identifier: 10, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      fireEvent.touchStart(trigger, {
        touches: [
          { identifier: 10, clientX: 150, clientY: 220 },
          { identifier: 11, clientX: 165, clientY: 220 },
        ] as unknown as TouchList,
        changedTouches: [{ identifier: 11, clientX: 165, clientY: 220 }] as unknown as TouchList,
      })
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 501, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      expect(trigger.className).toContain('holding')

      // Operator lifts PRIMARY finger (id 10) at 100ms while second finger (id 11) stays down -> MUST cancel hold!
      act(() => { vi.advanceTimersByTime(100) })
      fireEvent.touchEnd(trigger, {
        touches: [{ identifier: 11, clientX: 165, clientY: 220 }] as unknown as TouchList,
        changedTouches: [{ identifier: 10, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      const stillHoldingAfterPrimaryLift = trigger.className.includes('holding')

      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts, 'overwritten pendingTouchIdRef let cancelled hold commit POST 800ms after primary finger lifted').toEqual([])
      expect(stillHoldingAfterPrimaryLift, 'primary finger lift at 100ms was ignored because pendingTouchIdRef was overwritten by second finger').toBe(false)

      // Positive control: secondary finger (id 13) lifting at 100ms while primary finger (id 12) stays down commits 1 POST at 900ms
      fireEvent.touchStart(trigger, {
        touches: [{ identifier: 12, clientX: 150, clientY: 220 }] as unknown as TouchList,
        changedTouches: [{ identifier: 12, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      fireEvent.touchStart(trigger, {
        touches: [
          { identifier: 12, clientX: 150, clientY: 220 },
          { identifier: 13, clientX: 165, clientY: 220 },
        ] as unknown as TouchList,
        changedTouches: [{ identifier: 13, clientX: 165, clientY: 220 }] as unknown as TouchList,
      })
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 502, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      act(() => { vi.advanceTimersByTime(100) })
      fireEvent.touchEnd(trigger, {
        touches: [{ identifier: 12, clientX: 150, clientY: 220 }] as unknown as TouchList,
        changedTouches: [{ identifier: 13, clientX: 165, clientY: 220 }] as unknown as TouchList,
      })
      expect(trigger.className).toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS - 100)
        await flushMicrotasks()
      })
      expect(posts).toEqual([endpoint])
    },
  )
})
