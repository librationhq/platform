// Wave AI — Quarantine.tsx: Founder Ruling 961 two-separate-presses accessible
// confirmation route, issue 3671 / issue 3812 (F1–F5) hold-safety & honesty
// invariants, and strict wire validation.
//
// Written red-first before editing Quarantine.tsx.
// Fictional handles, refs, and UUIDs only (`example.edu`, `555-01xx`).
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { useLayoutEffect } from 'react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { HOLD_MS, Quarantine } from './Quarantine'
import type { OpenQuarantine, Quarantined, Seat } from './Quarantine'
import { Drafts, SeatMemoryScope, SessionEnds, useSeatMemory } from './session'
import type { DraftStore } from './session'

const NOW = new Date('2026-12-21T05:00:00.000Z')
const QID_1 = 'cccccccc-0000-4000-8000-000000000961'
const QID_2 = 'cccccccc-0000-4000-8000-000000000962'
const SEAT_A: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const SEAT_B: Seat = { handle: 'r-okafor', display_name: 'R. Okafor' }
const WCAG_22_AA_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']

function row(over: Partial<Quarantined> = {}): Quarantined {
  return {
    quarantine_id: QID_1,
    reason: 'undrainable intake_overflow row: ValueError',
    quarantined_at: '2026-12-21T04:00:00.000Z',
    source: 'spine.intake_overflow',
    readmittable: true,
    claimed_channel: 'member_sms',
    claimed_tier: 'unverified',
    claimed_lane: 'normal',
    ...over,
  }
}

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason?: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

function SeatHost({
  seat,
  onStore,
  children,
}: {
  seat: Seat | null
  onStore?: (s: DraftStore | null) => void
  children: React.ReactNode
}) {
  const drafts = useSeatMemory(seat ? seat.handle : null)
  onStore?.(drafts)
  return (
    <Drafts.Provider value={drafts}>
      <main className="console">{children}</main>
    </Drafts.Provider>
  )
}

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(NOW)
})

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('ruling 961 — two-separate-presses accessible confirmation route on ReadmitAct', () => {
  it('Enter opens .confirmstep focused on group (never commits on 1st or 2nd Enter); Escape/Cancel restore focus; blur closes without moving focus; Confirm POSTs exact { reason } and re-reads', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    let items: Quarantined[] = [row()]
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        items = []
        return json({ disposition: 'admitted' })
      }
      return json({ quarantined: items } satisfies OpenQuarantine)
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())

    const reasonInput = container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement

    // Disarmed control opens nothing on Enter or click, including invisible-only reason
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    fireEvent.change(reasonInput, { target: { value: '\u200b   ' } })
    expect(holdBtn.disabled).toBe(true)
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    fireEvent.change(reasonInput, { target: { value: 'Payload channel was valid SMS.' } })
    expect(holdBtn.disabled).toBe(false)

    // Repeated Enter opens nothing
    fireEvent.keyDown(holdBtn, { key: 'Enter', repeat: true })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // First unmodified Enter opens .confirmstep and moves focus to the group itself (not Confirm)
    holdBtn.focus()
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = container.querySelector('.confirmstep') as HTMLElement
    expect(step).toBeTruthy()
    expect(step.getAttribute('role')).toBe('group')
    expect(document.activeElement).toBe(step)
    expect(posts).toHaveLength(0)

    // Second Enter on the group commits nothing
    fireEvent.keyDown(step, { key: 'Enter' })
    expect(posts).toHaveLength(0)

    // Ratified accountability line stands inside .confirmstep
    expect(step.querySelector('small')?.textContent).toContain(
      `re-admitted by ${SEAT_A.display_name} · reason required · sealed`,
    )

    // Escape dismisses .confirmstep and restores focus to hold button
    fireEvent.keyDown(step, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(holdBtn)
    expect(posts).toHaveLength(0)

    // Short click opens .confirmstep; Cancel dismisses and restores focus to hold button
    fireEvent.pointerDown(holdBtn, { button: 0 })
    fireEvent.pointerUp(holdBtn, { button: 0 })
    fireEvent.click(holdBtn)
    const step2 = container.querySelector('.confirmstep') as HTMLElement
    expect(step2).toBeTruthy()
    fireEvent.click(within(step2).getByRole('button', { name: 'Cancel' }))
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(holdBtn)
    expect(posts).toHaveLength(0)

    // Blur leaving .confirmstep closes without stealing focus back
    fireEvent.click(holdBtn)
    const step3 = container.querySelector('.confirmstep') as HTMLElement
    expect(step3).toBeTruthy()
    act(() => { reasonInput.focus() })
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(reasonInput)
    expect(posts).toHaveLength(0)

    // Short click -> Confirm posts exact { reason } (never operator handle) and re-reads to calm
    fireEvent.click(holdBtn)
    const step4 = container.querySelector('.confirmstep') as HTMLElement
    const confirmBtn = within(step4).getByRole('button', { name: /Confirm: put it back/ })
    fireEvent.click(confirmBtn)
    await waitFor(() => expect(posts).toHaveLength(1))
    expect(posts[0]).toEqual({
      url: `/api/console/quarantine/${QID_1}/readmit`,
      body: { reason: 'Payload channel was valid SMS.' },
    })
    expect(JSON.stringify(posts[0].body)).not.toContain(SEAT_A.handle)
    await waitFor(() => expect(container.querySelector('.esccalm')).toBeTruthy())
  })

  it('editing/clearing draft closes .confirmstep; multi-row .confirmstep carries distinct row-scoped names/descriptions, unique IDs, and passes WCAG 2.2 AA axe-core', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({
      quarantined: [
        row({
          quarantine_id: QID_1,
          reason: 'undrainable intake_overflow row: ValueError',
          claimed_lane: 'tripwire_lexicon',
        }),
        row({
          quarantine_id: QID_2,
          reason: 'queue row names no usable source_channel',
          claimed_lane: 'normal',
        }),
      ],
    } satisfies OpenQuarantine))

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelectorAll('.esc')).toHaveLength(2))
    const [row1, row2] = [...container.querySelectorAll('.esc')] as HTMLElement[]

    // Editing or clearing reason closes open .confirmstep
    const input1 = row1.querySelector('.reasonin') as HTMLInputElement
    const hold1 = row1.querySelector('.signhold') as HTMLButtonElement
    fireEvent.change(input1, { target: { value: 'Initial reason.' } })
    fireEvent.click(hold1)
    expect(row1.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.change(input1, { target: { value: 'Updated reason.' } })
    expect(row1.querySelector('.confirmstep')).toBeNull()
    fireEvent.click(hold1)
    expect(row1.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.change(input1, { target: { value: '   ' } })
    expect(row1.querySelector('.confirmstep')).toBeNull()

    // Open confirmstep on row 2
    fireEvent.change(row2.querySelector('.reasonin')!, { target: { value: 'Verified channel on row 2.' } })
    fireEvent.keyDown(row2.querySelector('.signhold')!, { key: 'Enter' })

    const step2 = row2.querySelector('.confirmstep') as HTMLElement
    expect(step2).toBeTruthy()
    expect(row1.querySelector('.confirmstep')).toBeNull()

    const confirm2 = within(step2).getByRole('button', {
      name: (n) => n.startsWith('queue row names no usable source_channel ') && n.includes('Confirm: put it back'),
    })
    expect(confirm2.getAttribute('aria-labelledby')).toBe(`q-who-${QID_2} readmit-${QID_2}-confirm`)
    expect(confirm2.getAttribute('aria-describedby')).toBe(`q-meta-${QID_2}`)
    expect(step2.getAttribute('aria-labelledby')).toBe(`q-who-${QID_2} readmit-${QID_2}-confirm`)
    expect(step2.getAttribute('aria-describedby')).toBe(`q-meta-${QID_2}`)
    expect(confirm2.classList.contains('fill')).toBe(true)

    const cancel2 = within(step2).getByRole('button', { name: 'Cancel' })
    expect(cancel2.hasAttribute('aria-labelledby')).toBe(false)
    expect(cancel2.hasAttribute('aria-describedby')).toBe(false)
    expect(cancel2.classList.contains('quiet')).toBe(true)

    // Zero duplicate IDs in document
    const ids = [...container.querySelectorAll('[id]')].map((el) => el.id)
    expect(new Set(ids).size).toBe(ids.length)

    // WCAG 2.2 AA axe-core check with open .confirmstep
    const result = await axe.run(container, {
      runOnly: { type: 'tag', values: WCAG_22_AA_TAGS },
      resultTypes: ['violations', 'passes'],
    })
    expect(result.passes.length).toBeGreaterThan(0)
    expect(result.violations.map((v) => `${v.id}: ${v.help}`)).toEqual([])
  })
})

describe('issue 3671 / issue 3812 — hold cancellation, pointer-watcher, keyboard & single-flight safety', () => {
  it('PROBE-6: Enter pressed mid-hold at HOLD_MS - 1 cancels hold timer synchronously and never fires a POST', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return json({ disposition: 'admitted' })
      }
      return json({ quarantined: [row()] })
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const reasonInput = container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Checking mid-hold Enter race.' } })

    // Space-hold interrupted by Enter at HOLD_MS - 1
    fireEvent.keyDown(holdBtn, { key: ' ' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 1) })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    expect(holdBtn.classList.contains('holding')).toBe(false)

    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 100) })
    expect(postCount).toBe(0)
    expect(container.querySelector('.confirmstep')).toBeTruthy()

    // Pointer-hold interrupted by Enter at HOLD_MS - 1
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
    fireEvent.pointerDown(holdBtn, { button: 0 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 1) })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    expect(holdBtn.classList.contains('holding')).toBe(false)

    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 100) })
    expect(postCount).toBe(0)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('cancels armed 900ms hold on all five window/document events (visibilitychange, pagehide, popstate, scroll capture, resize) and detaches all listeners cleanly', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return json({ disposition: 'admitted' })
      }
      return json({ quarantined: [row()] })
    })

    const { container, unmount } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const reasonInput = container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Checking all five cancel events.' } })

    const activeWin = new Map<string, number>()
    const activeDoc = new Map<string, number>()
    const origWinAdd = window.addEventListener.bind(window)
    const origWinRem = window.removeEventListener.bind(window)
    const origDocAdd = document.addEventListener.bind(document)
    const origDocRem = document.removeEventListener.bind(document)

    vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
      activeWin.set(type, (activeWin.get(type) ?? 0) + 1)
      return origWinAdd(type, listener, options)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
      activeWin.set(type, (activeWin.get(type) ?? 0) - 1)
      return origWinRem(type, listener, options)
    })
    vi.spyOn(document, 'addEventListener').mockImplementation((type, listener, options) => {
      activeDoc.set(type, (activeDoc.get(type) ?? 0) + 1)
      return origDocAdd(type, listener, options)
    })
    vi.spyOn(document, 'removeEventListener').mockImplementation((type, listener, options) => {
      activeDoc.set(type, (activeDoc.get(type) ?? 0) - 1)
      return origDocRem(type, listener, options)
    })

    const assertNoHoldListeners = (label: string) => {
      expect(activeDoc.get('visibilitychange') ?? 0, `${label}: visibilitychange`).toBe(0)
      expect(activeWin.get('pagehide') ?? 0, `${label}: pagehide`).toBe(0)
      expect(activeWin.get('popstate') ?? 0, `${label}: popstate`).toBe(0)
      expect(activeWin.get('scroll') ?? 0, `${label}: scroll`).toBe(0)
      expect(activeWin.get('resize') ?? 0, `${label}: resize`).toBe(0)
    }

    const scenarios: Array<[string, () => void]> = [
      ['visibilitychange (visibilityState=hidden)', () => {
        Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
        document.dispatchEvent(new Event('visibilitychange'))
        Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
      }],
      ['visibilitychange (document.hidden=true)', () => {
        Object.defineProperty(document, 'hidden', { value: true, configurable: true })
        document.dispatchEvent(new Event('visibilitychange'))
        Object.defineProperty(document, 'hidden', { value: false, configurable: true })
      }],
      ['pagehide', () => {
        window.dispatchEvent(new Event('pagehide'))
      }],
      ['popstate', () => {
        window.dispatchEvent(new PopStateEvent('popstate'))
      }],
      ['scroll (capture on nested element)', () => {
        // Non-bubbling scroll dispatched on a descendant is caught ONLY via capture!
        const inner = document.createElement('div')
        document.body.appendChild(inner)
        try {
          inner.dispatchEvent(new Event('scroll', { bubbles: false }))
        } finally {
          inner.remove()
        }
      }],
      ['resize', () => {
        window.dispatchEvent(new Event('resize'))
      }],
    ]

    for (const [label, trigger] of scenarios) {
      // Drive via Space hold so pointer watcher is not involved
      fireEvent.keyDown(holdBtn, { key: ' ' })
      expect(holdBtn.classList.contains('holding'), `${label}: armed`).toBe(true)
      expect(activeWin.get('scroll'), `${label}: scroll listener attached`).toBe(1)
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 100) })
      act(() => { trigger() })
      expect(holdBtn.classList.contains('holding'), `${label}: cancelled`).toBe(false)
      assertNoHoldListeners(label)
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 100) })
      expect(postCount, `${label}: zero POSTs`).toBe(0)
    }

    // Verify early release and unmount also detach all 5 hold listeners deterministically
    fireEvent.pointerDown(holdBtn, { button: 0 })
    expect(activeWin.get('resize')).toBe(1)
    fireEvent.pointerUp(holdBtn, { button: 0 })
    assertNoHoldListeners('early pointerUp')

    fireEvent.keyDown(holdBtn, { key: ' ' })
    expect(activeWin.get('popstate')).toBe(1)
    unmount()
    assertNoHoldListeners('unmount during hold')
    expect(vi.getTimerCount()).toBe(0)
    expect(postCount).toBe(0)
  })

  it('pointer-hold commit watcher suppresses trailing click after fast AND >450ms slow 409/422/500 refusals (including disable-blur) while fresh assistive click immediately opens .confirmstep with zero leaked window listeners', async () => {
    const replies: Array<ReturnType<typeof deferred<Response>>> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        const d = deferred<Response>()
        replies.push(d)
        return d.promise
      }
      return Promise.resolve(json({ quarantined: [row()] }))
    })

    const activePtr = { pointerup: 0, pointercancel: 0 }
    const origWinAdd = window.addEventListener.bind(window)
    const origWinRem = window.removeEventListener.bind(window)
    vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
      if (type === 'pointerup' || type === 'pointercancel') activePtr[type] += 1
      return origWinAdd(type, listener, options)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
      if (type === 'pointerup' || type === 'pointercancel') activePtr[type] -= 1
      return origWinRem(type, listener, options)
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const reasonInput = container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Checking fast and slow refusal pointer watcher.' } })

    // Leg 1: Fast 409 settles AFTER synthetic disable-blur while pointer is still down
    holdBtn.focus()
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(replies).toHaveLength(1)
    expect(holdBtn.disabled).toBe(true)
    fireEvent.blur(holdBtn)
    await act(async () => {
      replies[0].resolve(json({ detail: 'colleague already re-admitted' }, 409))
    })
    expect(holdBtn.disabled).toBe(false)
    fireEvent.pointerUp(holdBtn, { button: 0 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(activePtr).toEqual({ pointerup: 0, pointercancel: 0 })

    // Subsequent fresh assistive click opens .confirmstep immediately
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Leg 2: >450ms slow 500 refusal while finger stays held past 600ms, then lifts on btn + trailing click
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(replies).toHaveLength(2)
    fireEvent.blur(holdBtn)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) }) // >450ms elapsed while in flight
    await act(async () => {
      replies[1].resolve(json({ detail: 'upstream timeout' }, 500))
    })
    expect(holdBtn.disabled).toBe(false)
    // User lifts finger AFTER >450ms slow 500 refusal -> trailing click MUST NOT open .confirmstep!
    fireEvent.pointerUp(holdBtn, { button: 0 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(activePtr).toEqual({ pointerup: 0, pointercancel: 0 })

    // Subsequent bare assistive click opens .confirmstep cleanly
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Leg 3: Slow 422 where user lifts finger WHILE button is still disabled -> no trailing click;
    // after 422 settles, a bare assistive click() (no pointerDown) MUST immediately open .confirmstep!
    fireEvent.pointerDown(holdBtn, { button: 0 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(replies).toHaveLength(3)
    expect(holdBtn.disabled).toBe(true)
    fireEvent.pointerUp(window)
    expect(activePtr).toEqual({ pointerup: 0, pointercancel: 0 })
    await act(async () => {
      replies[2].resolve(json({ detail: [{ loc: ['body', 'reason'], msg: 'invalid' }] }, 422))
    })
    expect(holdBtn.disabled).toBe(false)
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    expect(activePtr).toEqual({ pointerup: 0, pointercancel: 1 })
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(activePtr).toEqual({ pointerup: 0, pointercancel: 0 })
  })

  it('onPointerLeave during hold cancels timer and suppresses trailing click so dragging off never opens .confirmstep, while stray pointerLeave during Space-hold does not cancel Space-hold', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'kept standing for test' }, 409)
      }
      return json({ quarantined: [row()] })
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const reasonInput = container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Checking drag-off suppression.' } })

    // Drag off mid-hold -> cancels hold AND suppresses trailing click
    fireEvent.pointerDown(holdBtn, { button: 0 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerLeave(holdBtn)
    expect(holdBtn.classList.contains('holding')).toBe(false)
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(0)

    // Subsequent deliberate click opens .confirmstep cleanly
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Drag off mid-hold + release outside -> bare assistive click recovers immediately
    fireEvent.pointerDown(holdBtn, { button: 0 })
    fireEvent.pointerLeave(holdBtn)
    fireEvent.pointerUp(document.body)
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Stray pointerLeave during Space-hold must NOT cancel the Space-hold
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    fireEvent.pointerLeave(holdBtn)
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(1)
  })

  it('repeated Space and modified Enter are both preventDefault-ed without double-starting hold or opening .confirmstep, and non-primary pointer buttons never arm hold', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return json({ disposition: 'admitted' })
      }
      return json({ quarantined: [row()] })
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const reasonInput = container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Checking keyboard and pointer chords.' } })

    // Non-primary pointer button never arms hold
    fireEvent.pointerDown(holdBtn, { button: 2 })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(postCount).toBe(0)

    // Modified Enter variants must be preventDefault-ed AND never open .confirmstep
    for (const mods of [
      { shiftKey: true },
      { ctrlKey: true },
      { metaKey: true },
      { altKey: true },
    ]) {
      const ev = new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true, ...mods })
      holdBtn.dispatchEvent(ev)
      expect(ev.defaultPrevented, JSON.stringify(mods)).toBe(true)
      expect(container.querySelector('.confirmstep')).toBeNull()
    }

    // Modified Space never arms hold
    for (const mods of [
      { shiftKey: true },
      { ctrlKey: true },
      { metaKey: true },
      { altKey: true },
    ]) {
      fireEvent.keyDown(holdBtn, { key: ' ', ...mods })
      expect(holdBtn.classList.contains('holding')).toBe(false)
    }

    // Repeated unmodified Space IS preventDefault-ed without starting or double-starting hold
    const repIdle = new KeyboardEvent('keydown', { key: ' ', repeat: true, bubbles: true, cancelable: true })
    holdBtn.dispatchEvent(repIdle)
    expect(repIdle.defaultPrevented).toBe(true)
    expect(holdBtn.classList.contains('holding')).toBe(false)

    // Start real Space hold, send repeated Space, verify still preventDefault-ed and releases cleanly
    const startEv = new KeyboardEvent('keydown', { key: ' ', repeat: false, bubbles: true, cancelable: true })
    act(() => { holdBtn.dispatchEvent(startEv) })
    expect(startEv.defaultPrevented).toBe(true)
    expect(holdBtn.classList.contains('holding')).toBe(true)
    const repHolding = new KeyboardEvent('keydown', { key: ' ', repeat: true, bubbles: true, cancelable: true })
    act(() => { holdBtn.dispatchEvent(repHolding) })
    expect(repHolding.defaultPrevented).toBe(true)
    fireEvent.keyUp(holdBtn, { key: ' ' })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(postCount).toBe(0)
  })

  it('synchronous rapid double-click on Confirm, mid-flight Escape/Cancel/blur, and direct seatA -> seatB isolation', async () => {
    const pending: Array<(r: Response) => void> = []
    const sessionAsked = vi.fn()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        return new Promise<Response>((res) => { pending.push(res) })
      }
      return Promise.resolve(json({ quarantined: [row()] }))
    })

    const view = render(
      <SessionEnds.Provider value={sessionAsked}>
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A}><Quarantine seat={SEAT_A} /></SeatHost>
        </SeatMemoryScope>
      </SessionEnds.Provider>,
    )
    await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    const reasonInput = view.container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdBtn = view.container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'SEAT_A confirmed valid payload.' } })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })

    const stepA = view.container.querySelector('.confirmstep') as HTMLElement
    const confirmA = within(stepA).getByRole('button', { name: /Confirm: put it back/ }) as HTMLButtonElement
    const cancelA = within(stepA).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement

    // Synchronous rapid double-click on Confirm + immediate Escape/Cancel/synthetic-blur before React re-renders
    act(() => {
      confirmA.focus()
      fireEvent.click(confirmA)
      fireEvent.click(confirmA)
      fireEvent.keyDown(stepA, { key: 'Escape' })
      fireEvent.click(cancelA)
      fireEvent.blur(confirmA, { relatedTarget: null })
    })
    expect(pending).toHaveLength(1)
    expect(view.container.querySelector('.confirmstep')).toBeTruthy()
    expect(holdBtn.disabled).toBe(true)
    expect(confirmA.disabled).toBe(true)
    expect(cancelA.disabled).toBe(true)
    expect(reasonInput.disabled).toBe(true)

    // Direct seatA -> seatB switch while SEAT_A's POST is still in flight
    view.rerender(
      <SessionEnds.Provider value={sessionAsked}>
        <SeatMemoryScope>
          <SeatHost seat={SEAT_B}><Quarantine seat={SEAT_B} /></SeatHost>
        </SeatMemoryScope>
      </SessionEnds.Provider>,
    )
    expect(view.container.querySelector('.confirmstep')).toBeNull()

    // SEAT_B types its own reason and opens its own .confirmstep
    await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    const inputB = view.container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdB = view.container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(inputB, { target: { value: 'SEAT_B verified payload independently.' } })
    fireEvent.keyDown(holdB, { key: 'Enter' })
    const stepB = view.container.querySelector('.confirmstep') as HTMLElement
    expect(stepB).toBeTruthy()
    expect(document.activeElement).toBe(stepB)

    // SEAT_A's stale 409 settles -> MUST NOT close SEAT_B's open .confirmstep or steal focus
    await act(async () => {
      pending[0](json({ detail: 'stale refusal for SEAT_A' }, 409))
    })
    expect(view.container.querySelector('.confirmstep')).toBe(stepB)
    expect(document.activeElement).toBe(stepB)
    expect(view.container.querySelector('.escact .refused')).toBeNull()
    expect(sessionAsked).not.toHaveBeenCalled()
  })

  it('409 refusal via Confirm closes .confirmstep, preserves draft, surfaces refusal, and restores focus to hold button', async () => {
    const pending = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return pending.promise
      return Promise.resolve(json({ quarantined: [row()] }))
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    const reasonInput = container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Re-admitting verified SMS report.' } })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const confirmBtn = within(container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
      name: /Confirm: put it back/,
    })
    confirmBtn.focus()
    fireEvent.click(confirmBtn)

    await act(async () => {
      pending.resolve(json({ detail: 'colleague already put this row back' }, 409))
    })
    await waitFor(() => expect(container.querySelector('.confirmstep')).toBeNull())
    expect(container.querySelector('.escact .refused')?.textContent).toBe('colleague already put this row back')
    expect(reasonInput.value).toBe('Re-admitting verified SMS report.')
    expect(document.activeElement).toBe(holdBtn)
  })
})

describe('issue 3812 F1/F2 honesty — settled epoch isolation and preserved overflowed notice across failed follow-up reads', () => {
  it('hides stale rows immediately during in-flight post-act re-read and preserves .qqueued notice across a failed follow-up GET', async () => {
    let getCall = 0
    const followUpGet = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        return Promise.resolve(json({ disposition: 'overflowed', overflow_id: 'ovf-1' }))
      }
      getCall += 1
      if (getCall === 1) return Promise.resolve(json({ quarantined: [row()] }))
      return followUpGet.promise
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Real report destroyed during spike.' },
    })
    fireEvent.click(container.querySelector(`#readmit-${QID_1}`)!)
    const confirmBtn = within(container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
      name: /Confirm: put it back/,
    })
    await act(async () => {
      fireEvent.click(confirmBtn)
    })

    // While follow-up GET is still in flight: .qqueued is shown and stale row MUST NOT render beneath it!
    expect(getCall).toBe(2)
    expect(container.querySelector('.qqueued')).toBeTruthy()
    expect(container.querySelector('.esccard')).toBeNull()
    expect(container.querySelector(`#put-${QID_1}`)).toBeNull()
    expect(container.querySelector('.esccalm')).toBeNull()

    // Follow-up GET fails with 500 -> BOTH .escrefused admission AND .qqueued notice are preserved (never calm!)
    await act(async () => {
      followUpGet.resolve(json({ detail: 'database momentarily busy' }, 500))
    })
    await waitFor(() => expect(container.querySelectorAll('.escrefused')).toHaveLength(2))
    expect(container.querySelector('.qqueued')?.textContent).toContain('it went back into the queue, not onto the desk')
    expect(container.textContent).toContain('what the machine destroyed could not be read from this seat')
    expect(container.textContent).toContain('database momentarily busy')
    expect(container.querySelector('.esccard')).toBeNull()
    expect(container.querySelector('.esccalm')).toBeNull()
  })
})

describe('strict wire validation — malformed GET /api/console/quarantine rows fail closed', () => {
  it.each([
    ['null row entry', [null]],
    ['array row entry', [[]]],
    ['missing quarantine_id', [{ ...row(), quarantine_id: undefined }]],
    ['blank quarantine_id', [row({ quarantine_id: '   ' })]],
    ['invisible ZWSP quarantine_id', [row({ quarantine_id: '\u200b' })]],
    ['single-dot quarantine_id (.)', [row({ quarantine_id: '.' })]],
    ['path-traversal quarantine_id (..)', [row({ quarantine_id: '..' })]],
    ['slash in quarantine_id', [row({ quarantine_id: 'a/b' })]],
    ['backslash in quarantine_id', [row({ quarantine_id: 'a\\b' })]],
    ['whitespace inside quarantine_id', [row({ quarantine_id: 'q 1' })]],
    ['tab inside quarantine_id', [row({ quarantine_id: 'q\t1' })]],
    ['C0 control in quarantine_id', [row({ quarantine_id: 'q\u00071' })]],
    ['C1 control in quarantine_id', [row({ quarantine_id: 'q\u00851' })]],
    ['embedded ZWSP in quarantine_id', [row({ quarantine_id: 'q\u200b1' })]],
    ['embedded word-joiner in quarantine_id', [row({ quarantine_id: 'q\u20601' })]],
    ['embedded soft-hyphen in quarantine_id', [row({ quarantine_id: 'q\u00ad1' })]],
    ['embedded Braille-blank in quarantine_id', [row({ quarantine_id: 'q\u28001' })]],
    ['embedded BOM in quarantine_id', [row({ quarantine_id: 'q\ufeff1' })]],
    ['embedded CGJ in quarantine_id', [row({ quarantine_id: 'q\u034f1' })]],
    ['query char in quarantine_id', [row({ quarantine_id: 'q?x=1' })]],
    ['hash char in quarantine_id', [row({ quarantine_id: 'q#z' })]],
    ['percent char in quarantine_id', [row({ quarantine_id: 'q%2f1' })]],
    ['duplicate quarantine_id', [row({ quarantine_id: QID_1 }), row({ quarantine_id: QID_1 })]],
    ['non-string reason', [{ ...row(), reason: 42 }]],
    ['blank reason', [row({ reason: '   ' })]],
    ['invisible Braille Blank reason', [row({ reason: '\u2800' })]],
    ['non-string quarantined_at', [{ ...row(), quarantined_at: 12345 }]],
    ['unparseable quarantined_at', [row({ quarantined_at: 'not-a-timestamp' })]],
    ['non-boolean readmittable (string)', [{ ...row(), readmittable: 'true' }]],
    ['non-boolean readmittable (missing)', [{ ...row(), readmittable: undefined }]],
    ['non-string source', [{ ...row(), source: 123 }]],
    ['non-string claimed_channel', [{ ...row(), claimed_channel: { ch: 'sms' } }]],
    ['invisible ZWSP claimed_channel', [row({ claimed_channel: '\u200b' })]],
    ['non-string claimed_tier', [{ ...row(), claimed_tier: true }]],
    ['non-string claimed_lane', [{ ...row(), claimed_lane: ['tripwire_lexicon'] }]],
  ])('refuses the read cleanly on malformed row (%s)', async (_label, badList) => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(json({ quarantined: badList }))

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector('.escrefused')).toBeTruthy())
    expect(container.querySelector('.escrefused')!.textContent).toContain('the read answered with no record')
    expect(container.querySelector('.esccard')).toBeNull()
    expect(container.querySelector('.esccalm')).toBeNull()
  })

  it('P1-1: encodes valid non-alphanumeric quarantine_id in POST route and keeps intact ARIA IDREFs', async () => {
    const specialId = 'q+1:a'
    const postUrls: string[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        postUrls.push(url)
        return json({ disposition: 'admitted' })
      }
      return json({ quarantined: [row({ quarantine_id: specialId })] })
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector('.esccard')).toBeTruthy())

    const input = container.querySelector('.reasonin') as HTMLInputElement
    const holdBtn = container.querySelector('.signhold') as HTMLButtonElement
    // Every space-separated token in aria-labelledby / aria-describedby resolves to a real element
    for (const el of [input, holdBtn]) {
      for (const attr of ['aria-labelledby', 'aria-describedby']) {
        const tokens = (el.getAttribute(attr) ?? '').trim().split(/\s+/).filter(Boolean)
        expect(tokens.length).toBeGreaterThan(0)
        for (const id of tokens) {
          expect(document.getElementById(id), `${attr} token ${id}`).toBeTruthy()
        }
      }
    }

    fireEvent.change(input, { target: { value: 'Verified special ID.' } })
    fireEvent.click(holdBtn)
    const confirmBtn = within(container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
      name: /Confirm: put it back/,
    })
    fireEvent.click(confirmBtn)
    await waitFor(() => expect(postUrls).toEqual(['/api/console/quarantine/q%2B1%3Aa/readmit']))
  })
})

describe('round-2 hardening — P1-2..P1-7, P2-1, P2-2, R2-F2, R2-F3', () => {
  it('P1-2: direct seatA -> seatB switch while seatA POST settles 200 OK or 401 never wipes seatB draft/confirmstep or calls SessionEnds', async () => {
    for (const outcome of ['200', '401'] as const) {
      const pending: Array<(r: Response) => void> = []
      const sessionAsked = vi.fn()
      let getCount = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
        if (init?.method === 'POST') {
          return new Promise<Response>((res) => { pending.push(res) })
        }
        getCount += 1
        return Promise.resolve(json({ quarantined: [row()] }))
      })

      const view = render(
        <SessionEnds.Provider value={sessionAsked}>
          <main className="console"><Quarantine seat={SEAT_A} /></main>
        </SessionEnds.Provider>,
      )
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())

      fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'SEAT_A draft before switch.' },
      })
      fireEvent.click(view.container.querySelector(`#readmit-${QID_1}`)!)
      const confirmA = within(view.container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
        name: /Confirm: put it back/,
      })
      fireEvent.click(confirmA)
      expect(pending).toHaveLength(1)

      // Direct prop switch SEAT_A -> SEAT_B while SEAT_A's POST is still pending
      view.rerender(
        <SessionEnds.Provider value={sessionAsked}>
          <main className="console"><Quarantine seat={SEAT_B} /></main>
        </SessionEnds.Provider>,
      )
      await waitFor(() => expect(getCount).toBe(2))
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())

      const inputB = view.container.querySelector(`#put-${QID_1}`) as HTMLInputElement
      const holdB = view.container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
      fireEvent.change(inputB, { target: { value: 'SEAT_B active draft.' } })
      fireEvent.keyDown(holdB, { key: 'Enter' })
      const stepB = view.container.querySelector('.confirmstep') as HTMLElement
      expect(stepB).toBeTruthy()
      const getsBeforeSettle = getCount

      await act(async () => {
        if (outcome === '200') {
          pending[0](json({ disposition: 'overflowed', overflow_id: 'ovf-stale' }, 200))
        } else {
          pending[0](json({ detail: 'seat A session expired' }, 401))
        }
      })

      expect(sessionAsked, `outcome=${outcome}: SessionEnds must not fire for SEAT_B`).not.toHaveBeenCalled()
      expect(inputB.value, `outcome=${outcome}: SEAT_B draft preserved`).toBe('SEAT_B active draft.')
      expect(view.container.querySelector('.confirmstep'), `outcome=${outcome}: SEAT_B confirmstep stays open`).toBe(stepB)
      expect(view.container.querySelector('.qqueued'), `outcome=${outcome}: no stale overflow banner`).toBeNull()
      expect(view.container.querySelector('.escact .refused'), `outcome=${outcome}: no stale refusal`).toBeNull()
      expect(getCount, `outcome=${outcome}: no stale re-read`).toBe(getsBeforeSettle)

      view.unmount()
      vi.restoreAllMocks()
    }
  })

  it('P1-3: touch drag-off under implicit capture, >4px rect shift (pointerMove & commit), touchCancel, and contextMenu cancel hold and suppress trailing click', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'kept standing' }, 409)
      }
      return json({ quarantined: [row()] })
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const activeWin = { pointerup: 0, pointercancel: 0 }
    const origWinAdd = window.addEventListener.bind(window)
    const origWinRem = window.removeEventListener.bind(window)
    vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
      if (type === 'pointerup' || type === 'pointercancel') activeWin[type] += 1
      return origWinAdd(type, listener, options)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
      if (type === 'pointerup' || type === 'pointercancel') activeWin[type] -= 1
      return origWinRem(type, listener, options)
    })

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking touch drag-off and shift guards.' },
    })

    let box = { left: 100, top: 200, right: 300, bottom: 248, width: 200, height: 48 }
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockImplementation(() => ({
      ...box,
      x: box.left,
      y: box.top,
      toJSON: () => ({}),
    }))

    // 1. Touch drag-off via pointerMove outside button rect (no pointerLeave fired under implicit capture)
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 1, clientX: 150, clientY: 220 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    // Staying inside rect keeps hold active
    fireEvent.pointerMove(holdBtn, { isPrimary: true, pointerId: 1, clientX: 200, clientY: 225 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    // Dragging outside rect cancels hold and suppresses trailing pointerUp + click
    fireEvent.pointerMove(holdBtn, { isPrimary: true, pointerId: 1, clientX: 350, clientY: 225 })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 1 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(0)
    expect(activeWin).toEqual({ pointerup: 0, pointercancel: 0 })

    // 2. Layout shift >4px detected on pointerMove
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 1, clientX: 150, clientY: 220 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    box = { ...box, top: 210, bottom: 258 }
    fireEvent.pointerMove(holdBtn, { isPrimary: true, pointerId: 1, clientX: 150, clientY: 225 })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 1 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(0)

    // 3. Layout shift >4px with NO pointerMove caught at commit()
    box = { left: 100, top: 200, right: 300, bottom: 248, width: 200, height: 48 }
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 1, clientX: 150, clientY: 220 })
    box = { ...box, top: 212, bottom: 260 }
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(0)
    expect(holdBtn.classList.contains('holding')).toBe(false)
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 1 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(activeWin).toEqual({ pointerup: 0, pointercancel: 0 })

    // 4. touchCancel during active hold cancels timer, leaks zero window listeners, suppresses trailing click
    box = { left: 100, top: 200, right: 300, bottom: 248, width: 200, height: 48 }
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 1, clientX: 150, clientY: 220 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    fireEvent.touchCancel(holdBtn)
    expect(holdBtn.classList.contains('holding')).toBe(false)
    expect(activeWin).toEqual({ pointerup: 0, pointercancel: 0 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(0)

    // Fresh tap immediately opens .confirmstep after touchCancel
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 3, clientX: 150, clientY: 220 })
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 3 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 5. contextMenu while idle is NOT prevented; during active hold IS prevented, cancels hold, suppresses trailing click
    const idleCtx = new MouseEvent('contextmenu', { bubbles: true, cancelable: true })
    holdBtn.dispatchEvent(idleCtx)
    expect(idleCtx.defaultPrevented).toBe(false)

    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 4, clientX: 150, clientY: 220 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    const activeCtx = new MouseEvent('contextmenu', { bubbles: true, cancelable: true })
    act(() => { holdBtn.dispatchEvent(activeCtx) })
    expect(activeCtx.defaultPrevented).toBe(true)
    expect(holdBtn.classList.contains('holding')).toBe(false)
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 4 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(0)
    expect(activeWin).toEqual({ pointerup: 0, pointercancel: 0 })
  })

  it('P1-4: onBlur during active pointer hold arms held-watcher so pointerUp + trailing click never opens .confirmstep', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return json({ disposition: 'admitted' })
      }
      return json({ quarantined: [row()] })
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking blur during active pointer hold.' },
    })

    holdBtn.focus()
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 1 })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.blur(holdBtn)
    expect(holdBtn.classList.contains('holding')).toBe(false)
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 1 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(0)

    // Subsequent deliberate click opens .confirmstep cleanly
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('P1-5: ignores isPrimary=false on pointerDown and filters pointerId on active hold and armed commit watcher', async () => {
    const replies: Array<ReturnType<typeof deferred<Response>>> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        const d = deferred<Response>()
        replies.push(d)
        return d.promise
      }
      return Promise.resolve(json({ quarantined: [row()] }))
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking primary and pointerId isolation.' },
    })
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockReturnValue({
      left: 100, top: 200, right: 300, bottom: 248, width: 200, height: 48, x: 100, y: 200, toJSON: () => ({}),
    })

    // Non-primary pointer never arms hold
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: false, pointerId: 2 })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(replies).toHaveLength(0)

    // Primary pointer 1 starts hold; secondary pointer 2 events cannot cancel hold
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 1, clientX: 150, clientY: 220 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    fireEvent.pointerMove(holdBtn, { pointerId: 2, clientX: 999, clientY: 999 })
    fireEvent.pointerLeave(holdBtn, { pointerId: 2 })
    fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 2 })
    fireEvent.pointerCancel(holdBtn, { pointerId: 2 })
    expect(holdBtn.classList.contains('holding')).toBe(true)

    // Hold commits at HOLD_MS and arms commit watcher for pointer 1
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(replies).toHaveLength(1)
    await act(async () => {
      replies[0].resolve(json({ detail: 'refused for multi-touch test' }, 409))
    })
    expect(holdBtn.disabled).toBe(false)

    // Secondary pointer 2 lifting MUST NOT disarm watcher for pointer 1
    fireEvent.pointerUp(window, { button: 0, pointerId: 2 })
    // Now primary pointer 1 lifts on btn -> trailing click MUST STILL be suppressed!
    fireEvent.pointerUp(holdBtn, { button: 0, pointerId: 1 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Subsequent fresh click opens .confirmstep cleanly
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('P1-6 + R2-F3: suppresses delayed 250ms mobile compatibility click after release, recovers immediately on fresh tap or >450ms bare click, and detaches watcher cleanly on visibilitychange/pagehide', async () => {
    const replies: Array<ReturnType<typeof deferred<Response>>> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        const d = deferred<Response>()
        replies.push(d)
        return d.promise
      }
      return Promise.resolve(json({ quarantined: [row()] }))
    })

    const activeWin = new Map<string, number>()
    const activeDoc = new Map<string, number>()
    const origWinAdd = window.addEventListener.bind(window)
    const origWinRem = window.removeEventListener.bind(window)
    const origDocAdd = document.addEventListener.bind(document)
    const origDocRem = document.removeEventListener.bind(document)
    vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
      activeWin.set(type, (activeWin.get(type) ?? 0) + 1)
      return origWinAdd(type, listener, options)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
      activeWin.set(type, (activeWin.get(type) ?? 0) - 1)
      return origWinRem(type, listener, options)
    })
    vi.spyOn(document, 'addEventListener').mockImplementation((type, listener, options) => {
      activeDoc.set(type, (activeDoc.get(type) ?? 0) + 1)
      return origDocAdd(type, listener, options)
    })
    vi.spyOn(document, 'removeEventListener').mockImplementation((type, listener, options) => {
      activeDoc.set(type, (activeDoc.get(type) ?? 0) - 1)
      return origDocRem(type, listener, options)
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking 450ms window and R2-F3 teardown.' },
    })

    // 1. Delayed 250ms mobile touch compatibility click is suppressed (even after rAF frames!)
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 1 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    await act(async () => { replies[0].resolve(json({ detail: 'refused 1' }, 409)) })
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 1 })
    await act(async () => { await vi.advanceTimersByTimeAsync(250) })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Next fresh bare click opens .confirmstep immediately
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 2. When no compatibility click arrives, fresh tap within 100ms works immediately
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 2 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    await act(async () => { replies[1].resolve(json({ detail: 'refused 2' }, 409)) })
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 2 })
    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 3 })
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 3 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 3. After >450ms with no trailing click, bare assistive click opens .confirmstep
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 4 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    await act(async () => { replies[2].resolve(json({ detail: 'refused 3' }, 409)) })
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 4 })
    await act(async () => { await vi.advanceTimersByTimeAsync(460) })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 4. R2-F3: visibilitychange (hidden) while pointer-committed POST is in flight detaches ALL watcher listeners cleanly
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 5 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(activeWin.get('pointerup')).toBe(1)
    expect(activeWin.get('pointercancel')).toBe(1)
    expect(activeDoc.get('visibilitychange')).toBe(1)
    expect(activeWin.get('pagehide')).toBe(1)
    act(() => {
      Object.defineProperty(document, 'hidden', { value: true, configurable: true })
      document.dispatchEvent(new Event('visibilitychange'))
      Object.defineProperty(document, 'hidden', { value: false, configurable: true })
    })
    expect(activeWin.get('pointerup')).toBe(0)
    expect(activeWin.get('pointercancel')).toBe(0)
    expect(activeDoc.get('visibilitychange')).toBe(0)
    expect(activeWin.get('pagehide')).toBe(0)
    await act(async () => { replies[3].resolve(json({ detail: 'refused 4' }, 409)) })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 5. R2-F3: pagehide while pointer-committed POST is in flight also detaches ALL watcher listeners cleanly
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 6 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(activeWin.get('pointerup')).toBe(1)
    act(() => { window.dispatchEvent(new Event('pagehide')) })
    expect(activeWin.get('pointerup')).toBe(0)
    expect(activeWin.get('pointercancel')).toBe(0)
    expect(activeDoc.get('visibilitychange')).toBe(0)
    expect(activeWin.get('pagehide')).toBe(0)
    await act(async () => { replies[4].resolve(json({ detail: 'refused 5' }, 409)) })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('P1-7: openStep clears orphaned pointer watcher; Space keydown/keyup always preventDefault; stray Space keyup does not cancel active pointer hold', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'kept standing' }, 409)
      }
      return json({ quarantined: [row()] })
    })

    const activePtr = { pointerup: 0, pointercancel: 0 }
    const origWinAdd = window.addEventListener.bind(window)
    const origWinRem = window.removeEventListener.bind(window)
    vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
      if (type === 'pointerup' || type === 'pointercancel') activePtr[type] += 1
      return origWinAdd(type, listener, options)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
      if (type === 'pointerup' || type === 'pointercancel') activePtr[type] -= 1
      return origWinRem(type, listener, options)
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking openStep watcher cleanup and Space parity.' },
    })

    // 1. Orphaned off-window pointer watcher cleared when Enter opens .confirmstep
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 1 })
    fireEvent.pointerLeave(holdBtn, { isPrimary: true, pointerId: 1 })
    expect(activePtr).toEqual({ pointerup: 1, pointercancel: 1 })
    // User releases off-window (no pointerup delivered), then presses Enter -> Escape
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    expect(activePtr).toEqual({ pointerup: 0, pointercancel: 1 })
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(activePtr).toEqual({ pointerup: 0, pointercancel: 0 })
    // Next bare click must NOT be swallowed by orphaned held flag
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })

    // 2. Modified Space keydown AND Space keyup are preventDefault-ed without arming hold
    for (const mods of [
      { shiftKey: true },
      { ctrlKey: true },
      { metaKey: true },
      { altKey: true },
    ]) {
      const kd = new KeyboardEvent('keydown', { key: ' ', bubbles: true, cancelable: true, ...mods })
      holdBtn.dispatchEvent(kd)
      expect(kd.defaultPrevented, `keydown ${JSON.stringify(mods)}`).toBe(true)
      expect(holdBtn.classList.contains('holding')).toBe(false)
    }
    const ku = new KeyboardEvent('keyup', { key: ' ', bubbles: true, cancelable: true })
    holdBtn.dispatchEvent(ku)
    expect(ku.defaultPrevented).toBe(true)

    // 3. Stray Space keyup during active pointer hold does NOT cancel the pointer hold
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 2 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    const strayKu = new KeyboardEvent('keyup', { key: ' ', bubbles: true, cancelable: true })
    act(() => { holdBtn.dispatchEvent(strayKu) })
    expect(strayKu.defaultPrevented).toBe(true)
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(1)
  })

  it.each([
    ['empty Error', new Error('')],
    ['ZWSP Error', new Error('\u200b')],
  ])('P2-1: blank/invisible fetch rejection (%s) on GET and POST falls back to visible ratified sentence', async (_label, err) => {
    // 1. GET rejection
    vi.spyOn(globalThis, 'fetch').mockRejectedValueOnce(err)
    const getView = render(<main className="console"><Quarantine seat={SEAT_A} /></main>)
    await waitFor(() => expect(getView.container.querySelector('.escrefused')).toBeTruthy())
    expect(getView.container.querySelector('.escrefused')!.textContent).toContain('the read answered with no record')
    expect(getView.container.querySelector('.esccalm')).toBeNull()
    getView.unmount()

    // 2. POST rejection
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return Promise.reject(err)
      return Promise.resolve(json({ quarantined: [row()] }))
    })
    const { container } = render(<main className="console"><Quarantine seat={SEAT_A} /></main>)
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking blank rejection fallback.' },
    })
    fireEvent.click(container.querySelector(`#readmit-${QID_1}`)!)
    fireEvent.click(within(container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
      name: /Confirm: put it back/,
    }))
    await waitFor(() => expect(container.querySelector('.escact .refused')).toBeTruthy())
    expect(container.querySelector('.escact .refused')!.textContent).toContain('the read answered with no record')
  })

  it('P2-2: direct seatA -> seatB prop switch clears stale data, refused, and queued and re-reads even when done is unchanged', async () => {
    let getCall = 0
    const seatBGet = deferred<Response>()
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        return Promise.resolve(json({ disposition: 'overflowed', overflow_id: 'ovf-a' }))
      }
      getCall += 1
      if (getCall === 1) return Promise.resolve(json({ quarantined: [row({ quarantine_id: QID_1 })] }))
      if (getCall === 2) return Promise.resolve(json({ detail: 'seat A read failed' }, 500))
      return seatBGet.promise
    })

    const view = render(<main className="console"><Quarantine seat={SEAT_A} /></main>)
    await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    // Trigger overflowed + failed re-read on SEAT_A so BOTH .qqueued and .escrefused stand
    fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Triggering overflowed notice on SEAT_A.' },
    })
    fireEvent.click(view.container.querySelector(`#readmit-${QID_1}`)!)
    fireEvent.click(within(view.container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
      name: /Confirm: put it back/,
    }))
    await waitFor(() => expect(view.container.querySelectorAll('.escrefused')).toHaveLength(2))
    expect(view.container.querySelector('.qqueued')).toBeTruthy()
    expect(getCall).toBe(2)

    // Direct prop switch SEAT_A -> SEAT_B (done unchanged!) clears refused + queued and fires fresh GET #3
    view.rerender(<main className="console"><Quarantine seat={SEAT_B} /></main>)
    expect(getCall).toBe(3)
    expect(view.container.querySelector('.escrefused')).toBeNull()
    expect(view.container.querySelector('.qqueued')).toBeNull()
    expect(view.container.querySelector('.esccard')).toBeNull()

    await act(async () => {
      seatBGet.resolve(json({ quarantined: [row({ quarantine_id: QID_2, reason: 'seat B fresh row' })] }))
    })
    await waitFor(() => expect(view.container.querySelector(`#put-${QID_2}`)).toBeTruthy())
    expect(view.container.textContent).toContain('seat B fresh row')
    expect(view.container.querySelector('.qqueued')).toBeNull()
    expect(view.container.querySelector('.escrefused')).toBeNull()
  })

  it('R2-F2: navigating away and back inside SeatMemoryScope preserves .qqueued across a 500 follow-up re-read (both unmounted-settlement and mounted-settlement timings)', async () => {
    // Timing A: POST settles disposition=overflowed while unmounted, Mount #2 GET returns 500
    {
      const postA = deferred<Response>()
      let getCall = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
        if (init?.method === 'POST') return postA.promise
        getCall += 1
        if (getCall === 1) return Promise.resolve(json({ quarantined: [row()] }))
        return Promise.resolve(json({ detail: 'mount 2 transient 500' }, 500))
      })

      const view = render(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A}><Quarantine seat={SEAT_A} /></SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
      fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'Timing A overflowed across unmount.' },
      })
      fireEvent.click(view.container.querySelector(`#readmit-${QID_1}`)!)
      fireEvent.click(within(view.container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
        name: /Confirm: put it back/,
      }))

      // Navigate away (/emergency-help -> Quarantine unmounts while SeatMemoryScope stays mounted)
      view.rerender(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A}><div data-testid="away" /></SeatHost>
        </SeatMemoryScope>,
      )
      await act(async () => {
        postA.resolve(json({ disposition: 'overflowed', overflow_id: 'ovf-a' }))
      })

      // Navigate back -> Mount #2 GET returns 500, .qqueued MUST still stand beside .escrefused!
      view.rerender(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A}><Quarantine seat={SEAT_A} /></SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(view.container.querySelectorAll('.escrefused')).toHaveLength(2))
      expect(view.container.querySelector('.qqueued')?.textContent).toContain('it went back into the queue, not onto the desk')
      expect(view.container.textContent).toContain('mount 2 transient 500')
      expect(view.container.querySelector('.esccard')).toBeNull()
      expect(view.container.querySelector('.esccalm')).toBeNull()
      view.unmount()
      vi.restoreAllMocks()
    }

    // Timing B: Mount #2 remounts while POST is still pending (GET #2 succeeds with row),
    // then Mount #1 POST settles disposition=overflowed, and Mount #2's follow-up GET #3 fails 500
    {
      const postB = deferred<Response>()
      let getCall = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
        if (init?.method === 'POST') return postB.promise
        getCall += 1
        if (getCall <= 2) return Promise.resolve(json({ quarantined: [row()] }))
        return Promise.resolve(json({ detail: 'follow-up 500 on mount 2' }, 500))
      })

      const view = render(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A}><Quarantine seat={SEAT_A} /></SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
      fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'Timing B overflowed after remount.' },
      })
      fireEvent.click(view.container.querySelector(`#readmit-${QID_1}`)!)
      fireEvent.click(within(view.container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
        name: /Confirm: put it back/,
      }))

      // Unmount and remount while POST is still in flight
      view.rerender(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A}><div data-testid="away" /></SeatHost>
        </SeatMemoryScope>,
      )
      view.rerender(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A}><Quarantine seat={SEAT_A} /></SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect((view.container.querySelector(`#put-${QID_1}`) as HTMLInputElement | null)?.disabled).toBe(true))

      await act(async () => {
        postB.resolve(json({ disposition: 'overflowed', overflow_id: 'ovf-b' }))
      })
      await waitFor(() => expect(view.container.querySelectorAll('.escrefused')).toHaveLength(2))
      expect(view.container.querySelector('.qqueued')?.textContent).toContain('it went back into the queue, not onto the desk')
      expect(view.container.textContent).toContain('follow-up 500 on mount 2')
      expect(view.container.querySelector('.esccard')).toBeNull()
      expect(view.container.querySelector('.esccalm')).toBeNull()
    }
  })

  it('R3-confirmstep: right-click blur, drag-abort focus recovery, drag-outside dismissal, touch pointerUp->blur->click Confirm, pointercancel, window blur, and outside pointerdown/focusin/Escape all behave cleanly with zero leaked listeners', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ detail: 'kept standing for confirmstep probe' }, 409)
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })

    const activeWin = new Map<string, number>()
    const activeDoc = new Map<string, number>()
    const origWinAdd = window.addEventListener.bind(window)
    const origWinRem = window.removeEventListener.bind(window)
    const origDocAdd = document.addEventListener.bind(document)
    const origDocRem = document.removeEventListener.bind(document)
    vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
      activeWin.set(type, (activeWin.get(type) ?? 0) + 1)
      return origWinAdd(type, listener, options)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
      activeWin.set(type, (activeWin.get(type) ?? 0) - 1)
      return origWinRem(type, listener, options)
    })
    vi.spyOn(document, 'addEventListener').mockImplementation((type, listener, options) => {
      activeDoc.set(type, (activeDoc.get(type) ?? 0) + 1)
      return origDocAdd(type, listener, options)
    })
    vi.spyOn(document, 'removeEventListener').mockImplementation((type, listener, options) => {
      activeDoc.set(type, (activeDoc.get(type) ?? 0) - 1)
      return origDocRem(type, listener, options)
    })

    const assertZeroStepListeners = (label: string) => {
      for (const evt of ['pointerup', 'mouseup', 'pointercancel', 'blur', 'pointerdown', 'keydown', 'popstate', 'pagehide']) {
        expect(activeWin.get(evt) ?? 0, `${label}: window.${evt}`).toBe(0)
      }
      expect(activeDoc.get('focusin') ?? 0, `${label}: document.focusin`).toBe(0)
    }

    const { container } = render(
      <div>
        <button type="button" id="outside-peer">Outside peer</button>
        <main className="console"><Quarantine seat={SEAT_A} /></main>
      </div>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    const outsidePeer = container.querySelector('#outside-peer') as HTMLButtonElement
    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking R3 confirmstep hardening.' },
    })

    // 1. Right-click inside .confirmstep followed by blur dismisses .confirmstep
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step1 = container.querySelector('.confirmstep') as HTMLElement
    const confirm1 = within(step1).getByRole('button', { name: /Confirm: put it back/ })
    fireEvent.pointerDown(confirm1, { button: 2, isPrimary: true, pointerId: 1, pointerType: 'mouse' })
    fireEvent.mouseDown(confirm1, { button: 2 })
    fireEvent.blur(step1, { relatedTarget: null })
    expect(container.querySelector('.confirmstep')).toBeNull()
    assertZeroStepListeners('right-click blur')

    // 2. Drag-abort onto <small> inside .confirmstep recovers focus onto .confirmstep so Escape still works
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step2 = container.querySelector('.confirmstep') as HTMLElement
    const confirm2 = within(step2).getByRole('button', { name: /Confirm: put it back/ })
    const small2 = step2.querySelector('small') as HTMLElement
    fireEvent.pointerDown(confirm2, { button: 0, isPrimary: true, pointerId: 2, pointerType: 'mouse' })
    fireEvent.mouseDown(confirm2, { button: 0 })
    step2.blur()
    expect(document.activeElement).toBe(document.body)
    expect(container.querySelector('.confirmstep')).toBe(step2)
    fireEvent.pointerUp(small2, { button: 0, isPrimary: true, pointerId: 2, pointerType: 'mouse' })
    fireEvent.mouseUp(small2, { button: 0 })
    await act(async () => { await Promise.resolve() })
    expect(container.querySelector('.confirmstep')).toBe(step2)
    expect(document.activeElement).toBe(step2)
    fireEvent.keyDown(step2, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(holdBtn)
    assertZeroStepListeners('drag-abort inside step')

    // 3. Drag-outside .confirmstep dismisses .confirmstep on microtask release
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step3 = container.querySelector('.confirmstep') as HTMLElement
    const confirm3 = within(step3).getByRole('button', { name: /Confirm: put it back/ })
    fireEvent.pointerDown(confirm3, { button: 0, isPrimary: true, pointerId: 3, pointerType: 'mouse' })
    fireEvent.mouseDown(confirm3, { button: 0 })
    step3.blur()
    fireEvent.pointerUp(document.body, { button: 0, isPrimary: true, pointerId: 3, pointerType: 'mouse' })
    fireEvent.mouseUp(document.body, { button: 0 })
    await act(async () => { await Promise.resolve() })
    expect(container.querySelector('.confirmstep')).toBeNull()
    assertZeroStepListeners('drag-outside step')

    // 4. Touch sequence pointerDown -> pointerUp -> blur(null) -> click on Confirm still commits
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step4 = container.querySelector('.confirmstep') as HTMLElement
    const confirm4 = within(step4).getByRole('button', { name: /Confirm: put it back/ })
    fireEvent.pointerDown(confirm4, { button: 0, isPrimary: true, pointerId: 4, pointerType: 'touch' })
    fireEvent.pointerUp(confirm4, { button: 0, isPrimary: true, pointerId: 4, pointerType: 'touch' })
    fireEvent.blur(step4, { relatedTarget: null })
    expect(confirm4.isConnected, 'Confirm must stay mounted after touch pointerUp -> blur(null)').toBe(true)
    fireEvent.click(confirm4)
    await waitFor(() => expect(posts).toHaveLength(1))
    await waitFor(() => expect(container.querySelector('.confirmstep')).toBeNull())
    expect(posts[0]).toEqual({
      url: `/api/console/quarantine/${QID_1}/readmit`,
      body: { reason: 'Checking R3 confirmstep hardening.' },
    })
    assertZeroStepListeners('touch confirm commit')

    // 5. pointercancel closes .confirmstep cleanly
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step5 = container.querySelector('.confirmstep') as HTMLElement
    const confirm5 = within(step5).getByRole('button', { name: /Confirm: put it back/ })
    fireEvent.pointerDown(confirm5, { button: 0, isPrimary: true, pointerId: 5, pointerType: 'touch' })
    fireEvent.pointerCancel(window, { isPrimary: true, pointerId: 5, pointerType: 'touch' })
    expect(container.querySelector('.confirmstep')).toBeNull()
    assertZeroStepListeners('pointercancel')

    // 6. window blur closes .confirmstep cleanly
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    act(() => { window.dispatchEvent(new Event('blur')) })
    expect(container.querySelector('.confirmstep')).toBeNull()
    assertZeroStepListeners('window blur')

    // 7. Outside capture pointerdown, document focusin, and window Escape dismiss .confirmstep cleanly
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    fireEvent.pointerDown(outsidePeer, { button: 0, isPrimary: true, pointerId: 6 })
    expect(container.querySelector('.confirmstep')).toBeNull()
    assertZeroStepListeners('outside pointerdown')

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    act(() => { outsidePeer.focus() })
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(outsidePeer)
    assertZeroStepListeners('outside focusin')

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const stepEsc = container.querySelector('.confirmstep') as HTMLElement
    fireEvent.pointerDown(stepEsc, { button: 0, isPrimary: true, pointerId: 7 })
    stepEsc.blur()
    expect(document.activeElement).toBe(document.body)
    fireEvent.keyDown(window, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(holdBtn)
    assertZeroStepListeners('window Escape')
  })

  it('R3-parity: off-button window touchcancel/pointermove, Space-hold isolation, modified clicks, >=250ms aborted hold click suppression, collapsed-rect commit fail-closed, hidden-tab confirmstep dismissal, and standalone ABA in-flight isolation', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push({ url: String(input), body: JSON.parse(String(init.body)) })
        return json({ detail: 'standing for R3 parity probe' }, 409)
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })

    const { container, unmount } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking R3 parity hardening.' },
    })

    let box: { left: number; top: number; right: number; bottom: number; width: number; height: number } = {
      left: 100, top: 200, right: 300, bottom: 248, width: 200, height: 48,
    }
    vi.spyOn(holdBtn, 'getBoundingClientRect').mockImplementation(() => ({
      ...box, x: box.left, y: box.top, toJSON: () => ({}),
    }))

    // 1. Off-button window touchcancel aborts pointer hold; stray touchcancel & pointermove never abort Space hold
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 71, pointerType: 'touch', clientX: 150, clientY: 220 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    act(() => { window.dispatchEvent(new Event('touchcancel')) })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Off-button window pointermove outside rect aborts pointer hold
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 72, pointerType: 'mouse', clientX: 150, clientY: 220 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    fireEvent.pointerMove(document.body, { isPrimary: true, pointerId: 72, pointerType: 'mouse', clientX: 500, clientY: 500 })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    fireEvent.pointerUp(document.body, { button: 0, isPrimary: true, pointerId: 72, pointerType: 'mouse' })

    // Stray touchcancel + pointermove during Space hold do NOT abort Space hold
    fireEvent.keyDown(holdBtn, { key: ' ' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    act(() => { window.dispatchEvent(new Event('touchcancel')) })
    fireEvent.pointerMove(document.body, { isPrimary: true, pointerId: 73, pointerType: 'touch', clientX: 500, clientY: 500 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    fireEvent.keyUp(holdBtn, { key: ' ' })
    expect(holdBtn.classList.contains('holding')).toBe(false)

    // 2. Modified clicks on Hold button and Confirm button are rejected
    for (const mods of [{ ctrlKey: true }, { altKey: true }, { metaKey: true }, { shiftKey: true }]) {
      fireEvent.click(holdBtn, mods)
      expect(container.querySelector('.confirmstep'), `hold modified ${JSON.stringify(mods)}`).toBeNull()
    }
    fireEvent.click(holdBtn)
    const modStep = container.querySelector('.confirmstep') as HTMLElement
    const modConfirm = within(modStep).getByRole('button', { name: /Confirm: put it back/ })
    for (const mods of [{ ctrlKey: true }, { altKey: true }, { metaKey: true }, { shiftKey: true }]) {
      fireEvent.click(modConfirm, mods)
    }
    expect(posts).toHaveLength(0)

    // 3. visibilitychange (hidden) dismisses open .confirmstep cleanly
    act(() => {
      Object.defineProperty(document, 'hidden', { value: true, configurable: true })
      document.dispatchEvent(new Event('visibilitychange'))
      Object.defineProperty(document, 'hidden', { value: false, configurable: true })
    })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 4. Aborted >=250ms mid-hold release on button suppresses trailing click; short <250ms tap still opens .confirmstep
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 74, pointerType: 'mouse', clientX: 150, clientY: 220 })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 74, pointerType: 'mouse' })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 75, pointerType: 'mouse', clientX: 150, clientY: 220 })
    await act(async () => { await vi.advanceTimersByTimeAsync(50) })
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 75, pointerType: 'mouse' })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // 5. Button rect collapsing to 0x0 (hidden) before HOLD_MS fails closed at commit()
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 76, pointerType: 'mouse', clientX: 150, clientY: 220 })
    box = { left: 0, top: 0, right: 0, bottom: 0, width: 0, height: 0 }
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toHaveLength(0)
    expect(holdBtn.classList.contains('holding')).toBe(false)
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 76, pointerType: 'mouse' })

    unmount()
    vi.useRealTimers()
    vi.useFakeTimers({ toFake: ['Date'] })
    vi.setSystemTime(NOW)
    vi.restoreAllMocks()

    // 6. Standalone <Quarantine> (no SeatMemoryScope) tracks per-seat in-flight across SEAT_A -> SEAT_B -> SEAT_A
    const postA = deferred<Response>()
    let items: Quarantined[] = [row()]
    let getCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return postA.promise
      getCount += 1
      return Promise.resolve(json({ quarantined: items } satisfies OpenQuarantine))
    })

    const standalone = render(<main className="console"><Quarantine seat={SEAT_A} /></main>)
    await waitFor(() => expect(standalone.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    fireEvent.change(standalone.container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Standalone ABA in-flight test.' },
    })
    fireEvent.click(standalone.container.querySelector(`#readmit-${QID_1}`)!)
    fireEvent.click(within(standalone.container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
      name: /Confirm: put it back/,
    }))

    standalone.rerender(<main className="console"><Quarantine seat={SEAT_B} /></main>)
    await waitFor(() => expect(getCount).toBe(2))
    await waitFor(() => expect(standalone.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    expect((standalone.container.querySelector(`#put-${QID_1}`) as HTMLInputElement).disabled).toBe(false)

    standalone.rerender(<main className="console"><Quarantine seat={SEAT_A} /></main>)
    await waitFor(() => expect(getCount).toBe(3))
    await waitFor(() => expect((standalone.container.querySelector(`#put-${QID_1}`) as HTMLInputElement | null)?.disabled).toBe(true))

    items = []
    await act(async () => {
      postA.resolve(json({ disposition: 'admitted' }, 200))
      await Promise.resolve()
      await Promise.resolve()
    })
    await waitFor(() => expect(standalone.container.querySelector('.esccalm')).toBeTruthy())
    expect(standalone.container.querySelector(`#put-${QID_1}`)).toBeNull()
  })
})

describe('issue 961 — pre-push adversarial regressions (FINDING-1..FINDING-4)', () => {
  it('FINDING-1: SEAT_A overflowed .qqueued banner never leaks into SEAT_B or signed-out DOM in the commit-to-passive-effect window', async () => {
    // Leg 1: SEAT_A -> SEAT_B inside SeatMemoryScope
    {
      let items: Quarantined[] = [row()]
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
        if (init?.method === 'POST') {
          items = []
          return json({ disposition: 'overflowed', overflow_id: 'ovf-1' })
        }
        return json({ quarantined: items } satisfies OpenQuarantine)
      })

      let observedQueuedInLayout: boolean | null = null
      let checkOnSeat: string | null | undefined = undefined
      function LayoutDomProbe({ seat }: { seat: Seat | null }) {
        useLayoutEffect(() => {
          if (checkOnSeat !== undefined && (seat ? seat.handle : null) === checkOnSeat) {
            observedQueuedInLayout = document.querySelector('.qqueued') !== null
            checkOnSeat = undefined
          }
        }, [seat])
        return null
      }

      const view = render(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A}>
            <Quarantine seat={SEAT_A} />
            <LayoutDomProbe seat={SEAT_A} />
          </SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())

      fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'Trigger overflowed notice.' },
      })
      fireEvent.click(view.container.querySelector(`#readmit-${QID_1}`)!)
      fireEvent.click(within(view.container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
        name: /Confirm: put it back/,
      }))
      await waitFor(() => {
        expect(view.container.querySelector('.qqueued')).toBeTruthy()
        expect(view.container.querySelector('.esccalm')).toBeTruthy()
      })

      checkOnSeat = SEAT_B.handle
      view.rerender(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_B}>
            <Quarantine seat={SEAT_B} />
            <LayoutDomProbe seat={SEAT_B} />
          </SeatHost>
        </SeatMemoryScope>,
      )
      expect(
        observedQueuedInLayout,
        'SEAT_A .qqueued banner must not leak into SEAT_B committed DOM before passive useEffect',
      ).toBe(false)
      view.unmount()
      vi.restoreAllMocks()
    }

    // Leg 2: SEAT_A -> null (signed-out) standalone
    {
      let items: Quarantined[] = [row()]
      vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
        if (init?.method === 'POST') {
          items = []
          return json({ disposition: 'overflowed', overflow_id: 'ovf-2' })
        }
        return json({ quarantined: items } satisfies OpenQuarantine)
      })

      let observedQueuedOnSignOut: boolean | null = null
      let checkOnNull = false
      function LayoutDomProbe({ seat }: { seat: Seat | null }) {
        useLayoutEffect(() => {
          if (checkOnNull && seat === null) {
            observedQueuedOnSignOut = document.querySelector('.qqueued') !== null
            checkOnNull = false
          }
        }, [seat])
        return null
      }

      const view = render(
        <main className="console">
          <Quarantine seat={SEAT_A} />
          <LayoutDomProbe seat={SEAT_A} />
        </main>,
      )
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
      fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'Overflowed before sign-out.' },
      })
      fireEvent.click(view.container.querySelector(`#readmit-${QID_1}`)!)
      fireEvent.click(within(view.container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
        name: /Confirm: put it back/,
      }))
      await waitFor(() => {
        expect(view.container.querySelector('.qqueued')).toBeTruthy()
        expect(view.container.querySelector('.esccalm')).toBeTruthy()
      })

      checkOnNull = true
      view.rerender(
        <main className="console">
          <Quarantine seat={null} />
          <LayoutDomProbe seat={null} />
        </main>,
      )
      expect(
        observedQueuedOnSignOut,
        'SEAT_A .qqueued banner must not leak into signed-out committed DOM before passive useEffect',
      ).toBe(false)
    }
  })

  it('FINDING-2: same-turn external Drafts store mutation before Confirm click or at HOLD_MS - 5 before 900ms hold fires never POSTs a stale reason', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push({ url: String(input), body: JSON.parse(String(init.body)) })
        return json({ disposition: 'admitted' })
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })

    let store: DraftStore | null = null
    const { container } = render(
      <SeatMemoryScope>
        <SeatHost seat={SEAT_A} onStore={(s) => { store = s }}>
          <Quarantine seat={SEAT_A} />
        </SeatHost>
      </SeatMemoryScope>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const input = container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement

    // Leg 1: same-turn external Drafts.set + Confirm click before React re-renders
    fireEvent.change(input, { target: { value: 'Initial approved reason.' } })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const confirm1 = within(container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
      name: /Confirm: put it back/,
    })
    act(() => {
      store!.set(`readmit:${QID_1}`, 'Changed externally before render.')
      fireEvent.click(confirm1)
    })
    await act(async () => { await Promise.resolve(); await Promise.resolve() })
    expect(posts, 'Leg 1: same-turn external Drafts.set + Confirm click must not POST stale reason').toHaveLength(0)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Leg 2: same-turn external ABA Drafts.set (A -> B -> A) + Confirm click
    fireEvent.change(input, { target: { value: 'ABA reason.' } })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const confirm2 = within(container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
      name: /Confirm: put it back/,
    })
    act(() => {
      store!.set(`readmit:${QID_1}`, 'Intermediate edit.')
      store!.set(`readmit:${QID_1}`, 'ABA reason.')
      fireEvent.click(confirm2)
    })
    await act(async () => { await Promise.resolve(); await Promise.resolve() })
    expect(posts, 'Leg 2: same-turn external ABA Drafts.set + Confirm click must not POST').toHaveLength(0)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Leg 3: same-turn external Drafts.set at HOLD_MS - 5 before 900ms hold timer fires
    fireEvent.change(input, { target: { value: 'Original hold reason.' } })
    fireEvent.pointerDown(holdBtn, {
      button: 0, isPrimary: true, pointerId: 1, pointerType: 'mouse',
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 5) })
    act(() => {
      store!.set(`readmit:${QID_1}`, '')
      vi.advanceTimersByTime(10)
    })
    await act(async () => { await Promise.resolve(); await Promise.resolve() })
    expect(posts, 'Leg 3: 900ms hold must not POST stale reason after Drafts store emptied in same turn').toHaveLength(0)
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 1, pointerType: 'mouse' })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
  })

  it('FINDING-3: mid-hold aborted by transient sending toggle followed by pointerUp + click must NOT open .confirmstep', async () => {
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        return json({ detail: 'standing' }, 409)
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })

    let store: DraftStore | null = null
    const { container } = render(
      <SeatMemoryScope>
        <SeatHost seat={SEAT_A} onStore={(s) => { store = s }}>
          <Quarantine seat={SEAT_A} />
        </SeatHost>
      </SeatMemoryScope>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking transient sending toggle mid-hold.' },
    })

    const route = `/api/console/quarantine/${encodeURIComponent(QID_1)}/readmit`
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 7, pointerType: 'mouse' })
    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    let doneSend!: () => void
    act(() => { doneSend = store!.send(route) })
    act(() => { doneSend() })
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 7, pointerType: 'mouse' })
    fireEvent.click(holdBtn)
    expect(
      container.querySelector('.confirmstep'),
      'mid-hold aborted by transient sending toggle must not open .confirmstep on finger lift',
    ).toBeNull()
    expect(posts).toHaveLength(0)

    // Subsequent deliberate click still opens .confirmstep cleanly
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('FINDING-4: peer mount send -> clear draft -> finishSend while .confirmstep is open dismisses .confirmstep instead of stranding it', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => {
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })

    let store: DraftStore | null = null
    const { container } = render(
      <SeatMemoryScope>
        <SeatHost seat={SEAT_A} onStore={(s) => { store = s }}>
          <Quarantine seat={SEAT_A} />
        </SeatHost>
      </SeatMemoryScope>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Draft to be sealed by peer mount.' },
    })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()

    const route = `/api/console/quarantine/${encodeURIComponent(QID_1)}/readmit`
    let finishSend!: () => void
    act(() => { finishSend = store!.send(route) })
    act(() => { store!.set(`readmit:${QID_1}`, '') })
    act(() => { finishSend() })

    expect((container.querySelector(`#put-${QID_1}`) as HTMLInputElement).value).toBe('')
    expect(
      container.querySelector('.confirmstep'),
      '.confirmstep must not remain stranded open after peer mount clears draft while sending',
    ).toBeNull()
  })

  it('R2-F2 parity: releasing Space with Alt/Option held (NBSP key + code Space) or legacy Spacebar cancels Space hold on button and window without firing POST', async () => {
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        return json({ disposition: 'admitted' })
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking Option+Space release parity.' },
    })

    // Leg 1: Option+Space keyup on Hold button (key: '\u00a0', code: 'Space', altKey: true)
    fireEvent.keyDown(holdBtn, { key: ' ', code: 'Space' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    fireEvent.keyUp(holdBtn, { key: '\u00a0', code: 'Space', altKey: true })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts, 'Leg 1: Option+Space keyup on button must cancel Space hold').toHaveLength(0)

    // Leg 2: Option+Space keyup on window (key: '\u00a0', code: 'Space', altKey: true)
    fireEvent.keyDown(holdBtn, { key: ' ', code: 'Space' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    fireEvent.keyUp(window, { key: '\u00a0', code: 'Space', altKey: true })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts, 'Leg 2: Option+Space keyup on window must cancel Space hold').toHaveLength(0)

    // Leg 3: Legacy Spacebar keyup on window
    fireEvent.keyDown(holdBtn, { key: ' ', code: 'Space' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    fireEvent.keyUp(window, { key: 'Spacebar', code: '' })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts, 'Leg 3: Spacebar keyup must cancel Space hold').toHaveLength(0)
  })

  it('R2-F3 parity: scroll-abort followed by touchcancel on document.body detaches armHeldWatcher capture listeners and clears held latch', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () => {
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking scroll-abort + touchcancel watcher cleanup.' },
    })

    const active = { pointerup: 0, pointercancel: 0, touchcancel: 0 }
    const origWinAdd = window.addEventListener.bind(window)
    const origWinRem = window.removeEventListener.bind(window)
    vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
      if (type === 'pointerup' || type === 'pointercancel' || type === 'touchcancel') {
        active[type] += 1
      }
      return origWinAdd(type, listener, options)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
      if (type === 'pointerup' || type === 'pointercancel' || type === 'touchcancel') {
        active[type] -= 1
      }
      return origWinRem(type, listener, options)
    })

    // Start touch hold, then scroll-abort -> arms armHeldWatcher
    fireEvent.pointerDown(holdBtn, {
      button: 0, isPrimary: true, pointerId: 9, pointerType: 'touch',
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    act(() => {
      window.dispatchEvent(new Event('scroll'))
    })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    expect(active.pointerup).toBe(1)

    // Non-bubbling touchcancel on document.body must be caught in capture phase
    act(() => {
      document.body.dispatchEvent(new Event('touchcancel', { bubbles: false }))
    })
    expect(active, 'touchcancel on document.body must detach all armHeldWatcher capture listeners').toEqual({
      pointerup: 0,
      pointercancel: 0,
      touchcancel: 0,
    })

    // Subsequent deliberate click must open .confirmstep immediately (held.current must not stay latched)
    fireEvent.click(holdBtn)
    expect(
      container.querySelector('.confirmstep'),
      'fresh click after scroll-abort + touchcancel must open .confirmstep immediately',
    ).toBeTruthy()
  })
})
