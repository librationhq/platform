/** Wave AM (Split B) — Witnesses for issue 961:
 *  Accessible two-separate-presses `.confirmstep` route on BOTH `SignPanel` and
 *  `RefusePanel` in `CaseRoom.tsx` with full hold/confirm safety (`R2-F2`–`R2-F5`,
 *  `ev.repeat`, `PROBE-6`/`SK-4`, synchronous single-flight lock,
 *  `SEAT_A -> SEAT_B` & ABA `A -> null -> A` / `A -> B -> A` seatEpoch
 *  isolation, multi-notice unique IDs, WCAG 2.2 AA).
 *
 *  Fictional data only. Zero colour literals, zero inline styles, zero raw
 *  `setTimeout` delays (`test_console_design.py`). */
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom, HOLD_MS } from './CaseRoom'
import type { CardNotice, CardNotices, Seat } from './CaseRoom'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'

const CARD = '11111111-2222-4333-8444-555555550961'
const N1 = 'aaaaaaaa-0000-4000-8000-000000000960'
const N2 = 'aaaaaaaa-0000-4000-8000-000000000961'
const SEAT_A: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const SEAT_B: Seat = { handle: 'provost-chen', display_name: 'Provost Chen' }

const WCAG_22_AA_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']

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
  for (let i = 0; i < 8; i += 1) {
    await Promise.resolve()
  }
}

function repeatedIds(root: HTMLElement): string[] {
  const counts = new Map<string, number>()
  for (const el of root.querySelectorAll('[id]')) {
    counts.set(el.id, (counts.get(el.id) || 0) + 1)
  }
  return [...counts.entries()].filter(([, n]) => n > 1).map(([id]) => id)
}

async function expectWcag22AaClean(root: HTMLElement) {
  const result = await axe.run(root, {
    runOnly: { type: 'tag', values: WCAG_22_AA_TAGS },
    resultTypes: ['violations'],
  })
  expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
}

type RecordedPost = { url: string; body: unknown }

function SeatHarness({ seat, children }: { seat: Seat | null; children: React.ReactNode }) {
  const store = useSeatMemory(seat ? seat.handle : null)
  return <Drafts.Provider value={store}>{children}</Drafts.Provider>
}

async function mountActs(
  notices: CardNotice[] = [makeDraftNotice()],
  postHandler: (url: string, parsed: unknown) => Promise<Response> | Response = (url) =>
    jsonResponse(
      url.includes('/approve')
        ? { approval_id: 'ap-873', state: 'approved', approved_by: SEAT_A.handle }
        : { notice_id: N1, state: 'rejected', held_rows_withdrawn: 0, rejected_by: SEAT_A.handle },
    ),
  seat: Seat | null = SEAT_A,
  withSeatMemory = false,
) {
  const posts: RecordedPost[] = []
  const payload: CardNotices = { card_id: CARD, notices }
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (init?.method === 'POST') {
      const parsed = init.body ? JSON.parse(String(init.body)) : null
      posts.push({ url, body: parsed })
      return postHandler(url, parsed)
    }
    return jsonResponse(payload)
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
  return { ...view, posts, tree }
}

type PanelKind = 'sign' | 'refuse'

const PANELS: Array<{
  kind: PanelKind
  name: string
  panelSelector: string
  endpoint: string
  confirmName: RegExp
  reason: string
}> = [
  {
    kind: 'sign',
    name: 'SignPanel',
    panelSelector: '.theact:not(.refuseact)',
    endpoint: `/api/console/notices/${N1}/approve`,
    confirmName: /Confirm: sign/,
    reason: 'Facilities confirmed Cadwell Commons steam line isolation',
  },
  {
    kind: 'refuse',
    name: 'RefusePanel',
    panelSelector: '.theact.refuseact',
    endpoint: `/api/console/notices/${N1}/reject`,
    confirmName: /Confirm: refuse/,
    reason: 'Draft cites the wrong stairwell for Cadwell Commons',
  },
]

function panelParts(container: HTMLElement, panelSelector: string) {
  const panel = container.querySelector<HTMLElement>(panelSelector)
  expect(panel, `missing panel ${panelSelector}`).toBeTruthy()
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

describe('issue 961: accessible .confirmstep route on BOTH SignPanel & RefusePanel', () => {
  it.each(PANELS)(
    '$name: Enter opens .confirmstep focused on group (never Confirm), Escape/Cancel restores focus to trigger, and keyboard-only flow submits exact POST & reason',
    async ({ panelSelector, endpoint, confirmName, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)

      // Disarmed trigger opens nothing
      expect(trigger.disabled).toBe(true)
      fireEvent.keyDown(trigger, { key: 'Enter' })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // Invisible/whitespace reason stays disarmed
      fireEvent.change(input, { target: { value: '   \u200b\u200d\ufeff  ' } })
      expect(trigger.disabled).toBe(true)
      fireEvent.keyDown(trigger, { key: 'Enter' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // Valid visible reason arms trigger
      fireEvent.change(input, { target: { value: reason } })
      expect(trigger.disabled).toBe(false)

      // Modified Enter and auto-repeat Enter open nothing
      fireEvent.keyDown(trigger, { key: 'Enter', repeat: true })
      for (const mod of [{ ctrlKey: true }, { altKey: true }, { metaKey: true }, { shiftKey: true }]) {
        fireEvent.keyDown(trigger, { key: 'Enter', ...mod })
      }
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // Press 1: unmodified Enter opens .confirmstep and focuses the group itself (NEVER Confirm!)
      trigger.focus()
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step = panel.querySelector<HTMLElement>('.confirmstep')
      expect(step).toBeTruthy()
      expect(step!.getAttribute('role')).toBe('group')
      expect(step!.getAttribute('tabindex')).toBe('-1')
      expect(document.activeElement).toBe(step)
      expect(posts).toEqual([])

      // Check aria-labelledby and aria-describedby wire cleanly to existing IDs
      const confirmBtn = within(step!).getByRole('button', { name: confirmName }) as HTMLButtonElement
      const cancelBtn = within(step!).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
      expect(confirmBtn.className).toContain('fill')
      expect(cancelBtn.className).toContain('quiet')
      expect(confirmBtn.disabled).toBe(false)
      expect(cancelBtn.disabled).toBe(false)
      expect(step!.getAttribute('aria-labelledby')).toBe(confirmBtn.id)
      const weightId = trigger.getAttribute('aria-describedby')!
      expect(step!.getAttribute('aria-describedby')).toBe(weightId)
      expect(confirmBtn.getAttribute('aria-describedby')).toBe(weightId)
      expect(container.querySelector(`#${weightId}`)).toBeTruthy()
      expect(document.activeElement).not.toBe(confirmBtn)

      // Pressing Enter again on the group container commits NOTHING
      fireEvent.keyDown(step!, { key: 'Enter' })
      expect(posts).toEqual([])

      // Escape dismisses .confirmstep and returns focus to trigger (not body)
      fireEvent.keyDown(step!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(document.activeElement).toBe(trigger)

      // Short click (< 250ms) opens .confirmstep; Cancel dismisses and returns focus to trigger
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 1 })
      fireEvent.pointerUp(trigger, { button: 0, pointerId: 1 })
      fireEvent.click(trigger)
      const step2 = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(step2).toBeTruthy()
      fireEvent.click(within(step2).getByRole('button', { name: 'Cancel' }))
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(document.activeElement).toBe(trigger)
      expect(posts).toEqual([])

      // Draft mutation closes .confirmstep; blank/whitespace reason disables Confirm/trigger
      fireEvent.keyDown(trigger, { key: 'Enter' })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      fireEvent.change(input, { target: { value: `${reason} (updated)` } })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      fireEvent.keyDown(trigger, { key: 'Enter' })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      fireEvent.change(input, { target: { value: '   ' } })
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(trigger.disabled).toBe(true)

      // Restore reason and complete keyboard-only two-press flow
      fireEvent.change(input, { target: { value: reason } })
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step3 = panel.querySelector<HTMLElement>('.confirmstep')!
      const confirm3 = within(step3).getByRole('button', { name: confirmName })
      confirm3.focus()
      fireEvent.click(confirm3)
      await waitFor(() => expect(posts).toHaveLength(1))
      expect(posts[0]).toEqual({ url: endpoint, body: { reason } })
      expect(JSON.stringify(posts[0].body)).not.toContain(SEAT_A.handle)
    },
  )

  it.each(PANELS)(
    '$name: synchronous inFlightRef prevents rapid double-click / Enter+Click double-POST, blocks mid-flight Escape/Cancel/blur, and restores focus on 409',
    async ({ panelSelector, confirmName, reason }) => {
      const pending = deferred<Response>()
      const { container, posts } = await mountActs([makeDraftNotice()], () => pending.promise)
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })

      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step = panel.querySelector<HTMLElement>('.confirmstep')!
      const confirmBtn = within(step).getByRole('button', { name: confirmName }) as HTMLButtonElement
      const cancelBtn = within(step).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

      // Rapid double-click + Enter synchronously in one turn -> EXACTLY 1 POST
      confirmBtn.focus()
      fireEvent.click(confirmBtn)
      fireEvent.click(confirmBtn)
      fireEvent.keyDown(confirmBtn, { key: 'Enter' })
      fireEvent.click(confirmBtn)
      expect(posts).toHaveLength(1)

      // Controls disarmed mid-flight; Escape / Cancel / blur MUST NOT dismiss .confirmstep
      expect(trigger.disabled).toBe(true)
      expect(confirmBtn.disabled).toBe(true)
      expect(cancelBtn.disabled).toBe(true)
      fireEvent.keyDown(step, { key: 'Escape' })
      fireEvent.click(cancelBtn)
      fireEvent.blur(step, { relatedTarget: null })
      fireEvent.blur(step, { relatedTarget: document.body })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      expect(posts).toHaveLength(1)

      // Resolve with 409 refusal -> closes .confirmstep, displays refusal, restores focus to trigger
      await act(async () => {
        pending.resolve(jsonResponse({ detail: 'notice state moved while reviewing' }, 409))
        await flushMicrotasks()
      })
      await waitFor(() => {
        expect(panel.querySelector('.confirmstep')).toBeNull()
        expect(panel.querySelector('.refused[role="status"]')?.textContent).toBe(
          'notice state moved while reviewing',
        )
      })
      expect(document.activeElement).toBe(trigger)
      expect(posts).toHaveLength(1)
    },
  )

  it.each(PANELS)(
    '$name: R2-F3 (watchPostCommitPointer) suppresses trailing click even >2000ms after 900ms commit, and clears cleanly on hidden visibilitychange / pagehide for immediate bare click',
    async ({ panelSelector, reason }) => {
      const pending = deferred<Response>()
      const { container, posts } = await mountActs([makeDraftNotice()], () => pending.promise)
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })

      vi.useFakeTimers()

      // 1. 900ms pointer hold commits; 409 refusal re-enables button while finger stays down 2000ms (>450ms)
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 21 })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)

      await act(async () => {
        pending.resolve(jsonResponse({ detail: 'refused while finger still down' }, 409))
        await flushMicrotasks()
      })
      expect(trigger.disabled).toBe(false)

      // Keep finger down for 2000ms (> 450ms!), then lift and fire trailing synthetic click -> MUST stay suppressed!
      act(() => { vi.advanceTimersByTime(2000) })
      fireEvent.pointerUp(trigger, { button: 0, pointerId: 21 })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // Subsequent deliberate bare click opens .confirmstep cleanly
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      fireEvent.keyDown(panel.querySelector('.confirmstep')!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 2. Post-commit watcher tears down cleanly on hidden visibilitychange -> returning allows immediate bare click
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 22 })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(2)

      Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
      Object.defineProperty(document, 'hidden', { value: true, configurable: true })
      act(() => { document.dispatchEvent(new Event('visibilitychange')) })
      Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
      Object.defineProperty(document, 'hidden', { value: false, configurable: true })
      act(() => { document.dispatchEvent(new Event('visibilitychange')) })

      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      fireEvent.keyDown(panel.querySelector('.confirmstep')!, { key: 'Escape' })

      // 3. Post-commit watcher tears down cleanly on pagehide -> immediate bare click opens .confirmstep
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 23 })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(3)
      act(() => { window.dispatchEvent(new Event('pagehide')) })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name: R2-F4 (watchAbortedPointerRelease), ev.repeat preservation, and PROBE-6/SK-4 Enter-mid-hold suppress trailing click even after 2000ms while fresh tap opens .confirmstep',
    async ({ panelSelector, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })

      let rect = makeRect(100, 200)
      vi.spyOn(trigger, 'getBoundingClientRect').mockImplementation(() => rect)

      vi.useFakeTimers()

      const aborts: Array<[string, () => void]> = [
        ['pointerMove > 4px', () => {
          rect = makeRect(100, 208)
          fireEvent.pointerMove(trigger, { pointerId: 31, clientX: 120, clientY: 215 })
        }],
        ['pointerLeave', () => { fireEvent.pointerLeave(trigger, { pointerId: 31 }) }],
        ['blur', () => { fireEvent.blur(trigger) }],
        ['scroll', () => { act(() => { window.dispatchEvent(new Event('scroll')) }) }],
        ['resize', () => { act(() => { window.dispatchEvent(new Event('resize')) }) }],
        ['contextMenu', () => { fireEvent.contextMenu(trigger) }],
      ]

      for (const [label, triggerAbort] of aborts) {
        rect = makeRect(100, 200)
        fireEvent.pointerDown(trigger, { button: 0, pointerId: 31, clientX: 120, clientY: 210 })
        expect(trigger.className, `holding before ${label}`).toContain('holding')
        act(() => { vi.advanceTimersByTime(100) })
        triggerAbort()
        expect(trigger.className, `stopped after ${label}`).not.toContain('holding')

        // Auto-repeat Enter/Space MUST NOT clear the aborted-pointer watcher or suppression
        const repEnter = new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true, repeat: true })
        const repSpace = new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true, repeat: true })
        act(() => {
          trigger.dispatchEvent(repEnter)
          trigger.dispatchEvent(repSpace)
        })
        expect(repEnter.defaultPrevented).toBe(true)
        expect(repSpace.defaultPrevented).toBe(true)
        expect(panel.querySelector('.confirmstep'), `repeat opened step after ${label}`).toBeNull()

        // Wait 2000ms (> 450ms!), then release finger + trailing synthetic click -> MUST be suppressed!
        act(() => { vi.advanceTimersByTime(2000) })
        fireEvent.pointerUp(trigger, { button: 0, pointerId: 31, clientX: 120, clientY: 210 })
        fireEvent.click(trigger)
        expect(panel.querySelector('.confirmstep'), `trailing click opened step after ${label}`).toBeNull()

        // Fresh short tap opens .confirmstep cleanly
        rect = makeRect(100, 200)
        fireEvent.pointerDown(trigger, { button: 0, pointerId: 32, clientX: 120, clientY: 210 })
        act(() => { vi.advanceTimersByTime(40) })
        fireEvent.pointerUp(trigger, { button: 0, pointerId: 32, clientX: 120, clientY: 210 })
        fireEvent.click(trigger)
        const opened = panel.querySelector<HTMLElement>('.confirmstep')
        expect(opened, `fresh tap failed after ${label}`).toBeTruthy()
        fireEvent.keyDown(opened!, { key: 'Escape' })
        expect(panel.querySelector('.confirmstep')).toBeNull()
      }

      // PROBE-6 / SK-4: Enter during active pointer hold cancels hold timer synchronously,
      // opens .confirmstep, AND arms watchAbortedPointerRelease so Enter -> Escape -> lift finger
      // does NOT re-open .confirmstep!
      rect = makeRect(100, 200)
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 41, clientX: 120, clientY: 210 })
      act(() => { vi.advanceTimersByTime(HOLD_MS - 1) })
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const probeStep = panel.querySelector<HTMLElement>('.confirmstep')
      expect(probeStep).toBeTruthy()
      await act(async () => { vi.advanceTimersByTime(200); await flushMicrotasks() })
      expect(posts).toEqual([])
      fireEvent.keyDown(probeStep!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // Lifting the still-held finger 1000ms later + trailing synthetic click MUST NOT re-open .confirmstep!
      act(() => { vi.advanceTimersByTime(1000) })
      fireEvent.pointerUp(trigger, { button: 0, pointerId: 41, clientX: 120, clientY: 210 })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // Non-primary pointer button never arms hold
      fireEvent.pointerDown(trigger, { button: 2, pointerId: 42 })
      expect(trigger.className).not.toContain('holding')
      await act(async () => { vi.advanceTimersByTime(HOLD_MS + 100); await flushMicrotasks() })
      expect(posts).toEqual([])

      // Aborted >= 250ms hold suppresses trailing click (never accidentally pops .confirmstep)
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 43, clientX: 120, clientY: 210 })
      act(() => { vi.advanceTimersByTime(300) })
      fireEvent.pointerUp(trigger, { button: 0, pointerId: 43, clientX: 120, clientY: 210 })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(posts).toEqual([])
    },
  )

  it.each(PANELS)(
    '$name: seatEpoch isolates direct SEAT_A -> SEAT_B, SEAT_A -> null -> SEAT_A, and ABA SEAT_A -> SEAT_B -> SEAT_A across confirmstep, active pointer hold, and stale in-flight settlements',
    async ({ panelSelector, confirmName, reason }) => {
      const stalePost = deferred<Response>()
      const { container, posts, rerender, tree } = await mountActs(
        [makeDraftNotice()],
        () => stalePost.promise,
        SEAT_A,
      )
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })

      // 1. Direct SEAT_A -> SEAT_B closes open .confirmstep even with identical reason
      fireEvent.keyDown(trigger, { key: 'Enter' })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      rerender(tree(SEAT_B))
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 2. Active pointer hold under SEAT_B cancelled on switch to SEAT_A AND trailing click suppressed
      vi.useFakeTimers()
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 51 })
      expect(trigger.className).toContain('holding')
      rerender(tree(SEAT_A))
      expect(trigger.className).not.toContain('holding')
      await act(async () => { vi.advanceTimersByTime(HOLD_MS + 100); await flushMicrotasks() })
      expect(posts).toEqual([])
      fireEvent.pointerUp(trigger, { button: 0, pointerId: 51 })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeNull()
      vi.useRealTimers()

      // 3. Stale in-flight POST from SEAT_A settling AFTER SEAT_A -> null -> SEAT_A (ABA!)
      //    must NEVER poison the new SEAT_A session with stale refusal or stale reload!
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step = panel.querySelector<HTMLElement>('.confirmstep')!
      fireEvent.click(within(step).getByRole('button', { name: confirmName }))
      expect(posts).toHaveLength(1)

      // Sign out -> sign back in as SEAT_A (new seatEpoch!)
      rerender(tree(null))
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(panel.querySelector('.unsigned')).toBeTruthy()
      rerender(tree(SEAT_A))
      const afterAba = panelParts(container, panelSelector)
      expect(afterAba.panel.querySelector('.confirmstep')).toBeNull()

      // Now the stale epoch-0 POST settles with a 409 error -> MUST be ignored!
      await act(async () => {
        stalePost.resolve(jsonResponse({ detail: 'stale seat A epoch-0 refusal' }, 409))
        await flushMicrotasks()
      })
      expect(afterAba.panel.querySelector('.refused')).toBeNull()
    },
  )

  it.each(PANELS)(
    '$name: R2-F2 (popstate / external blur) closes .confirmstep without hijacking focus, and real SeatMemoryScope ABA stale 200 OK never reloads or clears new seat',
    async ({ panelSelector, confirmName, reason }) => {
      const staleOk = deferred<Response>()
      const gets: string[] = []
      const payload: CardNotices = { card_id: CARD, notices: [makeDraftNotice()] }
      let postCount = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (init?.method === 'POST') {
          postCount += 1
          return staleOk.promise
        }
        gets.push(url)
        return jsonResponse(payload)
      })
      const tree = (s: Seat | null) => (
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
      const getsBefore = gets.length
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })

      // R2-F2: external blur closes .confirmstep without stealing focus back to trigger
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const stepBlur = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(stepBlur).toBeTruthy()
      act(() => { input.focus() })
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(document.activeElement).toBe(input)

      // R2-F2: popstate closes .confirmstep without stealing focus
      fireEvent.keyDown(trigger, { key: 'Enter' })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      act(() => { window.dispatchEvent(new PopStateEvent('popstate')) })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // Stale 200 OK settlement across SEAT_A -> SEAT_B with SeatMemoryScope:
      // SEAT_B is immediately armed with its own draft/confirmstep, and SEAT_A's
      // stale 200 OK never reloads CaseRoom or disturbs SEAT_B's draft/confirmstep!
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const stepSubmit = panel.querySelector<HTMLElement>('.confirmstep')!
      fireEvent.click(within(stepSubmit).getByRole('button', { name: confirmName }))
      expect(postCount).toBe(1)

      rerender(tree(SEAT_B))
      const seatB = panelParts(container, panelSelector)
      const freshReason = 'Fresh seat-B reason after direct seat switch'
      fireEvent.change(seatB.input, { target: { value: freshReason } })
      fireEvent.keyDown(seatB.trigger, { key: 'Enter' })
      expect(seatB.panel.querySelector('.confirmstep')).toBeTruthy()

      await act(async () => {
        staleOk.resolve(jsonResponse({ state: 'approved' }, 200))
        await flushMicrotasks()
      })
      // Zero spurious reload GETs, new seat's draft and open .confirmstep survive untouched
      expect(gets.length).toBe(getsBefore)
      expect(seatB.input.value).toBe(freshReason)
      expect(seatB.panel.querySelector('.confirmstep')).toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name: P0 click-during-hold cancels active 900ms hold timer synchronously so Escape/Cancel never fires an unintended POST',
    async ({ panelSelector, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      // 1. Pointer hold (without focusing button) -> concurrent click opens .confirmstep & cancels hold -> Escape
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 61 })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(100) })
      fireEvent.click(trigger)
      const step1 = panel.querySelector<HTMLElement>('.confirmstep')
      expect(step1).toBeTruthy()
      expect(trigger.className).not.toContain('holding')
      fireEvent.keyDown(step1!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()
      await act(async () => { vi.advanceTimersByTime(HOLD_MS + 200); await flushMicrotasks() })
      expect(posts).toEqual([])
      // Lifting the earlier pointer + trailing click is still suppressed
      fireEvent.pointerUp(trigger, { button: 0, pointerId: 61 })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 2. Pointer hold -> concurrent click -> Cancel button -> advance past 900ms -> 0 POSTs
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 62 })
      act(() => { vi.advanceTimersByTime(100) })
      fireEvent.click(trigger)
      const step2 = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(step2).toBeTruthy()
      fireEvent.click(within(step2).getByRole('button', { name: 'Cancel' }))
      expect(panel.querySelector('.confirmstep')).toBeNull()
      await act(async () => { vi.advanceTimersByTime(HOLD_MS + 200); await flushMicrotasks() })
      expect(posts).toEqual([])
      fireEvent.pointerUp(trigger, { button: 0, pointerId: 62 })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 3. Space keyboard hold -> concurrent click -> Escape -> advance past 900ms -> 0 POSTs
      fireEvent.keyDown(trigger, { key: ' ' })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(100) })
      fireEvent.click(trigger)
      const step3 = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(step3).toBeTruthy()
      expect(trigger.className).not.toContain('holding')
      fireEvent.keyDown(step3, { key: 'Escape' })
      await act(async () => { vi.advanceTimersByTime(HOLD_MS + 200); await flushMicrotasks() })
      expect(posts).toEqual([])
    },
  )

  it.each(PANELS)(
    '$name: P1 visibilitychange (visibilityState=hidden even with document.hidden=false) tears down aborted watcher, active hold, and confirmstep cleanly so bare click works on return',
    async ({ panelSelector, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      const hideAndReturn = () => {
        Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
        Object.defineProperty(document, 'hidden', { value: false, configurable: true })
        act(() => { document.dispatchEvent(new Event('visibilitychange')) })
        Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
        Object.defineProperty(document, 'hidden', { value: false, configurable: true })
        act(() => { document.dispatchEvent(new Event('visibilitychange')) })
      }

      // 2a: pointerDown -> pointerLeave -> visibilitychange hidden -> visible -> immediate bare click opens .confirmstep
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 71 })
      fireEvent.pointerLeave(trigger, { pointerId: 71 })
      hideAndReturn()
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep'), '2a bare click after pointerLeave+hide').toBeTruthy()
      fireEvent.keyDown(panel.querySelector('.confirmstep')!, { key: 'Escape' })

      // 2b: pointerDown -> visibilitychange hidden -> visible -> immediate bare click opens .confirmstep & 0 POSTs
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 72 })
      hideAndReturn()
      await act(async () => { vi.advanceTimersByTime(HOLD_MS + 100); await flushMicrotasks() })
      expect(posts).toEqual([])
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep'), '2b bare click after hold+hide').toBeTruthy()
      fireEvent.keyDown(panel.querySelector('.confirmstep')!, { key: 'Escape' })

      // 2c: pointerDown -> Enter (opens .confirmstep) -> visibilitychange hidden -> visible -> closed & bare click re-opens
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 73 })
      fireEvent.keyDown(trigger, { key: 'Enter' })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      hideAndReturn()
      expect(panel.querySelector('.confirmstep')).toBeNull()
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep'), '2c bare click after pointerDown+Enter+hide').toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name: P1 seatEpoch switch preserves active pointer watcher (post-commit 503 and post-pointerLeave) so releasing SEAT_A pointer never pops .confirmstep for SEAT_B',
    async ({ panelSelector, reason }) => {
      const { container, posts, rerender, tree } = await mountActs(
        [makeDraftNotice()],
        () => jsonResponse({ detail: 'upstream busy' }, 503),
        SEAT_A,
        true,
      )
      const { input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      // 3a: SEAT_A 900ms hold commits -> 503 -> pointer stays down -> switch to SEAT_B -> arm SEAT_B -> pointerUp + click
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 81 })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)

      rerender(tree(SEAT_B))
      const seatB = panelParts(container, panelSelector)
      fireEvent.change(seatB.input, { target: { value: 'Provost Chen independent reason' } })
      expect(seatB.trigger.disabled).toBe(false)

      act(() => { vi.advanceTimersByTime(1000) })
      fireEvent.pointerUp(seatB.trigger, { button: 0, pointerId: 81 })
      fireEvent.click(seatB.trigger)
      expect(seatB.panel.querySelector('.confirmstep'), '3a SEAT_B confirmstep popped from SEAT_A post-commit release').toBeNull()

      // 3b: SEAT_B pointerDown -> pointerLeave -> pointer stays down -> switch to SEAT_A -> arm SEAT_A -> pointerUp + click
      fireEvent.pointerDown(seatB.trigger, { button: 0, pointerId: 82 })
      fireEvent.pointerLeave(seatB.trigger, { pointerId: 82 })

      rerender(tree(SEAT_A))
      const seatA2 = panelParts(container, panelSelector)
      fireEvent.change(seatA2.input, { target: { value: 'Dean Rivera second reason' } })
      expect(seatA2.trigger.disabled).toBe(false)

      act(() => { vi.advanceTimersByTime(1000) })
      fireEvent.pointerUp(seatA2.trigger, { button: 0, pointerId: 82 })
      fireEvent.click(seatA2.trigger)
      expect(seatA2.panel.querySelector('.confirmstep'), '3b SEAT_A confirmstep popped from SEAT_B pointerLeave release').toBeNull()
    },
  )

  it.each(PANELS)(
    '$name: P1 pointerCancel/touchCancel leave no dangling watcher and transient click suppression is bounded (rAF, visibilitychange, pagehide, Escape) without swallowing next bare click',
    async ({ panelSelector, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      // 5a: mid-hold pointerCancel & touchCancel tear down immediately -> next bare click opens .confirmstep
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 91 })
      fireEvent.pointerCancel(trigger, { pointerId: 91 })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep'), 'bare click swallowed after pointerCancel').toBeTruthy()
      fireEvent.keyDown(panel.querySelector('.confirmstep')!, { key: 'Escape' })

      fireEvent.pointerDown(trigger, { button: 0, pointerId: 92 })
      fireEvent.touchCancel(trigger)
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep'), 'bare click swallowed after touchCancel').toBeTruthy()
      fireEvent.keyDown(panel.querySelector('.confirmstep')!, { key: 'Escape' })

      // 5b-1: >=250ms early pointerUp with no synthetic click -> next animation frame clears suppression -> bare click opens
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 93 })
      act(() => { vi.advanceTimersByTime(300) })
      fireEvent.pointerUp(trigger, { button: 0, pointerId: 93 })
      act(() => { vi.advanceTimersByTime(50) })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep'), 'bare click swallowed after rAF expiry').toBeTruthy()
      fireEvent.keyDown(panel.querySelector('.confirmstep')!, { key: 'Escape' })

      // 5b-2: >=250ms early pointerUp with no synthetic click -> visibilitychange hidden -> visible -> bare click opens
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 94 })
      act(() => { vi.advanceTimersByTime(300) })
      fireEvent.pointerUp(trigger, { button: 0, pointerId: 94 })
      Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
      Object.defineProperty(document, 'hidden', { value: false, configurable: true })
      act(() => { document.dispatchEvent(new Event('visibilitychange')) })
      Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
      act(() => { document.dispatchEvent(new Event('visibilitychange')) })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep'), 'bare click swallowed after early pointerUp+hide').toBeTruthy()
      fireEvent.keyDown(panel.querySelector('.confirmstep')!, { key: 'Escape' })

      // 5b-3: >=250ms early pointerUp with no synthetic click -> pagehide -> bare click opens
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 95 })
      act(() => { vi.advanceTimersByTime(300) })
      fireEvent.pointerUp(trigger, { button: 0, pointerId: 95 })
      act(() => { window.dispatchEvent(new Event('pagehide')) })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep'), 'bare click swallowed after early pointerUp+pagehide').toBeTruthy()
      fireEvent.keyDown(panel.querySelector('.confirmstep')!, { key: 'Escape' })

      // 5c (P2-13): pointerDown -> Enter (opens step) -> pointerUp (no click) -> Escape -> immediate bare click opens
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 96 })
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step5c = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(step5c).toBeTruthy()
      fireEvent.pointerUp(trigger, { button: 0, pointerId: 96 })
      fireEvent.keyDown(step5c, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep'), 'bare click swallowed after pointerDown+Enter+pointerUp+Escape').toBeTruthy()
      expect(posts).toEqual([])
    },
  )

  it('gives unique notice-scoped IDs across SignPanel and RefusePanel on multiple notices and passes axe-core WCAG 2.2 AA', async () => {
    const n1 = makeDraftNotice({ notice_id: N1 })
    const n2 = makeDraftNotice({ notice_id: N2 })
    const { container } = await mountActs([n1, n2])

    const articles = [...container.querySelectorAll<HTMLElement>('article.casenote')]
    expect(articles).toHaveLength(2)

    const seenStepIds = new Set<string>()
    const seenConfirmIds = new Set<string>()
    for (const art of articles) {
      for (const sel of ['.theact:not(.refuseact)', '.theact.refuseact']) {
        const { panel, input, trigger } = panelParts(art, sel)
        fireEvent.change(input, { target: { value: 'Multi-notice verified reason' } })
        fireEvent.keyDown(trigger, { key: 'Enter' })

        // Focus-scoped dismissal keeps only the newly opened .confirmstep open
        const openSteps = [...container.querySelectorAll<HTMLElement>('.confirmstep')]
        expect(openSteps).toHaveLength(1)
        const step = panel.querySelector<HTMLElement>('.confirmstep')!
        expect(step).toBeTruthy()
        const confirmBtn = step.querySelector<HTMLButtonElement>('button.fill')!
        expect(step.id).toBeTruthy()
        expect(confirmBtn.id).toBeTruthy()
        seenStepIds.add(step.id)
        seenConfirmIds.add(confirmBtn.id)
        expect(repeatedIds(container)).toEqual([])
        await expectWcag22AaClean(container)
      }
    }

    // Distinct confirm button IDs and distinct group IDs across all 4 panels (2 notices x 2 panels)
    expect(seenStepIds.size).toBe(4)
    expect(seenConfirmIds.size).toBe(4)
  })

  it.each(PANELS)(
    '$name: R2-F2 Option+Space (NBSP key with code Space) and legacy Spacebar keyup cancel Space hold before HOLD_MS with 0 POSTs (issue 961)',
    async ({ panelSelector, reason }) => {
      const { container, posts } = await mountActs()
      const { input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      // 1. Option+Space release on trigger button (macOS sends key='\u00a0', code='Space', altKey=true)
      fireEvent.keyDown(trigger, { key: ' ', code: 'Space' })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(HOLD_MS - 100) })
      fireEvent.keyUp(trigger, { key: '\u00a0', code: 'Space', altKey: true })
      expect(trigger.className).not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toEqual([])

      // 2. Legacy Spacebar keyup on trigger button
      fireEvent.keyDown(trigger, { key: ' ', code: 'Space' })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(HOLD_MS - 100) })
      fireEvent.keyUp(trigger, { key: 'Spacebar' })
      expect(trigger.className).not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toEqual([])

      // 3. Window-level capture keyup with Option+Space cancels active Space hold cleanly
      fireEvent.keyDown(trigger, { key: ' ', code: 'Space' })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(HOLD_MS - 100) })
      act(() => {
        window.dispatchEvent(new KeyboardEvent('keyup', { key: '\u00a0', code: 'Space', altKey: true }))
      })
      expect(trigger.className).not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toEqual([])
    },
  )

  it.each(PANELS)(
    '$name: R2-F3 capture-phase window touchcancel tears down aborted-hold and post-commit watchers with 0 leaked listeners so next click opens .confirmstep (issue 961)',
    async ({ panelSelector, reason }) => {
      const { container, posts } = await mountActs(
        [makeDraftNotice()],
        () => jsonResponse({ detail: 'refused for touchcancel watcher check' }, 409),
      )
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      const tracked = new Set(['pointerup', 'pointercancel', 'touchcancel', 'blur', 'pagehide'])
      const origAdd = window.addEventListener.bind(window)
      const origRemove = window.removeEventListener.bind(window)
      const active = new Map<string, Set<EventListenerOrEventListenerObject>>()
      const keyOf = (type: string, opts?: boolean | AddEventListenerOptions) => {
        const cap = typeof opts === 'boolean' ? opts : Boolean(opts && opts.capture)
        return `${type}:${cap}`
      }
      vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
        if (tracked.has(type) && listener) {
          const k = keyOf(type, options)
          let set = active.get(k)
          if (!set) {
            set = new Set()
            active.set(k, set)
          }
          set.add(listener)
        }
        return origAdd(type, listener as EventListenerOrEventListenerObject, options)
      })
      vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
        if (tracked.has(type) && listener) {
          const k = keyOf(type, options)
          const set = active.get(k)
          if (set) {
            set.delete(listener)
            if (set.size === 0) active.delete(k)
          }
        }
        return origRemove(type, listener as EventListenerOrEventListenerObject, options)
      })
      const leakedListeners = () => [...active.entries()].flatMap(([k, s]) => [...s].map(() => k))

      // 1. Aborted-hold watcher: pointerDown -> pointerLeave -> non-bubbling touchcancel on document.body
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 101 })
      fireEvent.pointerLeave(trigger, { pointerId: 101 })
      act(() => {
        document.body.dispatchEvent(new Event('touchcancel', { bubbles: false }))
      })
      expect(leakedListeners()).toEqual([])

      fireEvent.click(trigger)
      const stepAfterAbort = panel.querySelector<HTMLElement>('.confirmstep')
      expect(stepAfterAbort, 'next short click stuck suppressed after aborted-hold touchcancel').toBeTruthy()
      fireEvent.keyDown(stepAfterAbort!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 2. Post-commit watcher: 900ms hold commits (409 re-enables trigger) -> non-bubbling touchcancel on document.body
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 102 })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)
      expect(trigger.disabled).toBe(false)

      act(() => {
        document.body.dispatchEvent(new Event('touchcancel', { bubbles: false }))
      })
      expect(leakedListeners()).toEqual([])

      fireEvent.click(trigger)
      const stepAfterCommit = panel.querySelector<HTMLElement>('.confirmstep')
      expect(stepAfterCommit, 'next short click stuck suppressed after post-commit touchcancel').toBeTruthy()
      fireEvent.keyDown(stepAfterCommit!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()
    },
  )

  it.each(PANELS)(
    '$name: R2-F4 hidden-tab guard blocks openStep on click/Enter and blocks confirmAct POST while closing .confirmstep cleanly (issue 961)',
    async ({ panelSelector, confirmName, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })

      // 1. Hidden tab (hidden=true, visibilityState='hidden'): click & Enter must NOT mount .confirmstep
      Object.defineProperty(document, 'hidden', { value: true, configurable: true })
      Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeNull()
      fireEvent.keyDown(trigger, { key: 'Enter' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // Also when only visibilityState='hidden' with hidden=false
      Object.defineProperty(document, 'hidden', { value: false, configurable: true })
      Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeNull()
      fireEvent.keyDown(trigger, { key: 'Enter' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 2. Open .confirmstep while visible, then hide tab without visibilitychange -> Confirm click MUST NOT POST and closes cleanly
      Object.defineProperty(document, 'hidden', { value: false, configurable: true })
      Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(step).toBeTruthy()
      const confirmBtn = within(step).getByRole('button', { name: confirmName })

      Object.defineProperty(document, 'hidden', { value: true, configurable: true })
      Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
      await act(async () => {
        fireEvent.click(confirmBtn)
        await flushMicrotasks()
      })
      expect(posts).toEqual([])
      expect(panel.querySelector('.confirmstep')).toBeNull()
    },
  )

  it.each(PANELS)(
    '$name: R3-F1 pointerup during in-flight POST arms transient click suppression so fast 422/500 refusal re-enabling trigger never lets trailing click pop .confirmstep (issue 961)',
    async ({ panelSelector, reason }) => {
      const pendingFirst = deferred<Response>()
      const pendingSecond = deferred<Response>()
      let call = 0
      const { container, posts } = await mountActs([makeDraftNotice()], () => {
        call += 1
        return call === 1 ? pendingFirst.promise : pendingSecond.promise
      })
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      // 1. Hold 900ms commits -> button is disabled in-flight -> finger lifts while in-flight
      //    -> fast 422 refusal re-enables trigger -> trailing compatibility click MUST stay suppressed!
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 111, pointerType: 'touch', isPrimary: true })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)
      expect(trigger.disabled).toBe(true)

      fireEvent.pointerUp(trigger, { button: 0, pointerId: 111, pointerType: 'touch', isPrimary: true })

      await act(async () => {
        pendingFirst.resolve(jsonResponse({ detail: 'reason did not pass server check' }, 422))
        await flushMicrotasks()
      })
      expect(trigger.disabled).toBe(false)

      // Trailing touch compatibility click arrives right after refusal -> must NOT pop .confirmstep
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep'), 'trailing click after in-flight pointerUp + 422 popped .confirmstep').toBeNull()

      // Next deliberate click opens .confirmstep cleanly
      fireEvent.click(trigger)
      const stepAfter422 = panel.querySelector<HTMLElement>('.confirmstep')
      expect(stepAfter422, 'subsequent deliberate click after 422 failed to open .confirmstep').toBeTruthy()
      fireEvent.keyDown(stepAfter422!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 2. Same sequence with fast 500 server failure + no trailing click -> rAF expiry restores bare click
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 112, pointerType: 'touch', isPrimary: true })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(2)
      expect(trigger.disabled).toBe(true)

      fireEvent.pointerUp(trigger, { button: 0, pointerId: 112, pointerType: 'touch', isPrimary: true })

      await act(async () => {
        pendingSecond.resolve(jsonResponse({ detail: 'upstream store unavailable' }, 500))
        await flushMicrotasks()
      })
      expect(trigger.disabled).toBe(false)

      // Trailing click suppressed on 500 as well
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep'), 'trailing click after in-flight pointerUp + 500 popped .confirmstep').toBeNull()

      // Advancing past rAF frame leaves subsequent bare click working cleanly
      act(() => { vi.advanceTimersByTime(50) })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name: proactive ceremony parity — stray document.body pointercancel/touchcancel never dismisses keyboard-opened .confirmstep, contextmenu dismisses without stealing focus, non-Node blur relatedTarget never throws, and modified/repeat Enter/NumpadEnter/Space/Spacebar chords call preventDefault symmetrically on trigger and Confirm',
    async ({ panelSelector, confirmName, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })

      // 1. Keyboard-opened .confirmstep survives stray pointercancel/touchcancel on document.body
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(step).toBeTruthy()
      expect(document.activeElement).toBe(step)

      act(() => {
        const pc = new Event('pointercancel', { bubbles: true })
        Object.defineProperty(pc, 'pointerId', { value: 901 })
        document.body.dispatchEvent(pc)
        document.body.dispatchEvent(new Event('touchcancel', { bubbles: false }))
      })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()

      // 2. Modified & repeated Enter/NumpadEnter/Space/Spacebar on Confirm call preventDefault on both keydown and keyup
      const confirmBtn = within(step).getByRole('button', { name: confirmName })
      const keys = [
        { key: 'Enter', code: 'Enter' },
        { key: 'Enter', code: 'NumpadEnter' },
        { key: ' ', code: 'Space' },
        { key: 'Spacebar', code: 'Space' },
      ]
      const chords = [
        { shiftKey: true },
        { ctrlKey: true },
        { altKey: true },
        { metaKey: true },
        { repeat: true },
      ]
      for (const k of keys) {
        for (const chord of chords) {
          const kd = new KeyboardEvent('keydown', { bubbles: true, cancelable: true, ...k, ...chord })
          const ku = new KeyboardEvent('keyup', { bubbles: true, cancelable: true, ...k, ...chord })
          act(() => {
            confirmBtn.dispatchEvent(kd)
            confirmBtn.dispatchEvent(ku)
          })
          expect(kd.defaultPrevented, `Confirm keydown not prevented for ${k.code}/${JSON.stringify(chord)}`).toBe(true)
          expect(ku.defaultPrevented, `Confirm keyup not prevented for ${k.code}/${JSON.stringify(chord)}`).toBe(true)
        }
        // Plain unmodified non-repeat Enter/Space on Confirm stays unblocked for native activation
        const plainKd = new KeyboardEvent('keydown', { bubbles: true, cancelable: true, ...k })
        const plainKu = new KeyboardEvent('keyup', { bubbles: true, cancelable: true, ...k })
        act(() => {
          confirmBtn.dispatchEvent(plainKd)
          confirmBtn.dispatchEvent(plainKu)
        })
        expect(plainKd.defaultPrevented, `plain Confirm keydown prevented for ${k.code}`).toBe(false)
        expect(plainKu.defaultPrevented, `plain Confirm keyup prevented for ${k.code}`).toBe(false)
      }

      // 3. pointerDown(Confirm) -> blur(relatedTarget: null) -> contextmenu dismisses cleanly without hijacking focus to trigger
      fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 902, isPrimary: true })
      act(() => { step.blur() })
      fireEvent.blur(step, { relatedTarget: null })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      fireEvent.contextMenu(confirmBtn)
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(document.activeElement).not.toBe(trigger)

      // 4. Non-Node blur relatedTarget on .confirmstep closes cleanly without throwing
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step2 = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(step2).toBeTruthy()
      act(() => {
        const blurEv = new FocusEvent('focusout', { bubbles: true })
        Object.defineProperty(blurEv, 'relatedTarget', { value: window })
        step2.dispatchEvent(blurEv)
      })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 5. Trigger holdBtn.onKeyDown / onKeyUp call preventDefault symmetrically for all modified & repeated chords
      for (const k of keys) {
        for (const chord of chords) {
          const kd = new KeyboardEvent('keydown', { bubbles: true, cancelable: true, ...k, ...chord })
          const ku = new KeyboardEvent('keyup', { bubbles: true, cancelable: true, ...k, ...chord })
          act(() => {
            trigger.dispatchEvent(kd)
            trigger.dispatchEvent(ku)
          })
          expect(kd.defaultPrevented, `trigger keydown not prevented for ${k.code}/${JSON.stringify(chord)}`).toBe(true)
          expect(ku.defaultPrevented, `trigger keyup not prevented for ${k.code}/${JSON.stringify(chord)}`).toBe(true)
        }
      }
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(posts).toEqual([])
    },
  )

  it.each(PANELS)(
    '$name: direct SEAT_A -> SEAT_B switch preserves active COMPAT_CLICK_MS window after SEAT_A pointerup (<= 450ms stays suppressed; > 450ms positive control opens .confirmstep)',
    async ({ panelSelector, reason }) => {
      const pendingFirst = deferred<Response>()
      const pendingSecond = deferred<Response>()
      let call = 0
      const { container, posts, rerender, tree } = await mountActs(
        [makeDraftNotice()],
        () => {
          call += 1
          return call === 1 ? pendingFirst.promise : pendingSecond.promise
        },
        SEAT_A,
        true,
      )
      const seatA = panelParts(container, panelSelector)
      fireEvent.change(seatA.input, { target: { value: reason } })
      expect(seatA.trigger.disabled).toBe(false)

      vi.useFakeTimers()

      // 1. SEAT_A commits via 900ms touch hold -> watchPointerRelease active ->
      //    SEAT_A lifts finger (pointerup at t=0, arming 450ms COMPAT_CLICK_MS) ->
      //    direct single-mount SEAT_A -> SEAT_B switch at t=+10ms ->
      //    SEAT_A's delayed touch compatibility click at t=+50ms (<= 450ms)
      //    MUST NOT pop SEAT_B's .confirmstep open unasked!
      fireEvent.pointerDown(seatA.trigger, { button: 0, pointerId: 121, pointerType: 'touch', isPrimary: true })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)
      expect(seatA.trigger.disabled).toBe(true)

      fireEvent.pointerUp(seatA.trigger, { button: 0, pointerId: 121, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(10) })

      rerender(tree(SEAT_B))
      const seatB = panelParts(container, panelSelector)
      fireEvent.change(seatB.input, { target: { value: 'Provost Chen independent reason' } })
      expect(seatB.trigger.disabled).toBe(false)

      act(() => { vi.advanceTimersByTime(40) })
      fireEvent.click(seatB.trigger)
      expect(
        seatB.panel.querySelector('.confirmstep'),
        'delayed SEAT_A touch compat click (+50ms <= 450ms) popped SEAT_B .confirmstep after seatEpoch switch',
      ).toBeNull()

      // 2. Positive control (> 450ms): settle SEAT_A's first in-flight POST,
      //    then SEAT_A commits and lifts finger at t=0 -> direct SEAT_A -> SEAT_B
      //    switch at t=+10ms -> no trailing click arrives before 450ms expires ->
      //    SEAT_B's deliberate click at t=+510ms (> 450ms) opens .confirmstep
      //    cleanly on the first press.
      await act(async () => {
        pendingFirst.resolve(jsonResponse({ detail: 'upstream busy' }, 503))
        await flushMicrotasks()
      })
      rerender(tree(SEAT_A))
      const seatA2 = panelParts(container, panelSelector)
      fireEvent.change(seatA2.input, { target: { value: `${reason} (second cycle)` } })
      expect(seatA2.trigger.disabled).toBe(false)

      fireEvent.pointerDown(seatA2.trigger, { button: 0, pointerId: 122, pointerType: 'touch', isPrimary: true })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(2)

      fireEvent.pointerUp(seatA2.trigger, { button: 0, pointerId: 122, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(10) })

      rerender(tree(SEAT_B))
      const seatB2 = panelParts(container, panelSelector)
      fireEvent.change(seatB2.input, { target: { value: 'Provost Chen deliberate reason after window' } })
      expect(seatB2.trigger.disabled).toBe(false)

      act(() => { vi.advanceTimersByTime(500) })
      fireEvent.click(seatB2.trigger)
      const stepAfterExpiry = seatB2.panel.querySelector<HTMLElement>('.confirmstep')
      expect(
        stepAfterExpiry,
        'deliberate SEAT_B click (> 450ms after SEAT_A pointerup) failed to open .confirmstep',
      ).toBeTruthy()
      fireEvent.keyDown(stepAfterExpiry!, { key: 'Escape' })
      expect(seatB2.panel.querySelector('.confirmstep')).toBeNull()
    },
  )

  it.each(PANELS)(
    '$name: Class A disabled-trigger pointerup retargeted to parent container at in-button coordinates preserves COMPAT_CLICK_MS, while far drag-off to (10, 10) on document.body clears suppression cleanly',
    async ({ panelSelector, reason }) => {
      const pendingFirst = deferred<Response>()
      const pendingSecond = deferred<Response>()
      let call = 0
      const { container, posts } = await mountActs([makeDraftNotice()], () => {
        call += 1
        return call === 1 ? pendingFirst.promise : pendingSecond.promise
      })
      const { panel, input, trigger } = panelParts(container, panelSelector)
      const actrow = panel.querySelector<HTMLElement>('.actrow')!
      expect(actrow.contains(trigger)).toBe(true)
      fireEvent.change(input, { target: { value: reason } })
      vi.spyOn(trigger, 'getBoundingClientRect').mockImplementation(() => makeRect(100, 200, 180, 44))
      vi.useFakeTimers()

      // 1. Hold 900ms commits -> trigger disabled in-flight -> real browser retargets
      //    pointerup at in-button coordinates (150, 220) onto parent .actrow ->
      //    fast 422 refusal re-enables trigger within 450ms -> trailing compat click
      //    MUST stay suppressed and never pop .confirmstep unasked!
      fireEvent.pointerDown(trigger, {
        button: 0,
        pointerId: 201,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)
      expect(trigger.disabled).toBe(true)

      fireEvent.pointerUp(actrow, {
        button: 0,
        pointerId: 201,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })

      act(() => { vi.advanceTimersByTime(50) })
      await act(async () => {
        pendingFirst.resolve(jsonResponse({ detail: 'reason did not pass server check' }, 422))
        await flushMicrotasks()
      })
      expect(trigger.disabled).toBe(false)

      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'retargeted disabled-button pointerup on parent dropped COMPAT_CLICK_MS and popped .confirmstep',
      ).toBeNull()

      // Subsequent deliberate click opens .confirmstep cleanly
      fireEvent.click(trigger)
      const deliberateStep = panel.querySelector<HTMLElement>('.confirmstep')
      expect(deliberateStep).toBeTruthy()
      fireEvent.keyDown(deliberateStep!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 2. Positive control: dragging far off to (10, 10) on document.body while disabled
      //    MUST clear suppression cleanly so the next deliberate click opens immediately.
      fireEvent.pointerDown(trigger, {
        button: 0,
        pointerId: 202,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(2)
      expect(trigger.disabled).toBe(true)

      fireEvent.pointerUp(document.body, {
        button: 0,
        pointerId: 202,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 10,
        clientY: 10,
      })

      await act(async () => {
        pendingSecond.resolve(jsonResponse({ detail: 'reason did not pass server check' }, 422))
        await flushMicrotasks()
      })
      expect(trigger.disabled).toBe(false)

      fireEvent.click(trigger)
      const stepAfterDragOff = panel.querySelector<HTMLElement>('.confirmstep')
      expect(
        stepAfterDragOff,
        'far drag-off pointerup at (10, 10) on document.body left suppression armed',
      ).toBeTruthy()
      fireEvent.keyDown(stepAfterDragOff!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()
    },
  )

  it.each(PANELS)(
    '$name: Class B dual-mount peer hold sharing useInFlight closes Mount #1 pre-flight .confirmstep immediately (never left re-armed after settlement), while own Confirm submission keeps .confirmstep locked until settlement',
    async ({ panelSelector, confirmName, reason }) => {
      const pendingPeer = deferred<Response>()
      const pendingOwn = deferred<Response>()
      let call = 0
      const posts: string[] = []
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
        const url = String(input)
        if (init?.method === 'POST') {
          call += 1
          posts.push(url)
          return call === 1 ? pendingPeer.promise : pendingOwn.promise
        }
        return jsonResponse({ card_id: CARD, notices: [makeDraftNotice()] } satisfies CardNotices)
      })

      const { container } = render(
        <SeatMemoryScope>
          <SeatHarness seat={SEAT_A}>
            <main className="console">
              <div data-testid="mount1"><CaseRoom cardId={CARD} seat={SEAT_A} /></div>
              <div data-testid="mount2"><CaseRoom cardId={CARD} seat={SEAT_A} /></div>
            </main>
          </SeatHarness>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(container.querySelectorAll('.casenote')).toHaveLength(2))
      const m1 = panelParts(container.querySelector('[data-testid="mount1"]')!, panelSelector)
      const m2 = panelParts(container.querySelector('[data-testid="mount2"]')!, panelSelector)

      fireEvent.change(m1.input, { target: { value: reason } })
      await waitFor(() => expect(m2.trigger.disabled).toBe(false))

      vi.useFakeTimers()

      // 1. Mount #1 opens pre-flight .confirmstep; peer Mount #2 completes a 900ms Space
      //    hold sharing useInFlight (busy=true on Mount #1 while !inFlightRef.current) ->
      //    Mount #1's pre-flight .confirmstep MUST close immediately and stay closed after settlement!
      fireEvent.keyDown(m1.trigger, { key: 'Enter' })
      expect(m1.panel.querySelector('.confirmstep')).toBeTruthy()

      fireEvent.keyDown(m2.trigger, { key: ' ', code: 'Space' })
      expect(m2.trigger.className).toContain('holding')
      expect(m1.panel.querySelector('.confirmstep')).toBeTruthy()

      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)
      expect(m1.trigger.disabled).toBe(true)
      expect(
        m1.panel.querySelector('.confirmstep'),
        'Mount #1 pre-flight .confirmstep stayed open when peer Mount #2 set shared useInFlight busy',
      ).toBeNull()

      await act(async () => {
        pendingPeer.resolve(jsonResponse({ detail: 'notice changed during peer hold' }, 409))
        await flushMicrotasks()
      })
      expect(m1.trigger.disabled).toBe(false)
      expect(
        m1.panel.querySelector('.confirmstep'),
        'Mount #1 pre-flight .confirmstep remained re-armed after peer settlement',
      ).toBeNull()

      // 2. Positive control: Mount #1's OWN Confirm submission (inFlightRef.current === true)
      //    keeps .confirmstep locked against Escape/Cancel/outside/blur/contextmenu/popstate/pagehide
      //    until settlement.
      fireEvent.keyDown(m1.trigger, { key: 'Enter' })
      const ownStep = m1.panel.querySelector<HTMLElement>('.confirmstep')!
      expect(ownStep).toBeTruthy()
      const confirmBtn = within(ownStep).getByRole('button', { name: confirmName }) as HTMLButtonElement
      const cancelBtn = within(ownStep).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

      fireEvent.click(confirmBtn)
      expect(posts).toHaveLength(2)
      expect(confirmBtn.disabled).toBe(true)
      expect(cancelBtn.disabled).toBe(true)

      fireEvent.keyDown(ownStep, { key: 'Escape' })
      fireEvent.click(cancelBtn)
      fireEvent.pointerDown(document.body, { button: 0, pointerId: 205, isPrimary: true })
      fireEvent.blur(ownStep, { relatedTarget: document.body })
      fireEvent.contextMenu(ownStep)
      act(() => {
        window.dispatchEvent(new PopStateEvent('popstate'))
        window.dispatchEvent(new Event('pagehide'))
      })
      expect(
        m1.panel.querySelector('.confirmstep'),
        'own in-flight Confirm .confirmstep was dismissed before settlement',
      ).toBeTruthy()

      await act(async () => {
        pendingOwn.resolve(jsonResponse({ detail: 'own submission conflict' }, 409))
        await flushMicrotasks()
      })
      expect(m1.panel.querySelector('.confirmstep')).toBeNull()
    },
  )

  it.each(PANELS)(
    '$name: R2 pre-attack F1 — readPoint never drops (0, 0) coordinates so (120, 210) -> (0, 0) and (0, 0) -> (100, 100) drags enforce SHIFT_TOLERANCE_PX (> 4px)',
    async ({ panelSelector, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.spyOn(trigger, 'getBoundingClientRect').mockImplementation(() => makeRect(0, 0, 200, 240))
      vi.useFakeTimers()

      // 1a: (120, 210) -> (0, 0) coalesced drag under 250ms MUST suppress trailing click
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 401, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      act(() => { vi.advanceTimersByTime(80) })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 401, pointerType: 'touch', isPrimary: true, clientX: 0, clientY: 0,
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        '(120, 210) -> (0, 0) drag bypassed SHIFT_TOLERANCE_PX and popped .confirmstep',
      ).toBeNull()

      // 1b: (0, 0) -> (100, 100) pointerMove MUST abort hold immediately with 0 POSTs and suppress trailing click
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 402, pointerType: 'touch', isPrimary: true, clientX: 0, clientY: 0,
      })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(80) })
      fireEvent.pointerMove(trigger, {
        pointerId: 402, pointerType: 'touch', isPrimary: true, clientX: 100, clientY: 100,
      })
      expect(trigger.className, '(0, 0) -> (100, 100) pointerMove failed to abort hold').not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toEqual([])
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 402, pointerType: 'touch', isPrimary: true, clientX: 100, clientY: 100,
      })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 1c: (0, 0) -> (100, 100) coalesced drag on pointerUp under 250ms MUST suppress trailing click
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 403, pointerType: 'touch', isPrimary: true, clientX: 0, clientY: 0,
      })
      act(() => { vi.advanceTimersByTime(80) })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 403, pointerType: 'touch', isPrimary: true, clientX: 100, clientY: 100,
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        '(0, 0) -> (100, 100) coalesced drag bypassed SHIFT_TOLERANCE_PX and popped .confirmstep',
      ).toBeNull()

      // Positive control: stationary short tap at (0, 0) -> (2, 2) (<= 4px, < 250ms) opens .confirmstep
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 404, pointerType: 'touch', isPrimary: true, clientX: 0, clientY: 0,
      })
      act(() => { vi.advanceTimersByTime(40) })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 404, pointerType: 'touch', isPrimary: true, clientX: 2, clientY: 2,
      })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name: R2 pre-attack F2 — secondary touchcancel never tears down watchPointerRelease (post-commit, aborted, or seatEpoch-preserved) or COMPAT_CLICK_MS suppression, while primary/synthetic touchcancel still clears watcher cleanly',
    async ({ panelSelector, reason }) => {
      const { container, posts, rerender, tree } = await mountActs(
        [makeDraftNotice()],
        () => jsonResponse({ detail: 'refused for secondary touchcancel check' }, 409),
        SEAT_A,
        true,
      )
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      const dispatchTouchCancel = (
        target: EventTarget,
        touches: Array<{ identifier: number }>,
        changedTouches: Array<{ identifier: number }>,
      ) => {
        const ev = new Event('touchcancel', { bubbles: true, cancelable: false })
        Object.defineProperty(ev, 'touches', { value: touches })
        Object.defineProperty(ev, 'changedTouches', { value: changedTouches })
        act(() => { target.dispatchEvent(ev) })
      }

      // 2a: Post-commit watchPointerRelease ignores secondary finger touchcancel while primary finger stays down
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 411, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      fireEvent.touchStart(trigger, {
        touches: [{ identifier: 11, clientX: 120, clientY: 210 }] as unknown as TouchList,
        changedTouches: [{ identifier: 11, clientX: 120, clientY: 210 }] as unknown as TouchList,
      })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)
      expect(trigger.disabled).toBe(false)

      dispatchTouchCancel(document.body, [{ identifier: 11 }], [{ identifier: 91 }])
      act(() => { vi.advanceTimersByTime(1000) })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 411, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'secondary touchcancel tore down post-commit watchPointerRelease and popped .confirmstep',
      ).toBeNull()

      // 2b: Aborted-hold watchPointerRelease preserved across seatEpoch switch ignores secondary touchcancel
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 412, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      fireEvent.touchStart(trigger, {
        touches: [{ identifier: 12, clientX: 120, clientY: 210 }] as unknown as TouchList,
        changedTouches: [{ identifier: 12, clientX: 120, clientY: 210 }] as unknown as TouchList,
      })
      fireEvent.pointerLeave(trigger, { pointerId: 412 })

      rerender(tree(SEAT_B))
      const seatB = panelParts(container, panelSelector)
      fireEvent.change(seatB.input, { target: { value: 'Provost Chen independent reason' } })
      expect(seatB.trigger.disabled).toBe(false)

      dispatchTouchCancel(document.body, [{ identifier: 12 }], [{ identifier: 92 }])
      act(() => { vi.advanceTimersByTime(1000) })
      fireEvent.pointerUp(seatB.trigger, {
        button: 0, pointerId: 412, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      fireEvent.click(seatB.trigger)
      expect(
        seatB.panel.querySelector('.confirmstep'),
        'secondary touchcancel after seatEpoch switch tore down aborted watchPointerRelease',
      ).toBeNull()

      // 2c: armTransientClickSuppression (COMPAT_CLICK_MS) ignores stray touchcancel during 450ms window
      fireEvent.pointerDown(seatB.trigger, {
        button: 0, pointerId: 413, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      act(() => { vi.advanceTimersByTime(300) })
      fireEvent.pointerUp(seatB.trigger, {
        button: 0, pointerId: 413, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      act(() => { vi.advanceTimersByTime(20) })
      dispatchTouchCancel(document.body, [], [{ identifier: 93 }])
      act(() => { vi.advanceTimersByTime(30) })
      fireEvent.click(seatB.trigger)
      expect(
        seatB.panel.querySelector('.confirmstep'),
        'stray touchcancel cleared COMPAT_CLICK_MS suppression and popped .confirmstep',
      ).toBeNull()

      // Positive control: after COMPAT_CLICK_MS (> 450ms), deliberate click opens .confirmstep
      act(() => { vi.advanceTimersByTime(500) })
      fireEvent.click(seatB.trigger)
      const opened = seatB.panel.querySelector<HTMLElement>('.confirmstep')
      expect(opened).toBeTruthy()
      fireEvent.keyDown(opened!, { key: 'Escape' })
      expect(seatB.panel.querySelector('.confirmstep')).toBeNull()

      // Positive control: primary finger touchcancel (while bezel thumb stays down) clears watcher cleanly
      fireEvent.pointerDown(seatB.trigger, {
        button: 0, pointerId: 414, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      fireEvent.touchStart(seatB.trigger, {
        touches: [{ identifier: 0, clientX: 5, clientY: 500 }, { identifier: 14, clientX: 120, clientY: 210 }] as unknown as TouchList,
        changedTouches: [{ identifier: 14, clientX: 120, clientY: 210 }] as unknown as TouchList,
      })
      fireEvent.pointerLeave(seatB.trigger, { pointerId: 414 })
      dispatchTouchCancel(document.body, [{ identifier: 0 }], [{ identifier: 14 }])
      fireEvent.click(seatB.trigger)
      expect(seatB.panel.querySelector('.confirmstep')).toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name: R2 pre-attack F3 — onTouchStart tracks changedTouches[0] with bezel thumb resting (touches.length === 2) and when touchstart precedes pointerdown so primary touchend/touchmove cancel cleanly with 0 POSTs',
    async ({ panelSelector, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.spyOn(trigger, 'getBoundingClientRect').mockImplementation(() => makeRect(0, 0, 200, 240))
      vi.useFakeTimers()

      // 3a: Bezel thumb (id 0) already resting -> pointerDown (pointerId 501) -> touchStart (touches.length === 2, changedTouches=[7])
      //     Primary finger (7) lifts at 100ms while bezel thumb (0) stays down -> hold MUST stop with 0 POSTs!
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 501, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      fireEvent.touchStart(trigger, {
        touches: [
          { identifier: 0, clientX: 5, clientY: 500 },
          { identifier: 7, clientX: 120, clientY: 210 },
        ] as unknown as TouchList,
        changedTouches: [{ identifier: 7, clientX: 120, clientY: 210 }] as unknown as TouchList,
      })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(100) })
      fireEvent.touchEnd(trigger, {
        touches: [{ identifier: 0, clientX: 5, clientY: 500 }] as unknown as TouchList,
        changedTouches: [{ identifier: 7, clientX: 120, clientY: 210 }] as unknown as TouchList,
      })
      expect(trigger.className, 'primary touchend with bezel thumb resting failed to cancel hold').not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toEqual([])

      // 3b: Bezel thumb resting -> primary finger (8) moves > 4px -> hold MUST abort with 0 POSTs!
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 502, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      fireEvent.touchStart(trigger, {
        touches: [
          { identifier: 0, clientX: 5, clientY: 500 },
          { identifier: 8, clientX: 120, clientY: 210 },
        ] as unknown as TouchList,
        changedTouches: [{ identifier: 8, clientX: 120, clientY: 210 }] as unknown as TouchList,
      })
      act(() => { vi.advanceTimersByTime(100) })
      fireEvent.touchMove(trigger, {
        touches: [
          { identifier: 0, clientX: 5, clientY: 500 },
          { identifier: 8, clientX: 165, clientY: 210 },
        ] as unknown as TouchList,
        changedTouches: [{ identifier: 8, clientX: 165, clientY: 210 }] as unknown as TouchList,
      })
      expect(trigger.className, 'primary touchmove > 4px with bezel thumb resting failed to abort hold').not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toEqual([])
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 502, pointerType: 'touch', isPrimary: true, clientX: 165, clientY: 210,
      })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 3c: touchStart BEFORE pointerDown with bezel thumb resting -> primary touchend cancels cleanly with 0 POSTs
      fireEvent.touchStart(trigger, {
        touches: [
          { identifier: 0, clientX: 5, clientY: 500 },
          { identifier: 9, clientX: 120, clientY: 210 },
        ] as unknown as TouchList,
        changedTouches: [{ identifier: 9, clientX: 120, clientY: 210 }] as unknown as TouchList,
      })
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 503, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(100) })
      fireEvent.touchEnd(trigger, {
        touches: [{ identifier: 0, clientX: 5, clientY: 500 }] as unknown as TouchList,
        changedTouches: [{ identifier: 9, clientX: 120, clientY: 210 }] as unknown as TouchList,
      })
      expect(trigger.className, 'touchstart-before-pointerdown primary touchend failed to cancel hold').not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toEqual([])

      // 3d: Positive control — touchStart before pointerDown with bezel thumb resting:
      //     bezel thumb lifting preserves primary hold, then primary lift at 300ms suppresses trailing click!
      fireEvent.touchStart(trigger, {
        touches: [
          { identifier: 0, clientX: 5, clientY: 500 },
          { identifier: 10, clientX: 120, clientY: 210 },
        ] as unknown as TouchList,
        changedTouches: [{ identifier: 10, clientX: 120, clientY: 210 }] as unknown as TouchList,
      })
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 504, pointerType: 'touch', isPrimary: true, clientX: 120, clientY: 210,
      })
      act(() => { vi.advanceTimersByTime(100) })
      fireEvent.touchEnd(trigger, {
        touches: [{ identifier: 10, clientX: 120, clientY: 210 }] as unknown as TouchList,
        changedTouches: [{ identifier: 0, clientX: 5, clientY: 500 }] as unknown as TouchList,
      })
      expect(trigger.className, 'bezel thumb lift killed primary hold').toContain('holding')
      act(() => { vi.advanceTimersByTime(200) })
      fireEvent.touchEnd(trigger, {
        touches: [] as unknown as TouchList,
        changedTouches: [{ identifier: 10, clientX: 120, clientY: 210 }] as unknown as TouchList,
      })
      expect(trigger.className).not.toContain('holding')
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeNull()
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toEqual([])
    },
  )

  it.each(PANELS)(
    '$name: R2 pre-attack F4 — macOS Option+Space NBSP (\\u00a0) keyup without code cancels Space hold on trigger and window with 0 POSTs',
    async ({ panelSelector, confirmName, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      // 4a: Trigger keyup with key='\u00a0' and no code cancels active Space hold
      fireEvent.keyDown(trigger, { key: ' ', code: 'Space' })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(HOLD_MS - 100) })
      fireEvent.keyUp(trigger, { key: '\u00a0', altKey: true })
      expect(trigger.className, 'Option+Space NBSP keyup (no code) on trigger failed to cancel hold').not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toEqual([])

      // 4b: Window capture keyup with key='\u00a0' and no code cancels active Space hold
      fireEvent.keyDown(trigger, { key: ' ', code: 'Space' })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(HOLD_MS - 100) })
      act(() => {
        window.dispatchEvent(new KeyboardEvent('keyup', { key: '\u00a0', altKey: true }))
      })
      expect(trigger.className, 'Option+Space NBSP keyup (no code) on window failed to cancel hold').not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toEqual([])

      // 4c: Modified Option+Space NBSP (no code) calls preventDefault symmetrically on trigger and Confirm
      const trigKd = new KeyboardEvent('keydown', { key: '\u00a0', altKey: true, bubbles: true, cancelable: true })
      const trigKu = new KeyboardEvent('keyup', { key: '\u00a0', altKey: true, bubbles: true, cancelable: true })
      act(() => {
        trigger.dispatchEvent(trigKd)
        trigger.dispatchEvent(trigKu)
      })
      expect(trigKd.defaultPrevented).toBe(true)
      expect(trigKu.defaultPrevented).toBe(true)

      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step = panel.querySelector<HTMLElement>('.confirmstep')!
      const confirmBtn = within(step).getByRole('button', { name: confirmName })
      const confKd = new KeyboardEvent('keydown', { key: '\u00a0', altKey: true, bubbles: true, cancelable: true })
      const confKu = new KeyboardEvent('keyup', { key: '\u00a0', altKey: true, bubbles: true, cancelable: true })
      act(() => {
        confirmBtn.dispatchEvent(confKd)
        confirmBtn.dispatchEvent(confKu)
      })
      expect(confKd.defaultPrevented).toBe(true)
      expect(confKu.defaultPrevented).toBe(true)
      expect(posts).toEqual([])
    },
  )

  it.each(PANELS)(
    '$name: R2 W3C implicit touch capture F2a — dragging off .confirmstep to (10, 10) with ev.target still inside .confirmstep closes .confirmstep across Safari blur, while releasing inside rect commits cleanly',
    async ({ panelSelector, endpoint, confirmName, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })

      // 1. Open .confirmstep, mock non-empty rect (100..320, 260..332), press Confirm,
      //    Safari blurs (relatedTarget: null), drag finger far off to (10, 10) under W3C
      //    implicit touch capture (ev.target === confirmBtn!) -> .confirmstep MUST close!
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(step).toBeTruthy()
      vi.spyOn(step, 'getBoundingClientRect').mockImplementation(() => makeRect(100, 260, 220, 72))
      const confirmBtn = within(step).getByRole('button', { name: confirmName })

      fireEvent.pointerDown(confirmBtn, {
        button: 0, pointerId: 601, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 290,
      })
      fireEvent.blur(step, { relatedTarget: null })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()

      fireEvent.pointerUp(confirmBtn, {
        button: 0, pointerId: 601, pointerType: 'touch', isPrimary: true, clientX: 10, clientY: 10,
      })
      await act(async () => { await flushMicrotasks() })
      expect(
        panel.querySelector('.confirmstep'),
        'implicit touch capture drag-off to (10, 10) left .confirmstep stranded open',
      ).toBeNull()
      expect(posts).toEqual([])

      // 2. Also verify drag-off to viewport origin (0, 0) closes .confirmstep cleanly
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const stepOrigin = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(stepOrigin).toBeTruthy()
      vi.spyOn(stepOrigin, 'getBoundingClientRect').mockImplementation(() => makeRect(100, 260, 220, 72))
      const confirmOrigin = within(stepOrigin).getByRole('button', { name: confirmName })

      fireEvent.pointerDown(confirmOrigin, {
        button: 0, pointerId: 602, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 290,
      })
      fireEvent.blur(stepOrigin, { relatedTarget: null })
      fireEvent.pointerUp(confirmOrigin, {
        button: 0, pointerId: 602, pointerType: 'touch', isPrimary: true, clientX: 0, clientY: 0,
      })
      await act(async () => { await flushMicrotasks() })
      expect(
        panel.querySelector('.confirmstep'),
        'implicit touch capture drag-off to (0, 0) left .confirmstep stranded open',
      ).toBeNull()
      expect(posts).toEqual([])

      // 3. Positive control: releasing inside .confirmstep rect (150, 290) preserves
      //    .confirmstep across Safari blur so trailing click commits exact POST
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const stepOk = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(stepOk).toBeTruthy()
      vi.spyOn(stepOk, 'getBoundingClientRect').mockImplementation(() => makeRect(100, 260, 220, 72))
      const confirmOk = within(stepOk).getByRole('button', { name: confirmName })

      fireEvent.pointerDown(confirmOk, {
        button: 0, pointerId: 603, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 290,
      })
      fireEvent.blur(stepOk, { relatedTarget: null })
      fireEvent.pointerUp(confirmOk, {
        button: 0, pointerId: 603, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 290,
      })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      fireEvent.click(confirmOk)
      await waitFor(() => expect(posts).toHaveLength(1))
      expect(posts[0]).toEqual({ url: endpoint, body: { reason } })
    },
  )

  it.each(PANELS)(
    '$name: R2 W3C implicit touch capture F2b — dragging off holdBtn to (10, 10) with ev.target === trigger never arms 450ms COMPAT_CLICK_MS so bare assistive click opens .confirmstep immediately, while on-button release still suppresses trailing compat click',
    async ({ panelSelector, reason }) => {
      const { container, posts } = await mountActs(
        [makeDraftNotice()],
        () => jsonResponse({ detail: 'refused for implicit touch capture check' }, 409),
      )
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.spyOn(trigger, 'getBoundingClientRect').mockImplementation(() => makeRect(100, 200, 160, 40))
      vi.useFakeTimers()

      // 1. Post-commit watchPointerRelease: 900ms touch hold commits -> 409 re-enables button ->
      //    finger drags far off to (10, 10) and lifts with ev.target === trigger (W3C implicit capture) ->
      //    NO 450ms COMPAT_CLICK_MS lockout -> immediate bare assistive click opens .confirmstep!
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 611, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)
      expect(trigger.disabled).toBe(false)

      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 611, pointerType: 'touch', isPrimary: true, clientX: 10, clientY: 10,
      })
      fireEvent.click(trigger)
      const stepAfterPostCommitDragOff = panel.querySelector<HTMLElement>('.confirmstep')
      expect(
        stepAfterPostCommitDragOff,
        'post-commit implicit touch capture drag-off to (10, 10) falsely armed COMPAT_CLICK_MS and swallowed bare assistive click',
      ).toBeTruthy()
      fireEvent.keyDown(stepAfterPostCommitDragOff!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 2. Aborted-hold watchPointerRelease: mid-hold pointerLeave -> finger drags off to (10, 10)
      //    and lifts with ev.target === trigger -> immediate bare assistive click opens .confirmstep!
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 612, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      fireEvent.pointerLeave(trigger, { pointerId: 612, pointerType: 'touch', isPrimary: true })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 612, pointerType: 'touch', isPrimary: true, clientX: 10, clientY: 10,
      })
      fireEvent.click(trigger)
      const stepAfterAbortDragOff = panel.querySelector<HTMLElement>('.confirmstep')
      expect(
        stepAfterAbortDragOff,
        'aborted-hold implicit touch capture drag-off to (10, 10) falsely armed COMPAT_CLICK_MS and swallowed bare assistive click',
      ).toBeTruthy()
      fireEvent.keyDown(stepAfterAbortDragOff!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 3. Active-hold onWindowPointerUp: 300ms hold dragged far off to (10, 10) with
      //    ev.target === trigger -> immediate bare assistive click opens .confirmstep!
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 613, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      act(() => { vi.advanceTimersByTime(300) })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 613, pointerType: 'touch', isPrimary: true, clientX: 10, clientY: 10,
      })
      fireEvent.click(trigger)
      const stepAfterActiveDragOff = panel.querySelector<HTMLElement>('.confirmstep')
      expect(
        stepAfterActiveDragOff,
        'active-hold implicit touch capture drag-off to (10, 10) falsely armed COMPAT_CLICK_MS and swallowed bare assistive click',
      ).toBeTruthy()
      fireEvent.keyDown(stepAfterActiveDragOff!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 3b. Active-hold onTouchEnd: 300ms hold dragged far off to (10, 10) with
      //     ev.target === trigger -> immediate bare assistive click opens .confirmstep!
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 615, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      fireEvent.touchStart(trigger, {
        touches: [{ identifier: 615, clientX: 150, clientY: 220 }] as unknown as TouchList,
        changedTouches: [{ identifier: 615, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      act(() => { vi.advanceTimersByTime(300) })
      fireEvent.touchEnd(trigger, {
        touches: [] as unknown as TouchList,
        changedTouches: [{ identifier: 615, clientX: 10, clientY: 10 }] as unknown as TouchList,
      })
      fireEvent.click(trigger)
      const stepAfterTouchEndDragOff = panel.querySelector<HTMLElement>('.confirmstep')
      expect(
        stepAfterTouchEndDragOff,
        'active-hold touchEnd drag-off to (10, 10) falsely armed COMPAT_CLICK_MS and swallowed bare assistive click',
      ).toBeTruthy()
      fireEvent.keyDown(stepAfterTouchEndDragOff!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 4. Positive control: releasing INSIDE holdBtn rect (150, 220) after 300ms hold
      //    MUST still arm COMPAT_CLICK_MS so trailing touch compat click never pops .confirmstep,
      //    and after >450ms a deliberate click opens .confirmstep cleanly!
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 614, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      act(() => { vi.advanceTimersByTime(300) })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 614, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      act(() => { vi.advanceTimersByTime(50) })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'on-button release inside rect failed to suppress trailing touch compat click',
      ).toBeNull()

      act(() => { vi.advanceTimersByTime(450) })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'deliberate click after COMPAT_CLICK_MS expiry failed to open .confirmstep',
      ).toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name: R3 proactive hardening — watchPointerRelease symmetric abandonment (popstate/pagehide/visibilitychange/window blur ignoring Node blur), Enter/click mid-hold layout-shift handoff, intra-step confirmSpaceDown clear on blur, Space hold vs stray touchcancel, and finite (0, 0) readPoint',
    async ({ panelSelector, confirmName, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })

      let rect = makeRect(100, 200, 180, 44)
      vi.spyOn(trigger, 'getBoundingClientRect').mockImplementation(() => rect)
      vi.useFakeTimers()

      const tracked = new Set(['pointerup', 'pointercancel', 'touchend', 'touchcancel', 'contextmenu', 'blur', 'pagehide', 'popstate'])
      const origAdd = window.addEventListener.bind(window)
      const origRemove = window.removeEventListener.bind(window)
      const active = new Map<string, Set<EventListenerOrEventListenerObject>>()
      const keyOf = (type: string, opts?: boolean | AddEventListenerOptions) => {
        const cap = typeof opts === 'boolean' ? opts : Boolean(opts && opts.capture)
        return `${type}:${cap}`
      }
      vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
        if (tracked.has(type) && listener) {
          const k = keyOf(type, options)
          let set = active.get(k)
          if (!set) {
            set = new Set()
            active.set(k, set)
          }
          set.add(listener)
        }
        return origAdd(type, listener as EventListenerOrEventListenerObject, options)
      })
      vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
        if (tracked.has(type) && listener) {
          const k = keyOf(type, options)
          const set = active.get(k)
          if (set) {
            set.delete(listener)
            if (set.size === 0) active.delete(k)
          }
        }
        return origRemove(type, listener as EventListenerOrEventListenerObject, options)
      })
      const leakedListeners = () => [...active.entries()].flatMap(([k, s]) => [...s].map(() => k))

      // 1. watchPointerRelease ignores bubbling Node blur, tears down cleanly on popstate/pagehide/window blur with 0 leaks
      const abandonEvents: Array<[string, () => void]> = [
        ['popstate', () => { act(() => { window.dispatchEvent(new PopStateEvent('popstate')) }) }],
        ['pagehide', () => { act(() => { window.dispatchEvent(new Event('pagehide')) }) }],
        ['window blur', () => { act(() => { window.dispatchEvent(new FocusEvent('blur')) }) }],
        ['visibilitychange hidden', () => {
          Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
          Object.defineProperty(document, 'hidden', { value: false, configurable: true })
          act(() => { document.dispatchEvent(new Event('visibilitychange')) })
          Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
          Object.defineProperty(document, 'hidden', { value: false, configurable: true })
          act(() => { document.dispatchEvent(new Event('visibilitychange')) })
        }],
      ]
      let pid = 710
      for (const [label, fireAbandon] of abandonEvents) {
        pid += 1
        fireEvent.pointerDown(trigger, {
          button: 0, pointerId: pid, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
        })
        fireEvent.pointerLeave(trigger, { pointerId: pid, pointerType: 'touch', isPrimary: true })
        // Bubbling Node blur MUST NOT tear down watchPointerRelease
        act(() => { input.dispatchEvent(new FocusEvent('blur', { bubbles: true })) })
        expect(leakedListeners().length, `Node blur prematurely tore down watcher before ${label}`).toBeGreaterThan(0)
        fireAbandon()
        expect(leakedListeners(), `leaked listeners after ${label}`).toEqual([])
        fireEvent.click(trigger)
        const opened = panel.querySelector<HTMLElement>('.confirmstep')
        expect(opened, `bare click stayed suppressed after ${label}`).toBeTruthy()
        fireEvent.keyDown(opened!, { key: 'Escape' })
        expect(panel.querySelector('.confirmstep')).toBeNull()
      }

      // 2. Enter during live touch hold hands off startRect + pointerType into watchPointerRelease across >4px shift
      rect = makeRect(100, 200, 180, 44)
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 721, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const stepFromEnter = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(stepFromEnter).toBeTruthy()
      fireEvent.keyDown(stepFromEnter, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()
      rect = makeRect(100, 280, 180, 44)
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 721, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'Enter mid-hold handoff lost startRect across layout shift and popped .confirmstep unasked',
      ).toBeNull()
      act(() => { vi.advanceTimersByTime(450) })

      // 3. Intra-step blur on .confirmstep clears confirmSpaceDownRef BEFORE early return
      fireEvent.keyDown(trigger, { key: 'Enter' })
      const stepForSpace = panel.querySelector<HTMLElement>('.confirmstep')!
      const confirmBtn = within(stepForSpace).getByRole('button', { name: confirmName })
      const cancelBtn = within(stepForSpace).getByRole('button', { name: 'Cancel' })
      act(() => { confirmBtn.focus() })
      const spaceDown = new KeyboardEvent('keydown', { key: ' ', code: 'Space', bubbles: true, cancelable: true })
      act(() => { confirmBtn.dispatchEvent(spaceDown) })
      expect(spaceDown.defaultPrevented).toBe(false)
      // Move focus intra-step to Cancel (relatedTarget is inside .confirmstep -> early return path)
      fireEvent.blur(confirmBtn, { relatedTarget: cancelBtn })
      expect(panel.querySelector('.confirmstep')).toBeTruthy()
      // Returning to Confirm and releasing stray Space keyup must call preventDefault
      act(() => { confirmBtn.focus() })
      const straySpaceUp = new KeyboardEvent('keyup', { key: ' ', code: 'Space', bubbles: true, cancelable: true })
      act(() => { confirmBtn.dispatchEvent(straySpaceUp) })
      expect(straySpaceUp.defaultPrevented, 'intra-step blur failed to clear confirmSpaceDownRef').toBe(true)
      fireEvent.keyDown(stepForSpace, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 4. Stray OS touchcancel during active Space keyboard hold must NOT cancel keyboard hold
      fireEvent.keyDown(trigger, { key: ' ', code: 'Space' })
      expect(trigger.className).toContain('holding')
      act(() => {
        const tc = new Event('touchcancel', { bubbles: true })
        Object.defineProperty(tc, 'touches', { value: [] })
        Object.defineProperty(tc, 'changedTouches', { value: [{ identifier: 88 }] })
        document.body.dispatchEvent(tc)
      })
      expect(trigger.className, 'stray touchcancel killed active Space keyboard hold').toContain('holding')
      fireEvent.keyUp(trigger, { key: ' ', code: 'Space' })
      expect(trigger.className).not.toContain('holding')
      expect(posts).toEqual([])

      // 5. readPoint accepts finite (0, 0) so >4px drag from (0, 0) to (10, 0) under 250ms suppresses trailing click
      rect = makeRect(0, 0, 180, 44)
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 722, pointerType: 'touch', isPrimary: true, clientX: 0, clientY: 0,
      })
      act(() => { vi.advanceTimersByTime(80) })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 722, pointerType: 'touch', isPrimary: true, clientX: 10, clientY: 0,
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'finite (0, 0) startPoint was dropped so 10px drag under 250ms popped .confirmstep unasked',
      ).toBeNull()
    },
  )

  it.each(PANELS)(
    '$name: R3 pre-attack Finding A — touchcancel and touchend with 0 touches remaining cancel hold even when pointerId !== Touch.identifier and activeTouchIdRef is null',
    async ({ panelSelector, reason }) => {
      const { container, posts } = await mountActs()
      const { input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.spyOn(trigger, 'getBoundingClientRect').mockImplementation(() => makeRect(100, 200, 180, 44))
      vi.useFakeTimers()

      // A1: W3C pointerDown (pointerId: 2) -> late touchStart (>16ms, Touch.identifier: 0) leaves activeTouchIdRef === null ->
      //     touchCancel(touches: [], changedTouches: [{ identifier: 0 }]) MUST cancel hold with 0 POSTs
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      act(() => { vi.advanceTimersByTime(20) })
      fireEvent.touchStart(trigger, {
        touches: [{ identifier: 0, clientX: 150, clientY: 220 }] as unknown as TouchList,
        changedTouches: [{ identifier: 0, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(80) })
      fireEvent.touchCancel(trigger, {
        touches: [] as unknown as TouchList,
        changedTouches: [{ identifier: 0, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      expect(trigger.className, 'touchcancel(touches: []) with pointerId !== Touch.identifier left hold running').not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts, 'uncancelled hold after touchcancel(touches: []) committed POST').toEqual([])

      // A2: Same distinct-namespace late touchStart -> touchEnd(touches: [], changedTouches: [{ identifier: 0 }]) MUST cancel hold with 0 POSTs
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      act(() => { vi.advanceTimersByTime(20) })
      fireEvent.touchStart(trigger, {
        touches: [{ identifier: 0, clientX: 150, clientY: 220 }] as unknown as TouchList,
        changedTouches: [{ identifier: 0, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      act(() => { vi.advanceTimersByTime(80) })
      fireEvent.touchEnd(trigger, {
        touches: [] as unknown as TouchList,
        changedTouches: [{ identifier: 0, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      expect(trigger.className, 'touchend(touches: []) with pointerId !== Touch.identifier left hold running').not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts, 'uncancelled hold after touchend(touches: []) committed POST').toEqual([])

      // A3: Positive control — active mouse hold still ignores palm-rejection touchcancel(touches: [])
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 4, pointerType: 'mouse', isPrimary: true, clientX: 150, clientY: 220,
      })
      expect(trigger.className).toContain('holding')
      fireEvent.touchCancel(trigger, {
        touches: [] as unknown as TouchList,
        changedTouches: [{ identifier: 0, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      expect(trigger.className, 'mouse hold was killed by palm-rejection touchcancel').toContain('holding')
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 4, pointerType: 'mouse', isPrimary: true, clientX: 150, clientY: 220,
      })
      expect(posts).toEqual([])
    },
  )

  it.each(PANELS)(
    '$name: R3 pre-attack Finding B — fast (<=16ms) close (<=4px) secondary finger touchStart must not hijack activeTouchIdRef when pointerId !== Touch.identifier',
    async ({ panelSelector, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.spyOn(trigger, 'getBoundingClientRect').mockImplementation(() => makeRect(100, 200, 180, 44))
      vi.useFakeTimers()

      // Primary finger (pointerId: 2, Touch.identifier: 0) starts hold at (150, 220) without prior touchStart
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(5) })

      // Secondary finger (Touch.identifier: 1) lands within <=16ms and <=4px at (152, 220)
      fireEvent.touchStart(trigger, {
        touches: [
          { identifier: 0, clientX: 150, clientY: 220 },
          { identifier: 1, clientX: 152, clientY: 220 },
        ] as unknown as TouchList,
        changedTouches: [{ identifier: 1, clientX: 152, clientY: 220 }] as unknown as TouchList,
      })
      act(() => { vi.advanceTimersByTime(45) })

      // Secondary finger (1) lifts while primary finger (0) stays down -> primary hold MUST stay active
      fireEvent.touchEnd(trigger, {
        touches: [{ identifier: 0, clientX: 150, clientY: 220 }] as unknown as TouchList,
        changedTouches: [{ identifier: 1, clientX: 152, clientY: 220 }] as unknown as TouchList,
      })
      expect(
        trigger.className,
        'fast close secondary finger hijacked activeTouchIdRef and killed primary hold on lift',
      ).toContain('holding')

      // Primary finger remains down until 600ms then lifts -> suppresses trailing compat click, 0 POSTs
      act(() => { vi.advanceTimersByTime(550) })
      fireEvent.pointerUp(trigger, {
        button: 0, pointerId: 2, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      fireEvent.click(trigger)
      expect(panel.querySelector('.confirmstep')).toBeNull()
      expect(posts).toEqual([])
    },
  )

  it.each(PANELS)(
    '$name: R3 pre-attack Finding C — stale or multi-touch pendingTouchIdRef never poisons a subsequent W3C-order touch hold into committing POST after finger lift',
    async ({ panelSelector, reason }) => {
      const { container, posts } = await mountActs()
      const { input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      vi.spyOn(trigger, 'getBoundingClientRect').mockImplementation(() => makeRect(100, 200, 180, 44))
      vi.useFakeTimers()

      // C1: Stale pendingTouchIdRef (>32ms elapsed without pointerDown) must NOT poison later W3C-order hold
      fireEvent.touchStart(trigger, {
        touches: [{ identifier: 99, clientX: 150, clientY: 220 }] as unknown as TouchList,
        changedTouches: [{ identifier: 99, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      act(() => { vi.advanceTimersByTime(50) })
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      fireEvent.touchStart(trigger, {
        touches: [{ identifier: 1, clientX: 150, clientY: 220 }] as unknown as TouchList,
        changedTouches: [{ identifier: 1, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      act(() => { vi.advanceTimersByTime(100) })
      fireEvent.touchEnd(trigger, {
        touches: [] as unknown as TouchList,
        changedTouches: [{ identifier: 1, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      expect(trigger.className, 'stale pendingTouchIdRef (>32ms) poisoned activeTouchIdRef').not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts, 'stale pendingTouchIdRef (>32ms) committed POST after finger lift').toEqual([])

      // C2: Secondary multi-touch touchStart + rejected pointerDown(isPrimary: false) must NOT poison immediate W3C hold at same coords
      fireEvent.touchStart(trigger, {
        touches: [
          { identifier: 0, clientX: 10, clientY: 10 },
          { identifier: 88, clientX: 150, clientY: 220 },
        ] as unknown as TouchList,
        changedTouches: [{ identifier: 88, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 6, pointerType: 'touch', isPrimary: false, clientX: 150, clientY: 220,
      })
      act(() => { vi.advanceTimersByTime(5) })
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      fireEvent.touchStart(trigger, {
        touches: [{ identifier: 2, clientX: 150, clientY: 220 }] as unknown as TouchList,
        changedTouches: [{ identifier: 2, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      act(() => { vi.advanceTimersByTime(100) })
      fireEvent.touchEnd(trigger, {
        touches: [] as unknown as TouchList,
        changedTouches: [{ identifier: 2, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      expect(trigger.className, 'secondary multi-touch pendingTouchIdRef poisoned immediate W3C hold').not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts, 'secondary multi-touch pendingTouchIdRef committed POST after finger lift').toEqual([])

      // C3: blur / pagehide / visibilitychange(hidden) clear pendingTouchIdRef even within <=32ms at same coords
      const clearEvents: Array<[string, () => void]> = [
        ['window blur', () => { act(() => { window.dispatchEvent(new FocusEvent('blur')) }) }],
        ['pagehide', () => { act(() => { window.dispatchEvent(new Event('pagehide')) }) }],
        ['visibilitychange hidden', () => {
          Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
          Object.defineProperty(document, 'hidden', { value: false, configurable: true })
          act(() => { document.dispatchEvent(new Event('visibilitychange')) })
          Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
          Object.defineProperty(document, 'hidden', { value: false, configurable: true })
          act(() => { document.dispatchEvent(new Event('visibilitychange')) })
        }],
      ]
      let nextPid = 10
      for (const [label, fireClear] of clearEvents) {
        nextPid += 1
        fireEvent.touchStart(trigger, {
          touches: [{ identifier: 70 + nextPid, clientX: 150, clientY: 220 }] as unknown as TouchList,
          changedTouches: [{ identifier: 70 + nextPid, clientX: 150, clientY: 220 }] as unknown as TouchList,
        })
        fireClear()
        fireEvent.pointerDown(trigger, {
          button: 0, pointerId: nextPid, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
        })
        fireEvent.touchStart(trigger, {
          touches: [{ identifier: nextPid, clientX: 150, clientY: 220 }] as unknown as TouchList,
          changedTouches: [{ identifier: nextPid, clientX: 150, clientY: 220 }] as unknown as TouchList,
        })
        act(() => { vi.advanceTimersByTime(100) })
        fireEvent.touchEnd(trigger, {
          touches: [] as unknown as TouchList,
          changedTouches: [{ identifier: nextPid, clientX: 150, clientY: 220 }] as unknown as TouchList,
        })
        expect(trigger.className, `${label} failed to clear pendingTouchIdRef`).not.toContain('holding')
        await act(async () => {
          vi.advanceTimersByTime(HOLD_MS)
          await flushMicrotasks()
        })
        expect(posts, `unclear pendingTouchIdRef after ${label} committed POST`).toEqual([])
      }
    },
  )

  it.each(PANELS)(
    '$name: R3 pre-attack Finding D — watchPointerRelease onPointerUp and onTouchEnd never arm click suppression for releases on unrelated sibling or non-Node window at savedStartRect',
    async ({ panelSelector, reason }) => {
      const { container } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })
      let rect = makeRect(100, 200, 180, 44)
      vi.spyOn(trigger, 'getBoundingClientRect').mockImplementation(() => rect)
      vi.useFakeTimers()

      // D1: After layout shift moves trigger away, mouse pointerUp on unrelated sibling input at savedStartRect must NOT suppress click
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 901, pointerType: 'mouse', isPrimary: true, clientX: 150, clientY: 220,
      })
      rect = makeRect(100, 320, 180, 44)
      act(() => { window.dispatchEvent(new Event('scroll')) })
      expect(trigger.className).not.toContain('holding')
      fireEvent.pointerUp(input, {
        button: 0, pointerId: 901, pointerType: 'mouse', isPrimary: true, clientX: 150, clientY: 220,
      })
      fireEvent.click(trigger)
      const stepD1 = panel.querySelector<HTMLElement>('.confirmstep')
      expect(stepD1, 'pointerUp on unrelated sibling input at savedStartRect falsely armed click suppression').toBeTruthy()
      fireEvent.keyDown(stepD1!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // D2: Non-Node (window) pointerUp at savedStartRect must NOT suppress click
      rect = makeRect(100, 200, 180, 44)
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 902, pointerType: 'mouse', isPrimary: true, clientX: 150, clientY: 220,
      })
      rect = makeRect(100, 320, 180, 44)
      act(() => { window.dispatchEvent(new Event('scroll')) })
      act(() => {
        const up = new Event('pointerup', { bubbles: true })
        Object.defineProperty(up, 'pointerId', { value: 902 })
        Object.defineProperty(up, 'pointerType', { value: 'mouse' })
        Object.defineProperty(up, 'isPrimary', { value: true })
        Object.defineProperty(up, 'clientX', { value: 150 })
        Object.defineProperty(up, 'clientY', { value: 220 })
        window.dispatchEvent(up)
      })
      fireEvent.click(trigger)
      const stepD2 = panel.querySelector<HTMLElement>('.confirmstep')
      expect(stepD2, 'non-Node window pointerUp at savedStartRect falsely armed click suppression').toBeTruthy()
      fireEvent.keyDown(stepD2!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // D3: touchEnd on unrelated sibling input at savedStartRect must NOT arm COMPAT_CLICK_MS suppression
      rect = makeRect(100, 200, 180, 44)
      fireEvent.pointerDown(trigger, {
        button: 0, pointerId: 903, pointerType: 'touch', isPrimary: true, clientX: 150, clientY: 220,
      })
      rect = makeRect(100, 320, 180, 44)
      act(() => { window.dispatchEvent(new Event('scroll')) })
      fireEvent.touchEnd(input, {
        touches: [] as unknown as TouchList,
        changedTouches: [{ identifier: 903, clientX: 150, clientY: 220 }] as unknown as TouchList,
      })
      fireEvent.click(trigger)
      const stepD3 = panel.querySelector<HTMLElement>('.confirmstep')
      expect(stepD3, 'touchEnd on unrelated sibling input at savedStartRect falsely armed COMPAT_CLICK_MS suppression').toBeTruthy()
      fireEvent.keyDown(stepD3!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()
    },
  )

  it.each(PANELS)(
    '$name: R3 pre-attack Finding E — Confirm button onKeyUp modifier early-return clears confirmSpaceDownRef so subsequent stray Space keyup is prevented',
    async ({ panelSelector, confirmName, reason }) => {
      const { container } = await mountActs()
      const { panel, input, trigger } = panelParts(container, panelSelector)
      fireEvent.change(input, { target: { value: reason } })

      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step = panel.querySelector<HTMLElement>('.confirmstep')!
      const confirmBtn = within(step).getByRole('button', { name: confirmName })
      act(() => { confirmBtn.focus() })

      // Press unmodified Space on Confirm -> confirmSpaceDownRef = true
      const down = new KeyboardEvent('keydown', { key: ' ', code: 'Space', bubbles: true, cancelable: true })
      act(() => { confirmBtn.dispatchEvent(down) })
      expect(down.defaultPrevented).toBe(false)

      // Release Space while holding Shift -> modifier early-return MUST call preventDefault AND clear confirmSpaceDownRef
      const modUp = new KeyboardEvent('keyup', {
        key: ' ', code: 'Space', shiftKey: true, bubbles: true, cancelable: true,
      })
      act(() => { confirmBtn.dispatchEvent(modUp) })
      expect(modUp.defaultPrevented).toBe(true)

      // Subsequent stray unmodified Space keyup (without a new keydown) MUST call preventDefault
      const strayUp = new KeyboardEvent('keyup', { key: ' ', code: 'Space', bubbles: true, cancelable: true })
      act(() => { confirmBtn.dispatchEvent(strayUp) })
      expect(
        strayUp.defaultPrevented,
        'Confirm button modifier keyup early-return leaked confirmSpaceDownRef = true',
      ).toBe(true)
    },
  )
})
