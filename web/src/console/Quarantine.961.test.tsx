// Wave AI — Quarantine.tsx: Founder Ruling 961 two-separate-presses accessible
// confirmation route, issue 3671 / issue 3812 (F1–F5) hold-safety & honesty
// invariants, and strict wire validation.
//
// Written red-first before editing Quarantine.tsx.
// Fictional handles, refs, and UUIDs only (`example.edu`, `555-01xx`).
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import axe from 'axe-core'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { HOLD_MS, Quarantine } from './Quarantine'
import type { OpenQuarantine, Quarantined, Seat } from './Quarantine'
import { Drafts, SeatMemoryScope, SessionEnds, useSeatMemory } from './session'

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
  children,
}: {
  seat: Seat | null
  children: React.ReactNode
}) {
  const drafts = useSeatMemory(seat ? seat.handle : null)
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
    ['path-traversal quarantine_id (..)', [row({ quarantine_id: '..' })]],
    ['slash in quarantine_id', [row({ quarantine_id: 'a/b' })]],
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
})
