// Independent adversarial attack witness for CaseRoom.tsx (PR 3834 Round 3, head 28ecd4d9).
//
// Targets a BLOCKING life-safety / issue 961 accidental confirmation-arming defect
// in ActCeremony's watchAbortedPointerRelease (CaseRoom.tsx:858-872) on BOTH
// SignPanel and RefusePanel:
//   Round 2 cured watchPostCommitPointer (CaseRoom.tsx:800-810) to arm the 450ms
//   COMPAT_CLICK_MS window whenever pointerup arrives while the trigger is
//   disabled/busy (or on touch), so a fast >= 17ms server refusal re-enabling
//   the button cannot let a trailing touch compatibility click pop .confirmstep
//   open unasked. Its twin watchAbortedPointerRelease (CaseRoom.tsx:858-872)
//   retained an early `if (isDisabled) { clearTransientClickSuppression(); return }`
//   bailout, even though ActCeremony explicitly hands off to
//   watchAbortedPointerRelease while the trigger is disabled in two supported
//   paths:
//     (1a) Two mounted CaseRoom views sharing useInFlight under SeatMemoryScope
//          (session.ts, ConsolePending.test.tsx): Copy 1 commits at 900ms,
//          setting sending=true on Copy 2; Copy 2's busy effect
//          (CaseRoom.tsx:1386-1388) calls abortActiveHold(true) ->
//          watchAbortedPointerRelease while Copy 2 is disabled. Lifting the
//          touch finger while disabled discards suppression, so a fast 25ms
//          409/422 refusal re-enabling Copy 2 lets the trailing touch
//          compatibility click pop Copy 2's .confirmstep open unasked.
//     (1b) Single-mount direct seat switch mid-hold or while watchPostCommitPointer
//          is active (CaseRoom.tsx:1344-1349): SEAT_A -> SEAT_B hands off to
//          watchAbortedPointerRelease while SEAT_B's empty draft disables the
//          trigger. Lifting the finger while disabled discards suppression, so
//          re-enabling within the touch compatibility click window lets the
//          trailing touch click pop .confirmstep open unasked on SignPanel
//          (arming Confirm: sign for the bound audience) or RefusePanel (arming
//          Confirm: refuse to end the notice permanently).
//
// Fictional data only. Deterministic fake timers and deferred promises.
// Zero colour literals, zero inline styles, zero raw setTimeout delays.
import { act, cleanup, fireEvent, render, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom, HOLD_MS } from './CaseRoom'
import type { CardNotice, CardNotices, Seat } from './CaseRoom'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const CARD = '11111111-2222-4333-8444-5555a555c384'
const N1 = 'aaaaaaaa-0000-4000-8000-0000a000c384'
const SEAT_A: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const SEAT_B: Seat = { handle: 'provost-chen', display_name: 'Provost Chen' }
const DIGEST_V1 = 'a'.repeat(64)

const DRAFT_WORDS = {
  source: 'notice_columns' as const,
  body: 'Advisory for Cadwell Commons: avoid the north stairwell until facilities clears the steam line. — Meridian Ridge College',
  refusal: null,
  instruction: 'Avoid the north stairwell until facilities clears the steam line.',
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
    words: DRAFT_WORDS,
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
    reason: 'Facilities confirmed Cadwell Commons steam line isolation',
  },
  {
    name: 'RefusePanel',
    selector: '.theact.refuseact',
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
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('FINDING 1 [BLOCKING · Life-safety / issue 961] — watchAbortedPointerRelease must preserve COMPAT_CLICK_MS suppression across disabled/busy pointerup', () => {
  it.each(PANELS)(
    '$name (shared useInFlight): busy-aborted touch hold lifted while disabled + fast 25ms 409 refusal must suppress trailing touch click while slow 600ms refusal expires cleanly',
    async ({ selector, reason }) => {
      const fastPending = deferred<Response>()
      const slowPending = deferred<Response>()
      let call = 0
      const posts: string[] = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (init?.method === 'POST') {
          call += 1
          posts.push(url)
          return call === 1 ? fastPending.promise : slowPending.promise
        }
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
      fireEvent.change(c1.input, { target: { value: reason } })
      await waitFor(() => expect(c2.trigger.disabled).toBe(false))

      vi.useFakeTimers()

      // 1a-1: Copy 1 commits at 900ms -> sending=true aborts Copy 2's active touch hold
      //       into watchAbortedPointerRelease while Copy 2 is disabled; finger lifts on
      //       Copy 2 while disabled; fast 25ms 409 re-enables Copy 2 -> trailing touch
      //       compatibility click MUST stay suppressed!
      fireEvent.pointerDown(c1.trigger, { button: 0, pointerId: 101, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(200) })
      fireEvent.pointerDown(c2.trigger, { button: 0, pointerId: 102, pointerType: 'touch', isPrimary: true })
      expect(c2.trigger.className).toContain('holding')

      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS - 200)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)
      expect(c2.trigger.disabled).toBe(true)
      expect(c2.trigger.className).not.toContain('holding')

      fireEvent.pointerUp(c2.trigger, { button: 0, pointerId: 102, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(25) })
      await act(async () => {
        fastPending.resolve(jsonResponse({ detail: 'notice changed concurrently after 25ms' }, 409))
        await flushMicrotasks()
      })
      expect(c2.trigger.disabled).toBe(false)

      fireEvent.click(c2.trigger)
      expect(
        c2.panel.querySelector('.confirmstep'),
        'trailing touch click after busy-aborted disabled pointerup + 25ms 409 popped .confirmstep unasked',
      ).toBeNull()

      // Subsequent deliberate bare click opens .confirmstep cleanly
      fireEvent.click(c2.trigger)
      const stepAfterFast = c2.panel.querySelector<HTMLElement>('.confirmstep')
      expect(stepAfterFast).toBeTruthy()
      fireEvent.keyDown(stepAfterFast!, { key: 'Escape' })
      expect(c2.panel.querySelector('.confirmstep')).toBeNull()

      // Clean up Copy 1's pointer release before control 1a-2
      fireEvent.pointerUp(c1.trigger, { button: 0, pointerId: 101, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(500) })

      // 1a-2: Control — slow 600ms refusal (> 450ms compat window) with no trailing click
      //       expires cleanly so immediate deliberate bare click opens on first press
      fireEvent.pointerDown(c1.trigger, { button: 0, pointerId: 103, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(200) })
      fireEvent.pointerDown(c2.trigger, { button: 0, pointerId: 104, pointerType: 'touch', isPrimary: true })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS - 200)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(2)
      expect(c2.trigger.disabled).toBe(true)

      fireEvent.pointerUp(c2.trigger, { button: 0, pointerId: 104, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(600) })
      await act(async () => {
        slowPending.resolve(jsonResponse({ detail: 'upstream slow refusal after 600ms' }, 500))
        await flushMicrotasks()
      })
      expect(c2.trigger.disabled).toBe(false)
      fireEvent.click(c2.trigger)
      expect(
        c2.panel.querySelector('.confirmstep'),
        'slow 600ms refusal left stale suppression swallowing deliberate bare click',
      ).toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name (single-mount seatEpoch handoff): seat switch mid-hold or post-commit handing off to watchAbortedPointerRelease while disabled must suppress trailing touch click while off-button release does not',
    async ({ selector, reason }) => {
      const pending = deferred<Response>()
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
        if (init?.method === 'POST') return pending.promise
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

      // 1b-1: Mid-hold direct switch SEAT_A -> SEAT_B (empty draft -> disabled) -> finger lifts
      //       on button while disabled -> rapid return/re-arm within 25ms -> trailing touch click
      //       MUST stay suppressed!
      fireEvent.pointerDown(seatA.trigger, { button: 0, pointerId: 201, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(400) })
      rerender(tree(SEAT_B))
      const seatB = panelParts(container, selector)
      expect(seatB.trigger.disabled).toBe(true)

      fireEvent.pointerUp(seatB.trigger, { button: 0, pointerId: 201, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(25) })
      fireEvent.change(seatB.input, { target: { value: 'Provost Chen reviewing after switch' } })
      expect(seatB.trigger.disabled).toBe(false)

      fireEvent.click(seatB.trigger)
      expect(
        seatB.panel.querySelector('.confirmstep'),
        'trailing touch click after disabled seat-switch pointerup popped .confirmstep unasked',
      ).toBeNull()

      // Next deliberate bare click opens .confirmstep cleanly
      fireEvent.click(seatB.trigger)
      const stepB = seatB.panel.querySelector<HTMLElement>('.confirmstep')
      expect(stepB).toBeTruthy()
      fireEvent.keyDown(stepB!, { key: 'Escape' })
      expect(seatB.panel.querySelector('.confirmstep')).toBeNull()

      // 1b-2: Post-commit watcher active on SEAT_B -> direct switch SEAT_B -> SEAT_A (empty draft,
      //       disabled) hands off watchPostCommitPointer -> watchAbortedPointerRelease -> finger lifts
      //       while disabled -> SEAT_A arms within 25ms -> trailing touch click MUST stay suppressed!
      fireEvent.pointerDown(seatB.trigger, { button: 0, pointerId: 202, pointerType: 'touch', isPrimary: true })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      rerender(tree(SEAT_A))
      const seatA2 = panelParts(container, selector)
      expect(seatA2.trigger.disabled).toBe(true)

      fireEvent.pointerUp(seatA2.trigger, { button: 0, pointerId: 202, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(25) })
      fireEvent.change(seatA2.input, { target: { value: reason } })
      expect(seatA2.trigger.disabled).toBe(false)

      fireEvent.click(seatA2.trigger)
      expect(
        seatA2.panel.querySelector('.confirmstep'),
        'trailing touch click after post-commit seat-switch handoff popped .confirmstep unasked',
      ).toBeNull()

      // 1b-3: Control — off-button window-targeted pointerup while disabled MUST NOT falsely arm suppression
      fireEvent.pointerDown(seatA2.trigger, { button: 0, pointerId: 203, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(400) })
      rerender(tree(SEAT_B))
      const seatB2 = panelParts(container, selector)
      expect(seatB2.trigger.disabled).toBe(true)

      act(() => {
        const ev = new Event('pointerup', { bubbles: true })
        Object.defineProperty(ev, 'pointerId', { value: 203 })
        Object.defineProperty(ev, 'pointerType', { value: 'touch' })
        window.dispatchEvent(ev)
      })
      fireEvent.change(seatB2.input, { target: { value: 'Provost Chen after off-button release' } })
      await act(async () => {
        pending.resolve(jsonResponse({ detail: 'refused' }, 409))
        await flushMicrotasks()
      })
      expect(seatB2.trigger.disabled).toBe(false)
      fireEvent.click(seatB2.trigger)
      expect(
        seatB2.panel.querySelector('.confirmstep'),
        'off-button window pointerup while disabled falsely armed click suppression',
      ).toBeTruthy()
    },
  )
})
