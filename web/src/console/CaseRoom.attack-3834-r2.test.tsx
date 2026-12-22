// Independent adversarial attack witnesses for CaseRoom.tsx (PR 3834 Round 2, head 67f01e1f).
//
// Targets THREE BLOCKING life-safety / issue 961 defects in ActCeremony on BOTH
// SignPanel and RefusePanel:
//   FINDING 1 (Modified Confirm click bypass — CaseRoom.tsx:1564-1568):
//     Every other pointer/click/key handler in ActCeremony (trigger onPointerDown,
//     onClick, onKeyDown, plus .confirmstep onPointerDown and onMouseDown) and
//     sibling Appeals.tsx explicitly reject modifier chords (ctrlKey, altKey,
//     metaKey, shiftKey). Confirm's onClick omits that guard, so Ctrl+Click,
//     Cmd+Click, Alt+Click, or Shift+Click on Confirm: sign or Confirm: refuse
//     commits POST /api/console/notices/{id}/approve (ringing every phone in the
//     bound audience) or POST /api/console/notices/{id}/reject (permanently ending
//     the notice).
//   FINDING 2 (Missing capture-phase window contextmenu guards — CaseRoom.tsx:795-808,
//     852-865, 944-980, 1425-1427):
//     ActCeremony listens for contextmenu only via button-local onContextMenu
//     gated on holdActiveRef.current, omitting capture-phase window contextmenu
//     listeners from attachHoldGuards, watchPostCommitPointer, and
//     watchAbortedPointerRelease:
//       (2a) Off-button contextmenu during an active 900ms Space-key hold or
//            primary pointer hold never cancels the hold timer and commits POST
//            /approve or POST /reject while the context menu is open.
//       (2b) Contextmenu while watchPostCommitPointer or watchAbortedPointerRelease
//            is active (even directly on the trigger button) is ignored because
//            holdActiveRef.current is already false, leaking 5 window listeners
//            (+ 1 document listener) and leaving postCommitPendingRef /
//            abortedPendingRef permanently latched so the operator's next bare
//            click is silently swallowed.
//   FINDING 3 (Incomplete in-flight post-commit suppression + inverted off-button
//     window pointerup check — CaseRoom.tsx:669-704, 772-781, 824-838):
//       (3a) When pointerup arrives while the POST is still in flight,
//            watchPostCommitPointer immediately schedules a single
//            requestAnimationFrame (~16.6ms) expiry while the trigger is still
//            disabled. Any realistic fast 422/409/500 refusal taking >= 17ms
//            (e.g. 25ms, well inside mobile touch compatibility click delay)
//            re-enables the trigger AFTER suppression has already expired, so the
//            trailing compatibility click pops .confirmstep open unasked.
//       (3b) Both watchPostCommitPointer and watchAbortedPointerRelease test
//            (ev.target instanceof Node && !btn.contains(ev.target)) instead of
//            !(ev.target instanceof Node) || !btn.contains(ev.target), so an
//            off-button window-targeted pointerup (ev.target === window) falls
//            through to armTransientClickSuppression and swallows an immediate
//            deliberate bare click.
//
// Fictional data only. Deterministic fake timers and deferred promises.
// Zero colour literals, zero inline styles, zero raw setTimeout delays.
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { CaseRoom, HOLD_MS } from './CaseRoom'
import type { CardNotice, CardNotices, Seat } from './CaseRoom'

const CARD = '11111111-2222-4333-8444-5555a555b835'
const N1 = 'aaaaaaaa-0000-4000-8000-0000a000b835'
const SEAT_A: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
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

const PANELS = [
  {
    name: 'SignPanel',
    selector: '.theact:not(.refuseact)',
    endpoint: `/api/console/notices/${N1}/approve`,
    confirmName: /Confirm: sign/,
    reason: 'Facilities confirmed Cadwell Commons steam line isolation',
  },
  {
    name: 'RefusePanel',
    selector: '.theact.refuseact',
    endpoint: `/api/console/notices/${N1}/reject`,
    confirmName: /Confirm: refuse/,
    reason: 'Draft names the wrong stairwell for Cadwell Commons',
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
  postHandler: (url: string, body: unknown) => Promise<Response> | Response = (url) =>
    jsonResponse(
      url.includes('/approve')
        ? { approval_id: 'ap-835', state: 'approved', approved_by: SEAT_A.handle }
        : { notice_id: N1, state: 'rejected', held_rows_withdrawn: 0, rejected_by: SEAT_A.handle },
    ),
) {
  const posts: Array<{ url: string; body: unknown }> = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (init?.method === 'POST') {
      const parsed = init.body ? JSON.parse(String(init.body)) : null
      posts.push({ url, body: parsed })
      return postHandler(url, parsed)
    }
    return jsonResponse({ card_id: CARD, notices: [makeDraftNotice()] } satisfies CardNotices)
  })
  const view = render(
    <main className="console">
      <CaseRoom cardId={CARD} seat={SEAT_A} />
    </main>,
  )
  await waitFor(() => expect(view.container.querySelector('.casenote')).toBeTruthy())
  return { ...view, posts }
}

function trackTrackedWindowListeners(types: string[]) {
  const tracked = new Set(types)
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
      if (!set) { set = new Set(); active.set(k, set) }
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
  return () => [...active.entries()].flatMap(([k, s]) => [...s].map(() => k))
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('FINDING 1 [BLOCKING · Life-safety / issue 961 modified Confirm bypass] — modified clicks (Ctrl/Meta/Alt/Shift+Click) on Confirm must never commit POST', () => {
  it.each(PANELS)(
    '$name: Ctrl+Click, Cmd+Click, Alt+Click, and Shift+Click on Confirm must commit 0 POSTs, while a plain unmodified Confirm click still commits',
    async ({ selector, endpoint, confirmName, reason }) => {
      const { container, posts } = await mountActs()
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })

      fireEvent.keyDown(trigger, { key: 'Enter' })
      const step = panel.querySelector<HTMLElement>('.confirmstep')!
      expect(step).toBeTruthy()
      const confirmBtn = within(step).getByRole('button', { name: confirmName })

      for (const mod of [
        { ctrlKey: true },
        { metaKey: true },
        { altKey: true },
        { shiftKey: true },
      ]) {
        fireEvent.pointerDown(confirmBtn, { button: 0, pointerId: 101, isPrimary: true, ...mod })
        fireEvent.mouseDown(confirmBtn, { button: 0, ...mod })
        act(() => { confirmBtn.focus() })
        fireEvent.pointerUp(confirmBtn, { button: 0, pointerId: 101, isPrimary: true, ...mod })
        fireEvent.mouseUp(confirmBtn, { button: 0, ...mod })
        fireEvent.click(confirmBtn, mod)
        await act(async () => { await flushMicrotasks() })
      }
      expect(posts, 'modified click on Confirm committed POST!').toEqual([])
      expect(panel.querySelector('.confirmstep')).toBeTruthy()

      // Control: unmodified click on Confirm still commits the exact POST
      fireEvent.click(confirmBtn)
      await waitFor(() => expect(posts).toHaveLength(1))
      expect(posts[0].url).toBe(endpoint)
    },
  )
})

describe('FINDING 2 [BLOCKING · Life-safety & listener leak / missing window contextmenu guards] — off-button contextmenu must abort active holds and contextmenu must tear down post-commit & aborted-hold pointer watchers', () => {
  it.each(PANELS)(
    '$name: off-button contextmenu during active 900ms Space-key hold or primary pointer hold cancels .holding immediately and commits 0 POSTs',
    async ({ selector, reason }) => {
      const { container, posts } = await mountActs()
      const { input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      // 2a-1: Active Space hold + right-click contextmenu on notice heading (off trigger)
      trigger.focus()
      fireEvent.keyDown(trigger, { key: ' ', code: 'Space' })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(300) })
      const heading = container.querySelector('h3')!
      fireEvent.contextMenu(heading)
      expect(trigger.className, 'Space hold stayed armed after off-button contextmenu').not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS + 100)
        await flushMicrotasks()
      })
      expect(posts, 'Space hold committed POST while context menu was open').toEqual([])

      // 2a-2: Active primary pointer hold + contextmenu on document.body (off trigger)
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 201, isPrimary: true })
      expect(trigger.className).toContain('holding')
      act(() => { vi.advanceTimersByTime(300) })
      fireEvent.contextMenu(document.body)
      expect(trigger.className, 'pointer hold stayed armed after off-button contextmenu').not.toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS + 100)
        await flushMicrotasks()
      })
      expect(posts, 'pointer hold committed POST while context menu was open').toEqual([])

      // Control: subsequent clean primary hold still commits
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 202, isPrimary: true })
      expect(trigger.className).toContain('holding')
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)
    },
  )

  it.each(PANELS)(
    '$name: contextmenu during watchPostCommitPointer or watchAbortedPointerRelease tears down all window listeners with 0 leaks so next bare click opens .confirmstep',
    async ({ selector, reason }) => {
      const { container, posts } = await mountActs(() => jsonResponse({ detail: 'refused for contextmenu watcher check' }, 409))
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })
      const leaks = trackTrackedWindowListeners([
        'pointerup', 'pointercancel', 'touchcancel', 'contextmenu', 'blur', 'pagehide',
      ])
      vi.useFakeTimers()

      // 2b-1: Post-commit watcher active after 900ms hold + 409 refusal -> contextmenu on trigger consumes pointerup
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 211, isPrimary: true })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)
      expect(trigger.disabled).toBe(false)

      fireEvent.contextMenu(trigger)
      expect(leaks(), 'watchPostCommitPointer leaked window listeners on contextmenu').toEqual([])
      fireEvent.click(trigger)
      const step1 = panel.querySelector<HTMLElement>('.confirmstep')
      expect(step1, 'bare click stayed swallowed after post-commit contextmenu').toBeTruthy()
      fireEvent.keyDown(step1!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 2b-2: Aborted-hold watcher active after mid-hold scroll -> contextmenu on trigger consumes pointerup
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 212, isPrimary: true })
      act(() => { window.dispatchEvent(new Event('scroll')) })
      expect(trigger.className).not.toContain('holding')

      fireEvent.contextMenu(trigger)
      expect(leaks(), 'watchAbortedPointerRelease leaked window listeners on contextmenu').toEqual([])
      fireEvent.click(trigger)
      const step2 = panel.querySelector<HTMLElement>('.confirmstep')
      expect(step2, 'bare click stayed swallowed after aborted-hold contextmenu').toBeTruthy()
      fireEvent.keyDown(step2!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()
    },
  )
})

describe('FINDING 3 [BLOCKING · Broken R3-F1 in-flight post-commit suppression + inverted off-button window pointerup guard]', () => {
  it.each(PANELS)(
    '$name: pointerup during in-flight POST keeps suppression alive across realistic 25ms fast 422 refusal so trailing touch click never pops .confirmstep, while slow >450ms refusal never swallows later bare click',
    async ({ selector, reason }) => {
      const fastPending = deferred<Response>()
      const slowPending = deferred<Response>()
      let call = 0
      const { container, posts } = await mountActs(() => {
        call += 1
        return call === 1 ? fastPending.promise : slowPending.promise
      })
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      // 3a-1: Fast 25ms refusal (> 16.6ms single rAF!) after in-flight pointerup
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 301, pointerType: 'touch', isPrimary: true })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(1)
      expect(trigger.disabled).toBe(true)

      fireEvent.pointerUp(trigger, { button: 0, pointerId: 301, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(25) })
      await act(async () => {
        fastPending.resolve(jsonResponse({ detail: 'reason did not pass check after 25ms' }, 422))
        await flushMicrotasks()
      })
      expect(trigger.disabled).toBe(false)

      // Trailing touch compatibility click arrives right after 25ms refusal -> must stay suppressed!
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'trailing touch click after 25ms fast refusal popped .confirmstep unasked',
      ).toBeNull()

      // Next deliberate bare click opens .confirmstep cleanly
      fireEvent.click(trigger)
      const stepAfterFast = panel.querySelector<HTMLElement>('.confirmstep')
      expect(stepAfterFast).toBeTruthy()
      fireEvent.keyDown(stepAfterFast!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 3a-2: Control — slow 600ms refusal (> 450ms compat window) expires cleanly so immediate bare click opens on first press
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 302, pointerType: 'touch', isPrimary: true })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(posts).toHaveLength(2)
      fireEvent.pointerUp(trigger, { button: 0, pointerId: 302, pointerType: 'touch', isPrimary: true })
      act(() => { vi.advanceTimersByTime(600) })
      await act(async () => {
        slowPending.resolve(jsonResponse({ detail: 'upstream slow refusal after 600ms' }, 500))
        await flushMicrotasks()
      })
      expect(trigger.disabled).toBe(false)
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'slow 600ms refusal left stale suppression swallowing deliberate bare click',
      ).toBeTruthy()
    },
  )

  it.each(PANELS)(
    '$name: off-button window-targeted pointerup (ev.target === window) during post-commit or aborted-hold watcher does not arm click suppression',
    async ({ selector, reason }) => {
      const { container } = await mountActs(() => jsonResponse({ detail: 'refused' }, 409))
      const { panel, input, trigger } = panelParts(container, selector)
      fireEvent.change(input, { target: { value: reason } })
      vi.useFakeTimers()

      // 3b-1: Post-commit off-button window pointerup -> immediate bare click opens .confirmstep
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 311, isPrimary: true })
      await act(async () => {
        vi.advanceTimersByTime(HOLD_MS)
        await flushMicrotasks()
      })
      expect(trigger.disabled).toBe(false)
      act(() => {
        const ev = new Event('pointerup', { bubbles: true })
        Object.defineProperty(ev, 'pointerId', { value: 311 })
        window.dispatchEvent(ev)
      })
      fireEvent.click(trigger)
      const step1 = panel.querySelector<HTMLElement>('.confirmstep')
      expect(step1, 'off-button window pointerup during post-commit falsely armed click suppression').toBeTruthy()
      fireEvent.keyDown(step1!, { key: 'Escape' })
      expect(panel.querySelector('.confirmstep')).toBeNull()

      // 3b-2: Aborted-hold off-button window pointerup -> immediate bare click opens .confirmstep
      fireEvent.pointerDown(trigger, { button: 0, pointerId: 312, isPrimary: true })
      fireEvent.pointerLeave(trigger, { pointerId: 312 })
      act(() => {
        const ev = new Event('pointerup', { bubbles: true })
        Object.defineProperty(ev, 'pointerId', { value: 312 })
        window.dispatchEvent(ev)
      })
      fireEvent.click(trigger)
      expect(
        panel.querySelector('.confirmstep'),
        'off-button window pointerup during aborted-hold falsely armed click suppression',
      ).toBeTruthy()
    },
  )
})
