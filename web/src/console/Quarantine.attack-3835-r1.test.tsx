// Independent adversarial attack witnesses for PR 3835 Round 1 (`Quarantine.tsx`).
// Covers:
//   1. FINDING-1A: `.confirmstep` omits capture-phase `touchcancel` handling.
//      A touch interruption (`touchcancel`) during a primary touch press inside
//      `.confirmstep` leaves `.confirmstep` open, wedges `stepPointerDownRef` to
//      `true` and `stepPointerIdRef` to the stale pointer id, leaks window
//      capture `pointerup`/`mouseup` listeners, deafens `onBlur(relatedTarget=null)`,
//      and makes subsequent touches (`pointerId + 1`) fail `isMatchingStepPointerEnd`
//      on drag-outside and `pointercancel`.
//   2. FINDING-1B: `markStepPointerDown()` omits `hasModifier(ev)` (and `Confirm`
//      `onClick` returns before `clearStepPointerDown()` on modified clicks).
//      macOS `Ctrl+Click` (`button: 0, ctrlKey: true`) inside `.confirmstep`
//      wedges `stepPointerDownRef`/`stepPointerIdRef`, leaks window listeners,
//      and deafens `onBlur(relatedTarget=null)`.
//   3. FINDING-1C: `.confirmstep` omits `contextmenu` pointer teardown. An
//      unmodified long-press `contextmenu` inside `.confirmstep` (which swallows
//      `pointerup`/`mouseup`) wedges `stepPointerDownRef`/`stepPointerIdRef`,
//      leaks window listeners, and deafens subsequent touch drag-off and blur.
//   4. FINDING-2A: `holdBtn.onContextMenu` skips `!pointerHold.current` and
//      `attachHoldGuards()` has no window `contextmenu` listener, so `contextmenu`
//      during an active 900ms `Space` hold fails to abort and commits an
//      unintended `POST /api/console/quarantine/{id}/readmit` at `HOLD_MS`.
//   5. FINDING-2B: Off-button `contextmenu` during an active 900ms pointer hold
//      fails to abort and commits an unintended `POST /readmit` at `HOLD_MS`; and
//      `contextmenu` while `armHeldWatcher` is active leaks global listeners and
//      swallows the next bare assistive click on the ruling 961 confirm route.
//   6. FINDING-3: When `SEAT_A`'s in-flight `POST /readmit` settles `200 OK`
//      while signed out (`SEAT_A -> null -> resolve(200) -> SEAT_A`), `readmit()`
//      returns early on `drop_stale` before emptying `SEAT_A`'s own `Drafts`
//      store entry, violating issue 534 by leaving already-sealed words armed in
//      `SeatMemoryScope` on re-entry.
//
// Fictional handles, refs, and UUIDs only (`dean-rivera`, `r-okafor`).
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { HOLD_MS, Quarantine } from './Quarantine'
import type { OpenQuarantine, Quarantined, Seat } from './Quarantine'
import { Drafts, SeatMemoryScope, SessionEnds, useSeatMemory } from './session'
import type { DraftStore } from './session'

const NOW = new Date('2026-12-22T02:00:00.000Z')
const QID_1 = 'eeeeeeee-0000-4000-8000-0000000a3835'
const SEAT_A: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }
const SEAT_B: Seat = { handle: 'r-okafor', display_name: 'R. Okafor' }

function row(over: Partial<Quarantined> = {}): Quarantined {
  return {
    quarantine_id: QID_1,
    reason: 'undrainable intake_overflow row: ValueError',
    quarantined_at: '2026-12-22T01:00:00.000Z',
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
  onStore?: (store: DraftStore | null) => void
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

function trackWindowListeners() {
  const activeWin = new Map<string, number>()
  const origWinAdd = window.addEventListener.bind(window)
  const origWinRem = window.removeEventListener.bind(window)
  vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
    activeWin.set(type, (activeWin.get(type) ?? 0) + 1)
    return origWinAdd(type, listener, options)
  })
  vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
    activeWin.set(type, (activeWin.get(type) ?? 0) - 1)
    return origWinRem(type, listener, options)
  })
  return activeWin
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

describe('PR 3835 Round 1 adversarial attack witnesses — Quarantine.tsx', () => {
  it('FINDING-1A: non-bubbling touchcancel during a touch press inside .confirmstep dismisses cleanly without wedging stepPointerDownRef/stepPointerIdRef or leaking listeners', async () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(async () =>
      json({ quarantined: [row()] } satisfies OpenQuarantine),
    )
    const activeWin = trackWindowListeners()

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking confirmstep touchcancel parity.' },
    })

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = container.querySelector('.confirmstep') as HTMLElement
    const confirmBtn = within(step).getByRole('button', { name: /Confirm: put it back/ })
    fireEvent.pointerDown(confirmBtn, { button: 0, isPrimary: true, pointerId: 10, pointerType: 'touch' })
    expect(activeWin.get('pointerup')).toBe(1)

    // Non-bubbling touchcancel on Confirm (parity with pointercancel and hold-button touchcancel)
    act(() => {
      confirmBtn.dispatchEvent(new Event('touchcancel', { bubbles: false }))
    })
    expect(
      container.querySelector('.confirmstep'),
      'touchcancel during primary touch press on Confirm must dismiss .confirmstep',
    ).toBeNull()
    expect(activeWin.get('pointerup') ?? 0, 'window.pointerup must detach on touchcancel').toBe(0)
    expect(activeWin.get('mouseup') ?? 0, 'window.mouseup must detach on touchcancel').toBe(0)

    // Negative control: stray touchcancel while no pointer is down inside .confirmstep does not dismiss keyboard step
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    act(() => {
      document.body.dispatchEvent(new Event('touchcancel', { bubbles: false }))
    })
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(window, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
  })

  it('FINDING-1B: macOS Ctrl+Click and modified pointer presses inside .confirmstep never arm stepPointerDownRef, leak listeners, block contextmenu, or deafen blur(null)', async () => {
    const posts: unknown[] = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        posts.push(JSON.parse(String(init.body)))
        return json({ detail: 'standing for probe' }, 409)
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })
    const activeWin = trackWindowListeners()

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking macOS Ctrl+Click inside confirmstep.' },
    })

    for (const [idx, mods] of [
      { ctrlKey: true },
      { altKey: true },
      { metaKey: true },
      { shiftKey: true },
    ].entries()) {
      fireEvent.keyDown(holdBtn, { key: 'Enter' })
      const step = container.querySelector('.confirmstep') as HTMLElement
      const confirmBtn = within(step).getByRole('button', { name: /Confirm: put it back/ })

      fireEvent.pointerDown(confirmBtn, {
        button: 0, isPrimary: true, pointerId: 20 + idx, pointerType: 'mouse', ...mods,
      })
      fireEvent.mouseDown(confirmBtn, { button: 0, ...mods })
      if (mods.ctrlKey) {
        const ctrlCtx = new MouseEvent('contextmenu', {
          bubbles: true, cancelable: true, ctrlKey: true,
        })
        act(() => { confirmBtn.dispatchEvent(ctrlCtx) })
        expect(ctrlCtx.defaultPrevented, 'macOS Ctrl+Click contextmenu must remain unblocked').toBe(false)
      }
      expect(
        activeWin.get('pointerup') ?? 0,
        `modified pointerDown ${JSON.stringify(mods)} must not attach window.pointerup`,
      ).toBe(0)
      expect(
        activeWin.get('mouseup') ?? 0,
        `modified mouseDown ${JSON.stringify(mods)} must not attach window.mouseup`,
      ).toBe(0)

      fireEvent.blur(step, { relatedTarget: null })
      expect(
        container.querySelector('.confirmstep'),
        `blur(relatedTarget=null) after ${JSON.stringify(mods)} press must still dismiss .confirmstep`,
      ).toBeNull()
    }
    expect(posts).toHaveLength(0)
  })

  it('FINDING-1C: unmodified long-press contextmenu inside .confirmstep clears stepPointerDownRef/stepPointerIdRef so subsequent touch drag-off and blur still dismiss (while normal Safari click still commits)', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      if (init?.method === 'POST') {
        posts.push({ url: String(input), body: JSON.parse(String(init.body)) })
        return json({ detail: 'standing for probe' }, 409)
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })
    const activeWin = trackWindowListeners()

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking long-press contextmenu inside confirmstep.' },
    })

    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = container.querySelector('.confirmstep') as HTMLElement
    const confirmBtn = within(step).getByRole('button', { name: /Confirm: put it back/ })
    fireEvent.pointerDown(confirmBtn, { button: 0, isPrimary: true, pointerId: 30, pointerType: 'touch' })
    expect(activeWin.get('pointerup')).toBe(1)

    // Long-press contextmenu swallows pointerup/mouseup on touch devices
    act(() => {
      confirmBtn.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))
    })
    expect(activeWin.get('pointerup') ?? 0, 'contextmenu must detach window.pointerup').toBe(0)
    expect(activeWin.get('mouseup') ?? 0, 'contextmenu must detach window.mouseup').toBe(0)

    // Subsequent touch (fresh pointerId 31) dragging off Confirm to document.body must still dismiss
    if (container.querySelector('.confirmstep')) {
      fireEvent.pointerDown(confirmBtn, { button: 0, isPrimary: true, pointerId: 31, pointerType: 'touch' })
      fireEvent.pointerUp(document.body, { button: 0, isPrimary: true, pointerId: 31, pointerType: 'touch' })
      await act(async () => { await Promise.resolve() })
    }
    expect(
      container.querySelector('.confirmstep'),
      'subsequent touch drag-off after long-press contextmenu must dismiss .confirmstep',
    ).toBeNull()
    expect(posts).toHaveLength(0)

    // Positive control: normal Safari/Firefox pointerDown -> mouseDown -> blur(null) -> mouseUp -> click still commits
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const stepOk = container.querySelector('.confirmstep') as HTMLElement
    const confirmOk = within(stepOk).getByRole('button', { name: /Confirm: put it back/ })
    fireEvent.pointerDown(confirmOk, { button: 0, isPrimary: true, pointerId: 32, pointerType: 'mouse' })
    fireEvent.mouseDown(confirmOk, { button: 0 })
    fireEvent.blur(stepOk, { relatedTarget: null })
    expect(confirmOk.isConnected, 'Positive control: Confirm stays mounted across unmodified press blur').toBe(true)
    fireEvent.pointerUp(confirmOk, { button: 0, isPrimary: true, pointerId: 32, pointerType: 'mouse' })
    fireEvent.mouseUp(confirmOk, { button: 0 })
    fireEvent.click(confirmOk)
    await waitFor(() => expect(posts).toHaveLength(1))
    await waitFor(() => expect(container.querySelector('.confirmstep')).toBeNull())
    for (const evt of ['pointerup', 'mouseup', 'pointercancel', 'touchcancel', 'contextmenu', 'blur', 'pointerdown', 'keydown', 'popstate', 'pagehide']) {
      expect(activeWin.get(evt) ?? 0, `leaked window.${evt}`).toBe(0)
    }
  })

  it('FINDING-2A: contextmenu during active 900ms Space hold (on button or window) aborts hold timer and never POSTs /readmit', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'kept standing' }, 409)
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
      target: { value: 'Checking Space hold contextmenu cancellation.' },
    })

    // Leg 1: contextmenu on holdBtn during active Space hold (e.g. Shift+F10 / right-click)
    holdBtn.focus()
    fireEvent.keyDown(holdBtn, { key: ' ', code: 'Space' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    act(() => {
      holdBtn.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))
    })
    expect(holdBtn.classList.contains('holding'), 'Leg 1: contextmenu on button must cancel Space hold').toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(postCount, 'Leg 1: Space hold interrupted by contextmenu on button must never POST').toBe(0)

    // Leg 2: contextmenu on document.body during active Space hold
    fireEvent.keyDown(holdBtn, { key: ' ', code: 'Space' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    act(() => {
      document.body.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))
    })
    expect(holdBtn.classList.contains('holding'), 'Leg 2: contextmenu on window must cancel Space hold').toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(postCount, 'Leg 2: Space hold interrupted by off-button contextmenu must never POST').toBe(0)

    // Positive control: uninterrupted 900ms Space hold commits cleanly
    fireEvent.keyDown(holdBtn, { key: ' ', code: 'Space' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(1)
  })

  it('FINDING-2B: off-button contextmenu during active 900ms pointer hold aborts without POSTing, and contextmenu while armHeldWatcher is active detaches listeners cleanly', async () => {
    const replies: Array<ReturnType<typeof deferred<Response>>> = []
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        const d = deferred<Response>()
        replies.push(d)
        return d.promise
      }
      return Promise.resolve(json({ quarantined: [row()] } satisfies OpenQuarantine))
    })
    const activeWin = trackWindowListeners()

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking off-button contextmenu and watcher cleanup.' },
    })

    // Leg 1: Off-button contextmenu on document.body during active pointer hold
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 40, pointerType: 'mouse' })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    act(() => {
      document.body.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))
    })
    expect(holdBtn.classList.contains('holding'), 'Leg 1: off-button contextmenu must cancel pointer hold').toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(postCount, 'Leg 1: pointer hold aborted by off-button contextmenu must never POST').toBe(0)
    expect(activeWin.get('pointerup') ?? 0, 'Leg 1: off-button contextmenu must not leak window.pointerup').toBe(0)

    // Leg 2: armHeldWatcher armed after pointer hold commit + 409; contextmenu opens native menu (swallowing pointerup)
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 41, pointerType: 'mouse' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(postCount).toBe(1)
    expect(activeWin.get('pointerup')).toBe(1)
    await act(async () => {
      replies[0].resolve(json({ detail: 'colleague already re-admitted' }, 409))
    })
    expect(holdBtn.disabled).toBe(false)
    act(() => {
      holdBtn.dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true }))
    })
    expect(activeWin.get('pointerup') ?? 0, 'Leg 2: armHeldWatcher must detach window.pointerup on contextmenu').toBe(0)
    expect(activeWin.get('contextmenu') ?? 0, 'Leg 2: armHeldWatcher must detach window.contextmenu').toBe(0)

    // Subsequent bare assistive click must immediately open .confirmstep (not swallowed by stale held latch)
    fireEvent.click(holdBtn)
    expect(
      container.querySelector('.confirmstep'),
      'Leg 2: bare assistive click after contextmenu must open .confirmstep immediately',
    ).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()
  })

  it('FINDING-3: accepted 200 OK while signed out (SEAT_A -> null -> resolve 200 -> SEAT_A) empties SEAT_A sealed draft in SeatMemoryScope without touching SEAT_B', async () => {
    // Leg A: SEAT_A commits POST, session drops to null, server returns 200 OK while null,
    // then SEAT_A signs back in to a lagged read that still carries QID_1.
    // Issue 534 requires the accepted draft to be emptied on 200 OK so sealed words never
    // re-arm for a duplicate act.
    {
      const postA = deferred<Response>()
      let getCount = 0
      const storeRef: { current: DraftStore | null } = { current: null }
      vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
        if (init?.method === 'POST') return postA.promise
        getCount += 1
        return Promise.resolve(json({ quarantined: [row()] } satisfies OpenQuarantine))
      })

      const view = render(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A} onStore={(s) => { if (s) storeRef.current = s }}>
            <Quarantine seat={SEAT_A} />
          </SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())

      fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'Already-sealed emergency SMS reason.' },
      })
      fireEvent.click(view.container.querySelector(`#readmit-${QID_1}`)!)
      fireEvent.click(within(view.container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
        name: /Confirm: put it back/,
      }))

      // Session drops to signed-out while POST is still in flight
      view.rerender(
        <SeatMemoryScope>
          <SeatHost seat={null}>
            <Quarantine seat={null} />
          </SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(getCount).toBe(2))

      // Server accepts SEAT_A's POST with 200 OK while seat === null
      await act(async () => {
        postA.resolve(json({ disposition: 'admitted' }, 200))
        await Promise.resolve()
        await Promise.resolve()
      })

      // SEAT_A signs back in
      view.rerender(
        <SeatMemoryScope>
          <SeatHost seat={SEAT_A} onStore={(s) => { if (s) storeRef.current = s }}>
            <Quarantine seat={SEAT_A} />
          </SeatHost>
        </SeatMemoryScope>,
      )
      await waitFor(() => expect(getCount).toBe(3))
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())

      const inputAfter = view.container.querySelector(`#put-${QID_1}`) as HTMLInputElement
      const holdAfter = view.container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
      expect(
        storeRef.current?.get(`readmit:${QID_1}`),
        'Leg A: SeatMemoryScope draft must be emptied when 200 OK settles during sign-out',
      ).toBe('')
      expect(inputAfter.value, 'Leg A: already-sealed reason must not reappear in input').toBe('')
      expect(holdAfter.disabled, 'Leg A: hold button must remain disarmed after sealed draft is cleared').toBe(true)

      view.unmount()
      vi.restoreAllMocks()
    }

    // Leg B (Negative control): SEAT_A -> SEAT_B while SEAT_A POST settles 200 OK must keep SEAT_B untouched
    {
      const postA = deferred<Response>()
      const sessionAsked = vi.fn()
      let getCount = 0
      vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
        if (init?.method === 'POST') return postA.promise
        getCount += 1
        return Promise.resolve(json({ quarantined: [row()] } satisfies OpenQuarantine))
      })

      const view = render(
        <SessionEnds.Provider value={sessionAsked}>
          <SeatMemoryScope>
            <SeatHost seat={SEAT_A}><Quarantine seat={SEAT_A} /></SeatHost>
          </SeatMemoryScope>
        </SessionEnds.Provider>,
      )
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())
      fireEvent.change(view.container.querySelector(`#put-${QID_1}`)!, {
        target: { value: 'SEAT_A sealed words.' },
      })
      fireEvent.click(view.container.querySelector(`#readmit-${QID_1}`)!)
      fireEvent.click(within(view.container.querySelector('.confirmstep') as HTMLElement).getByRole('button', {
        name: /Confirm: put it back/,
      }))

      view.rerender(
        <SessionEnds.Provider value={sessionAsked}>
          <SeatMemoryScope>
            <SeatHost seat={SEAT_B}><Quarantine seat={SEAT_B} /></SeatHost>
          </SeatMemoryScope>
        </SessionEnds.Provider>,
      )
      await waitFor(() => expect(getCount).toBe(2))
      await waitFor(() => expect(view.container.querySelector(`#put-${QID_1}`)).toBeTruthy())

      const inputB = view.container.querySelector(`#put-${QID_1}`) as HTMLInputElement
      const holdB = view.container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
      fireEvent.change(inputB, { target: { value: 'SEAT_B active draft.' } })
      fireEvent.keyDown(holdB, { key: 'Enter' })
      const stepB = view.container.querySelector('.confirmstep') as HTMLElement
      const getsBefore = getCount

      await act(async () => {
        postA.resolve(json({ disposition: 'overflowed', overflow_id: 'ovf-a' }, 200))
        await Promise.resolve()
        await Promise.resolve()
      })

      expect(inputB.value).toBe('SEAT_B active draft.')
      expect(view.container.querySelector('.confirmstep')).toBe(stepB)
      expect(view.container.querySelector('.qqueued')).toBeNull()
      expect(getCount).toBe(getsBefore)
      expect(sessionAsked).not.toHaveBeenCalled()
    }
  })
})
