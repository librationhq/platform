// Independent adversarial attack witnesses for PR 3835 Round 2 (`Quarantine.tsx`).
// Covers:
//   1. FINDING-1A (Quarantine.tsx:430,478): `attachHoldGuards` capture-phase
//      `window` `pointerup` and `contextmenu` call `control.current.contains(ev.target)`
//      without `ev.target instanceof Node` BEFORE calling `stop()`/`cancelHold()`.
//      When `ev.target === window` (after >=250ms hold on `pointerup`, or during
//      any active Space/pointer hold on `contextmenu`), `Node.prototype.contains(window)`
//      throws `TypeError`, skipping `stop()`/`cancelHold()`, leaving the 900ms
//      hold timer armed, leaking window hold guards, and committing an unintended
//      `POST /api/console/quarantine/{id}/readmit` at `HOLD_MS`.
//   2. FINDING-1B (Quarantine.tsx:394,569): `armHeldWatcher.onRelease` and
//      `markStepPointerDown.onRelease` also call `.contains(ev.target)` without
//      `ev.target instanceof Node`. A `window`-targeted `pointerup` while
//      `armHeldWatcher` is active on an enabled button throws `TypeError`, and
//      a `window`-targeted `pointerup`/`mouseup` releasing a drag from inside
//      `.confirmstep` throws an unhandled microtask `TypeError` before
//      `closeStep(false)` can run, stranding `.confirmstep` open.
//   3. FINDING-2 (Quarantine.tsx:388-397): `armHeldWatcher.onRelease` drops
//      trailing click suppression (`suppressClickUntilRef.current = 0`) whenever
//      `inFlightRef.current || sendingRef.current || btn.disabled` is true even
//      when the pointer released directly ON `holdBtn`. On touch devices, when a
//      finger lifts on `holdBtn` while `POST /readmit` is in flight (or during a
//      peer mount's transient `sending` lock) and a realistic fast refusal
//      (>=17ms, e.g. 20ms) re-enables `holdBtn` before the delayed mobile touch
//      compatibility `click` arrives (within 450ms), that trailing `click`
//      spuriously opens `.confirmstep` from a single completed/aborted hold.
//   4. FINDING-3 (Quarantine.tsx:1246-1263): `Confirm: put it back` inside
//      `.confirmstep` guards pointer `onClick` with `hasModifier(ev)` but omits
//      `onKeyDown`/`onKeyUp` guards for modified `Enter`/`Space` chords
//      (`Shift`/`Ctrl`/`Alt`/`Meta`) and auto-repeated `Enter`/`Space`
//      (`ev.repeat === true`), leaving browser default `<button>` activation
//      un-prevented so modified keyboard shortcuts synthesize modifier-stripped
//      `click` events that bypass `onClick`'s modifier check.
//
// Fictional handles, refs, and UUIDs only (`dean-rivera`, `r-okafor`).
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { HOLD_MS, Quarantine } from './Quarantine'
import type { OpenQuarantine, Quarantined, Seat } from './Quarantine'
import { Drafts, SeatMemoryScope, useSeatMemory } from './session'
import type { DraftStore } from './session'

const NOW = new Date('2026-12-22T02:00:00.000Z')
const QID_1 = 'ffffffff-0000-4000-8000-0000000c3835'
const SEAT_A: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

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

describe('PR 3835 Round 2 adversarial attack witnesses — Quarantine.tsx', () => {
  it('FINDING-1A: window-targeted pointerup (>=250ms) and contextmenu during active 900ms hold must abort cleanly without TypeError, leaked listeners, or unintended POST', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'kept standing for witness' }, 409)
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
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
      target: { value: 'Checking window-target pointerup and contextmenu abort.' },
    })

    const errors: unknown[] = []
    const onErr = (ev: ErrorEvent) => {
      ev.preventDefault()
      errors.push(ev.error ?? ev.message)
    }
    window.addEventListener('error', onErr)
    try {
      // Leg 1: Pointer hold >= 250ms released with ev.target === window
      fireEvent.pointerDown(holdBtn, {
        button: 0, isPrimary: true, pointerId: 11, pointerType: 'mouse',
      })
      expect(holdBtn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })
      act(() => {
        fireEvent.pointerUp(window, {
          button: 0, isPrimary: true, pointerId: 11, pointerType: 'mouse',
        })
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
      expect(postCount, 'Leg 1: window pointerup at 300ms must cancel timer and never POST /readmit').toBe(0)
      expect(holdBtn.classList.contains('holding'), 'Leg 1: holding class must clear').toBe(false)
      expect(errors, 'Leg 1: window pointerup must not throw TypeError').toEqual([])
      expect(activeWin.get('pointerup') ?? 0, 'Leg 1: window.pointerup must detach').toBe(0)

      // Leg 2: Space hold interrupted by contextmenu with ev.target === window
      holdBtn.focus()
      fireEvent.keyDown(holdBtn, { key: ' ', code: 'Space' })
      expect(holdBtn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })
      act(() => {
        window.dispatchEvent(new MouseEvent('contextmenu', { cancelable: true }))
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
      expect(postCount, 'Leg 2: window contextmenu during Space hold must never POST /readmit').toBe(0)
      expect(holdBtn.classList.contains('holding'), 'Leg 2: Space hold must clear').toBe(false)
      expect(errors, 'Leg 2: window contextmenu must not throw TypeError').toEqual([])
      expect(activeWin.get('contextmenu') ?? 0, 'Leg 2: window.contextmenu must detach').toBe(0)

      // Leg 3: Pointer hold interrupted by contextmenu with ev.target === window
      fireEvent.pointerDown(holdBtn, {
        button: 0, isPrimary: true, pointerId: 12, pointerType: 'mouse',
      })
      expect(holdBtn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })
      act(() => {
        window.dispatchEvent(new MouseEvent('contextmenu', { cancelable: true }))
      })
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
      expect(postCount, 'Leg 3: window contextmenu during pointer hold must never POST /readmit').toBe(0)
      expect(holdBtn.classList.contains('holding'), 'Leg 3: pointer hold must clear').toBe(false)
      expect(errors, 'Leg 3: window contextmenu must not throw TypeError').toEqual([])
      expect(activeWin.get('pointerup') ?? 0, 'Leg 3: window.pointerup must detach').toBe(0)
    } finally {
      window.removeEventListener('error', onErr)
    }
  })

  it('FINDING-1B: window-targeted pointerup/mouseup on armHeldWatcher and .confirmstep must not throw TypeError and must dismiss .confirmstep cleanly', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      json({ quarantined: [row()] } satisfies OpenQuarantine),
    )
    const activeWin = trackWindowListeners()

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking window-target release on armHeldWatcher and confirmstep.' },
    })

    const errors: unknown[] = []
    const onErr = (ev: ErrorEvent) => {
      ev.preventDefault()
      errors.push(ev.error ?? ev.message)
    }
    window.addEventListener('error', onErr)
    try {
      // Leg 1: armHeldWatcher active on enabled holdBtn (after scroll abort) + window pointerup
      fireEvent.pointerDown(holdBtn, {
        button: 0, isPrimary: true, pointerId: 21, pointerType: 'mouse',
      })
      act(() => { window.dispatchEvent(new Event('scroll')) })
      expect(activeWin.get('pointerup')).toBe(1)

      act(() => {
        fireEvent.pointerUp(window, {
          button: 0, isPrimary: true, pointerId: 21, pointerType: 'mouse',
        })
      })
      expect(errors, 'Leg 1: armHeldWatcher window pointerup must not throw TypeError').toEqual([])
      expect(activeWin.get('pointerup') ?? 0, 'Leg 1: armHeldWatcher must detach window.pointerup').toBe(0)

      // Subsequent bare assistive click opens .confirmstep immediately (off-button release expects no click)
      fireEvent.click(holdBtn)
      const step1 = container.querySelector('.confirmstep') as HTMLElement
      expect(step1, 'Leg 1: bare click after off-button window release must open .confirmstep').toBeTruthy()

      // Leg 2: drag-off from Confirm inside .confirmstep releasing on window (pointerup)
      const confirm1 = within(step1).getByRole('button', { name: /Confirm: put it back/ })
      fireEvent.pointerDown(confirm1, {
        button: 0, isPrimary: true, pointerId: 22, pointerType: 'mouse',
      })
      fireEvent.mouseDown(confirm1, { button: 0 })
      step1.blur()
      fireEvent.pointerUp(window, {
        button: 0, isPrimary: true, pointerId: 22, pointerType: 'mouse',
      })
      await act(async () => { await Promise.resolve() })
      expect(container.querySelector('.confirmstep'), 'Leg 2: window pointerup must dismiss .confirmstep').toBeNull()
      expect(activeWin.get('pointerup') ?? 0, 'Leg 2: window.pointerup must detach').toBe(0)
      expect(activeWin.get('mouseup') ?? 0, 'Leg 2: window.mouseup must detach').toBe(0)

      // Leg 3: drag-off from Confirm inside .confirmstep releasing on window (mouseup only)
      fireEvent.keyDown(holdBtn, { key: 'Enter' })
      const step2 = container.querySelector('.confirmstep') as HTMLElement
      const confirm2 = within(step2).getByRole('button', { name: /Confirm: put it back/ })
      fireEvent.mouseDown(confirm2, { button: 0 })
      step2.blur()
      fireEvent.mouseUp(window, { button: 0 })
      await act(async () => { await Promise.resolve() })
      expect(container.querySelector('.confirmstep'), 'Leg 3: window mouseup must dismiss .confirmstep').toBeNull()
      expect(activeWin.get('mouseup') ?? 0, 'Leg 3: window.mouseup must detach').toBe(0)
    } finally {
      window.removeEventListener('error', onErr)
    }
  })

  it('FINDING-2: on-button touch pointerup during in-flight POST or transient peer sending + fast >=17ms refusal must suppress delayed touch compat click (while preserving fresh tap, slow refusal, and off-button recovery)', async () => {
    const replies: Array<ReturnType<typeof deferred<Response>>> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        const d = deferred<Response>()
        replies.push(d)
        return d.promise
      }
      return Promise.resolve(json({ quarantined: [row()] } satisfies OpenQuarantine))
    })
    const storeRef: { current: DraftStore | null } = { current: null }

    const { container } = render(
      <SeatMemoryScope>
        <SeatHost seat={SEAT_A} onStore={(s) => { if (s) storeRef.current = s }}>
          <Quarantine seat={SEAT_A} />
        </SeatHost>
      </SeatMemoryScope>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking touch compat click after in-flight pointerup.' },
    })

    // Leg 1: Completed 900ms touch hold -> pointerup on holdBtn while POST is in flight ->
    // fast 20ms 409 refusal re-enables holdBtn -> delayed touch compat click at +150ms MUST NOT open .confirmstep
    fireEvent.pointerDown(holdBtn, {
      button: 0, isPrimary: true, pointerId: 31, pointerType: 'touch',
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(replies).toHaveLength(1)
    expect(holdBtn.disabled).toBe(true)

    await act(async () => { await vi.advanceTimersByTimeAsync(10) })
    fireEvent.pointerUp(holdBtn, {
      button: 0, isPrimary: true, pointerId: 31, pointerType: 'touch',
    })

    await act(async () => { await vi.advanceTimersByTimeAsync(20) })
    await act(async () => {
      replies[0].resolve(json({ detail: 'colleague already re-admitted' }, 409))
    })
    expect(holdBtn.disabled).toBe(false)

    await act(async () => { await vi.advanceTimersByTimeAsync(130) })
    fireEvent.click(holdBtn)
    expect(
      container.querySelector('.confirmstep'),
      'Leg 1: delayed touch compat click after in-flight pointerup + 20ms 409 must NOT open .confirmstep',
    ).toBeNull()

    // Positive control 1: Fresh intentional pointer tap immediately opens .confirmstep even inside 450ms window
    fireEvent.pointerDown(holdBtn, {
      button: 0, isPrimary: true, pointerId: 32, pointerType: 'touch',
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(40) })
    fireEvent.pointerUp(holdBtn, {
      button: 0, isPrimary: true, pointerId: 32, pointerType: 'touch',
    })
    fireEvent.click(holdBtn)
    expect(
      container.querySelector('.confirmstep'),
      'Positive control 1: fresh intentional tap must immediately open .confirmstep',
    ).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Leg 2: Peer transient sending toggle aborts mid-hold -> finger lifts ON holdBtn while sending=true ->
    // peer finishes 20ms later -> delayed touch compat click at +120ms MUST NOT open .confirmstep
    const route = `/api/console/quarantine/${QID_1}/readmit`
    fireEvent.pointerDown(holdBtn, {
      button: 0, isPrimary: true, pointerId: 33, pointerType: 'touch',
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    let finishPeer!: () => void
    act(() => { finishPeer = storeRef.current!.send(route) })
    expect(holdBtn.disabled).toBe(true)

    fireEvent.pointerUp(holdBtn, {
      button: 0, isPrimary: true, pointerId: 33, pointerType: 'touch',
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(20) })
    act(() => { finishPeer() })
    expect(holdBtn.disabled).toBe(false)

    await act(async () => { await vi.advanceTimersByTimeAsync(100) })
    fireEvent.click(holdBtn)
    expect(
      container.querySelector('.confirmstep'),
      'Leg 2: delayed touch compat click after peer-aborted in-flight pointerup must NOT open .confirmstep',
    ).toBeNull()

    // Positive control 2: Slow refusal (>450ms after on-button in-flight pointerup) allows immediate bare assistive click
    fireEvent.pointerDown(holdBtn, {
      button: 0, isPrimary: true, pointerId: 34, pointerType: 'touch',
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(replies).toHaveLength(2)
    fireEvent.pointerUp(holdBtn, {
      button: 0, isPrimary: true, pointerId: 34, pointerType: 'touch',
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(500) })
    await act(async () => {
      replies[1].resolve(json({ detail: 'upstream timeout' }, 500))
    })
    expect(holdBtn.disabled).toBe(false)
    fireEvent.click(holdBtn)
    expect(
      container.querySelector('.confirmstep'),
      'Positive control 2: bare assistive click after >450ms slow refusal must open .confirmstep',
    ).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Positive control 3: Off-button pointerup(window) while in-flight + fast 20ms 422 allows immediate bare assistive click
    fireEvent.pointerDown(holdBtn, {
      button: 0, isPrimary: true, pointerId: 35, pointerType: 'touch',
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(replies).toHaveLength(3)
    fireEvent.pointerUp(window, {
      button: 0, isPrimary: true, pointerId: 35, pointerType: 'touch',
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(20) })
    await act(async () => {
      replies[2].resolve(json({ detail: [{ loc: ['body', 'reason'], msg: 'invalid' }] }, 422))
    })
    expect(holdBtn.disabled).toBe(false)
    fireEvent.click(holdBtn)
    expect(
      container.querySelector('.confirmstep'),
      'Positive control 3: bare assistive click after off-button pointerup + fast 422 must open .confirmstep',
    ).toBeTruthy()
  })

  it('FINDING-3: Confirm button must preventDefault modified Enter/Space chords and auto-repeated Enter/Space while keeping unmodified activation intact', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return json({ detail: 'kept standing for witness' }, 409)
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(container.querySelector(`#put-${QID_1}`)!, {
      target: { value: 'Checking Confirm keyboard modifier and repeat guards.' },
    })
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const step = container.querySelector('.confirmstep') as HTMLElement
    const confirmBtn = within(step).getByRole('button', { name: /Confirm: put it back/ })
    confirmBtn.focus()

    for (const spec of [
      { key: 'Enter', code: 'Enter' },
      { key: ' ', code: 'Space' },
      { key: '\u00a0', code: 'Space' },
    ]) {
      for (const mods of [
        { shiftKey: true },
        { ctrlKey: true },
        { metaKey: true },
        { altKey: true },
        { repeat: true },
      ]) {
        const down = new KeyboardEvent('keydown', {
          ...spec, bubbles: true, cancelable: true, ...mods,
        })
        act(() => { confirmBtn.dispatchEvent(down) })
        expect(
          down.defaultPrevented,
          `Confirm keydown key=${JSON.stringify(spec.key)} code=${spec.code} ${JSON.stringify(mods)} must be preventDefault-ed`,
        ).toBe(true)
      }
    }

    for (const mods of [
      { shiftKey: true },
      { ctrlKey: true },
      { metaKey: true },
      { altKey: true },
    ]) {
      const up = new KeyboardEvent('keyup', {
        key: ' ', code: 'Space', bubbles: true, cancelable: true, ...mods,
      })
      act(() => { confirmBtn.dispatchEvent(up) })
      expect(
        up.defaultPrevented,
        `Confirm keyup Space ${JSON.stringify(mods)} must be preventDefault-ed`,
      ).toBe(true)
    }

    // Positive control: unmodified non-repeat Enter and Space remain un-prevented so native button activation works
    const plainEnter = new KeyboardEvent('keydown', {
      key: 'Enter', code: 'Enter', bubbles: true, cancelable: true,
    })
    const plainSpace = new KeyboardEvent('keydown', {
      key: ' ', code: 'Space', bubbles: true, cancelable: true,
    })
    const plainSpaceUp = new KeyboardEvent('keyup', {
      key: ' ', code: 'Space', bubbles: true, cancelable: true,
    })
    act(() => {
      confirmBtn.dispatchEvent(plainEnter)
      confirmBtn.dispatchEvent(plainSpace)
      confirmBtn.dispatchEvent(plainSpaceUp)
    })
    expect(plainEnter.defaultPrevented, 'unmodified Enter must stay un-prevented').toBe(false)
    expect(plainSpace.defaultPrevented, 'unmodified Space keydown must stay un-prevented').toBe(false)
    expect(plainSpaceUp.defaultPrevented, 'unmodified Space keyup must stay un-prevented').toBe(false)
    expect(postCount).toBe(0)
  })
})
