// Independent adversarial attack witnesses for PR 3819 (`Quarantine.tsx`).
// Covers:
//   1. FINDING-1A: off-button window pointerup / pointercancel fails to abort
//      active 900ms hold, committing POST /readmit after the operator released.
//   2. FINDING-1B: window blur and visualViewport scroll/resize fail to abort
//      active 900ms pointer/Space holds, committing POST /readmit while away.
//   3. FINDING-2: `.confirmstep` onBlur(relatedTarget=null) unmounts Confirm
//      and Cancel during mousedown before click on macOS Safari / Firefox.
//   4. FINDING-3: `armHeldWatcher()` omits window blur teardown, leaking
//      global listeners and swallowing the next ruling 961 bare assistive `.click()`.
//   5. FINDING-4A: render-to-effect `reason` edit race commits stale replaced
//      reason at HOLD_MS, and mid-hold edit leaks trailing click into confirm.
//   6. FINDING-4B: modifier+pointerDown chords (including macOS Ctrl+click)
//      arm & commit the 900ms hold and hijack contextmenu.
//   7. FINDING-5: rejected 900ms hold (409/500/network) strands focus on
//      document.body instead of returning focus to Hold to put it back.
//
// Fictional handles, refs, and UUIDs only (`dean-rivera`, `example.edu`).
import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { useLayoutEffect } from 'react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { HOLD_MS, Quarantine } from './Quarantine'
import type { OpenQuarantine, Quarantined, Seat } from './Quarantine'
import { Drafts, SeatMemoryScope, useDraft, useSeatMemory } from './session'

const NOW = new Date('2026-12-21T06:00:00.000Z')
const QID_1 = 'cccccccc-0000-4000-8000-000000000961'
const SEAT_A: Seat = { handle: 'dean-rivera', display_name: 'Dean Rivera' }

function row(over: Partial<Quarantined> = {}): Quarantined {
  return {
    quarantine_id: QID_1,
    reason: 'undrainable intake_overflow row: ValueError',
    quarantined_at: '2026-12-21T05:00:00.000Z',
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

describe('PR 3819 adversarial attack witnesses — Quarantine.tsx', () => {
  it('FINDING-1A: off-button window pointerup and pointercancel abort active 900ms pointer hold without breaking multi-pointer isolation', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ detail: 'standing for probe' }, 409)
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
      target: { value: 'Checking off-button pointer release safety.' },
    })

    // 1. Primary pointer releases off-button (document.body) without pointerLeave reaching holdBtn
    fireEvent.pointerDown(holdBtn, {
      button: 0, isPrimary: true, pointerId: 11, pointerType: 'touch',
    })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerUp(document.body, {
      button: 0, isPrimary: true, pointerId: 11, pointerType: 'touch',
    })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(posts).toHaveLength(0)

    // 2. Primary pointer cancels off-button (window) during active hold
    fireEvent.pointerDown(holdBtn, {
      button: 0, isPrimary: true, pointerId: 12, pointerType: 'touch',
    })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerCancel(window, {
      isPrimary: true, pointerId: 12, pointerType: 'touch',
    })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(posts).toHaveLength(0)

    // 3. Negative control: secondary pointer (pointerId=99) releasing off-button does NOT abort primary hold (pointerId=13)
    fireEvent.pointerDown(holdBtn, {
      button: 0, isPrimary: true, pointerId: 13, pointerType: 'touch',
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(300) })
    fireEvent.pointerUp(document.body, {
      button: 0, isPrimary: false, pointerId: 99, pointerType: 'touch',
    })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(posts).toHaveLength(1)
  })

  it('FINDING-1B: window blur and visualViewport scroll/resize abort active 900ms pointer and Space holds with zero leaked listeners', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
        return json({ disposition: 'admitted' })
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })

    const fakeVV = new EventTarget()
    const origVVDesc = Object.getOwnPropertyDescriptor(window, 'visualViewport')
    let vvListeners = 0
    const origVVAdd = fakeVV.addEventListener.bind(fakeVV)
    const origVVRem = fakeVV.removeEventListener.bind(fakeVV)
    vi.spyOn(fakeVV, 'addEventListener').mockImplementation((type, listener, opts) => {
      vvListeners += 1
      return origVVAdd(type, listener, opts)
    })
    vi.spyOn(fakeVV, 'removeEventListener').mockImplementation((type, listener, opts) => {
      vvListeners -= 1
      return origVVRem(type, listener, opts)
    })
    Object.defineProperty(window, 'visualViewport', {
      value: fakeVV,
      configurable: true,
    })

    try {
      const { container } = render(
        <main className="console"><Quarantine seat={SEAT_A} /></main>,
      )
      await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
      vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
      vi.setSystemTime(NOW)

      const reasonInput = container.querySelector(`#put-${QID_1}`) as HTMLInputElement
      const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
      fireEvent.change(reasonInput, {
        target: { value: 'Checking window blur and visualViewport abort.' },
      })

      // 1. Active pointer hold (focus remains on reasonInput, Safari/Firefox pattern) + window blur while tab stays visible
      reasonInput.focus()
      fireEvent.pointerDown(holdBtn, {
        button: 0, isPrimary: true, pointerId: 21, pointerType: 'mouse',
      })
      expect(holdBtn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })
      act(() => { window.dispatchEvent(new Event('blur')) })
      expect(holdBtn.classList.contains('holding')).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
      expect(postCount).toBe(0)

      // 2. Active Space hold + window blur (window loses focus without element blur firing)
      holdBtn.focus()
      fireEvent.keyDown(holdBtn, { key: ' ' })
      expect(holdBtn.classList.contains('holding')).toBe(true)
      await act(async () => { await vi.advanceTimersByTimeAsync(300) })
      act(() => { window.dispatchEvent(new Event('blur')) })
      expect(holdBtn.classList.contains('holding')).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
      expect(postCount).toBe(0)

      // 3. Active pointer hold + visualViewport scroll & resize (mobile pinch-zoom / keyboard pan)
      for (const vvEvent of ['scroll', 'resize'] as const) {
        fireEvent.pointerDown(holdBtn, {
          button: 0, isPrimary: true, pointerId: 22, pointerType: 'touch',
        })
        expect(holdBtn.classList.contains('holding')).toBe(true)
        await act(async () => { await vi.advanceTimersByTimeAsync(300) })
        act(() => { fakeVV.dispatchEvent(new Event(vvEvent)) })
        expect(holdBtn.classList.contains('holding'), `vv ${vvEvent}`).toBe(false)
        await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
        expect(postCount, `vv ${vvEvent}`).toBe(0)
        // Clear pointer release watcher before next iteration
        fireEvent.pointerUp(document.body, { button: 0, isPrimary: true, pointerId: 22 })
      }
      expect(vvListeners).toBe(0)
    } finally {
      if (origVVDesc) {
        Object.defineProperty(window, 'visualViewport', origVVDesc)
      } else {
        delete (window as unknown as { visualViewport?: unknown }).visualViewport
      }
    }
  })

  it('FINDING-2: macOS Safari/Firefox mousedown -> blur(relatedTarget=null) on Confirm and Cancel inside .confirmstep does not unmount before click', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ disposition: 'admitted' })
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })

    const { container } = render(
      <main className="console"><Quarantine seat={SEAT_A} /></main>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())

    const reasonInput = container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, {
      target: { value: 'Safari/Firefox mouse confirmation test.' },
    })

    // 1. Negative control: blur(relatedTarget=null) from OUTSIDE .confirmstep still closes it
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const outsideStep = container.querySelector('.confirmstep') as HTMLElement
    expect(document.activeElement).toBe(outsideStep)
    fireEvent.pointerDown(document.body, { button: 0, isPrimary: true, pointerId: 1 })
    fireEvent.mouseDown(document.body, { button: 0 })
    fireEvent.blur(outsideStep, { relatedTarget: null })
    expect(container.querySelector('.confirmstep')).toBeNull()
    fireEvent.pointerUp(document.body, { button: 0, isPrimary: true, pointerId: 1 })
    fireEvent.mouseUp(document.body, { button: 0 })

    // 2. macOS Safari/Firefox mouse click on Cancel: mousedown blurs step with relatedTarget=null BEFORE click
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const stepCancel = container.querySelector('.confirmstep') as HTMLElement
    const cancelBtn = within(stepCancel).getByRole('button', { name: 'Cancel' }) as HTMLButtonElement
    expect(document.activeElement).toBe(stepCancel)
    fireEvent.pointerDown(cancelBtn, { button: 0, isPrimary: true, pointerId: 2 })
    fireEvent.mouseDown(cancelBtn, { button: 0 })
    fireEvent.blur(stepCancel, { relatedTarget: null })
    expect(cancelBtn.isConnected, 'Cancel must stay mounted until click fires').toBe(true)
    expect(container.querySelector('.confirmstep')).toBe(stepCancel)
    fireEvent.pointerUp(cancelBtn, { button: 0, isPrimary: true, pointerId: 2 })
    fireEvent.mouseUp(cancelBtn, { button: 0 })
    fireEvent.click(cancelBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    expect(document.activeElement).toBe(holdBtn)
    expect(posts).toHaveLength(0)

    // 3. macOS Safari/Firefox mouse click on Confirm: mousedown blurs step with relatedTarget=null BEFORE click
    fireEvent.keyDown(holdBtn, { key: 'Enter' })
    const stepConfirm = container.querySelector('.confirmstep') as HTMLElement
    const confirmBtn = within(stepConfirm).getByRole('button', {
      name: /Confirm: put it back/,
    }) as HTMLButtonElement
    expect(document.activeElement).toBe(stepConfirm)
    fireEvent.pointerDown(confirmBtn, { button: 0, isPrimary: true, pointerId: 3 })
    fireEvent.mouseDown(confirmBtn, { button: 0 })
    fireEvent.blur(stepConfirm, { relatedTarget: null })
    expect(confirmBtn.isConnected, 'Confirm must stay mounted until click fires').toBe(true)
    expect(container.querySelector('.confirmstep')).toBe(stepConfirm)
    fireEvent.pointerUp(confirmBtn, { button: 0, isPrimary: true, pointerId: 3 })
    fireEvent.mouseUp(confirmBtn, { button: 0 })
    fireEvent.click(confirmBtn)
    await waitFor(() => expect(posts).toHaveLength(1))
    expect(posts[0]).toEqual({
      url: `/api/console/quarantine/${QID_1}/readmit`,
      body: { reason: 'Safari/Firefox mouse confirmation test.' },
    })
  })

  it('FINDING-3: armHeldWatcher detaches all global listeners on window blur so off-window release never leaks or swallows next ruling 961 assistive click', async () => {
    const replies: Array<ReturnType<typeof deferred<Response>>> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') {
        const d = deferred<Response>()
        replies.push(d)
        return d.promise
      }
      return Promise.resolve(json({ quarantined: [row()] } satisfies OpenQuarantine))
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
      target: { value: 'Checking window blur teardown on armHeldWatcher.' },
    })

    // Leg A: Post-commit 409 + window blur (off-window pointer release, visibilityState stays visible)
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 31 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(replies).toHaveLength(1)
    expect(activeWin.get('pointerup')).toBe(1)

    act(() => { window.dispatchEvent(new Event('blur')) })
    expect(activeWin.get('pointerup') ?? 0).toBe(0)
    expect(activeWin.get('pointercancel') ?? 0).toBe(0)
    expect(activeWin.get('pagehide') ?? 0).toBe(0)
    expect(activeWin.get('blur') ?? 0).toBe(0)
    expect(activeDoc.get('visibilitychange') ?? 0).toBe(0)

    await act(async () => {
      replies[0].resolve(json({ detail: 'colleague already re-admitted' }, 409))
    })
    expect(holdBtn.disabled).toBe(false)
    // Bare assistive click() (no pointerdown) MUST immediately open .confirmstep!
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
    fireEvent.keyDown(container.querySelector('.confirmstep')!, { key: 'Escape' })
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Leg B: Mid-hold drag-off (pointerLeave -> cancelPointerHold -> armHeldWatcher) + off-window release (window blur)
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 32 })
    fireEvent.pointerLeave(holdBtn, { isPrimary: true, pointerId: 32 })
    expect(activeWin.get('pointerup')).toBe(1)
    act(() => { window.dispatchEvent(new Event('blur')) })
    expect(activeWin.get('pointerup') ?? 0).toBe(0)
    expect(activeWin.get('pointercancel') ?? 0).toBe(0)
    expect(activeWin.get('pagehide') ?? 0).toBe(0)
    expect(activeWin.get('blur') ?? 0).toBe(0)
    expect(activeDoc.get('visibilitychange') ?? 0).toBe(0)

    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeTruthy()
  })

  it('FINDING-4A: render-to-effect reason edit race never commits stale replaced reason, and mid-hold edit suppresses trailing click', async () => {
    const posts: Array<{ url: string; body: unknown }> = []
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
      const url = String(input)
      if (init?.method === 'POST') {
        posts.push({ url, body: JSON.parse(String(init.body)) })
        return json({ disposition: 'admitted' })
      }
      return json({ quarantined: [row()] } satisfies OpenQuarantine)
    })

    let fireDuringLayout = false
    function LayoutRaceProbe() {
      const [draft] = useDraft(`readmit:${QID_1}`)
      useLayoutEffect(() => {
        if (fireDuringLayout && draft === 'Corrected reason B.') {
          fireDuringLayout = false
          // Advance remaining 5ms synchronously inside useLayoutEffect —
          // AFTER React committed the updated reason, BEFORE passive useEffect cancels the timer!
          vi.advanceTimersByTime(5)
        }
      }, [draft])
      return null
    }

    const { container } = render(
      <SeatMemoryScope>
        <SeatHost seat={SEAT_A}>
          <Quarantine seat={SEAT_A} />
          <LayoutRaceProbe />
        </SeatHost>
      </SeatMemoryScope>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const reasonInput = container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement

    // Leg A: Edit reason at HOLD_MS - 5 -> timer fires before passive useEffect -> MUST NOT commit stale 'Initial draft A.'
    fireEvent.change(reasonInput, { target: { value: 'Initial draft A.' } })
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 41 })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS - 5) })
    fireDuringLayout = true
    fireEvent.change(reasonInput, { target: { value: 'Corrected reason B.' } })
    await act(async () => {
      await Promise.resolve()
      await Promise.resolve()
      await vi.advanceTimersByTimeAsync(HOLD_MS + 50)
    })
    expect(posts).toHaveLength(0)
    expect(holdBtn.classList.contains('holding')).toBe(false)
    // Lift pointer from aborted hold
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 41 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()

    // Leg B: Mid-hold reason edit at 400ms during pointer hold cancels AND suppresses trailing click
    fireEvent.pointerDown(holdBtn, { button: 0, isPrimary: true, pointerId: 42 })
    expect(holdBtn.classList.contains('holding')).toBe(true)
    await act(async () => { await vi.advanceTimersByTimeAsync(400) })
    fireEvent.change(reasonInput, { target: { value: 'Mid-hold edited reason C.' } })
    expect(holdBtn.classList.contains('holding')).toBe(false)
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 42 })
    fireEvent.click(holdBtn)
    expect(container.querySelector('.confirmstep')).toBeNull()
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(posts).toHaveLength(0)
  })

  it('FINDING-4B: modifier+pointerDown chords (including macOS Ctrl+click) never arm a 900ms hold or hijack contextmenu', async () => {
    let postCount = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation(async (_input, init) => {
      if (init?.method === 'POST') {
        postCount += 1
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
      target: { value: 'Checking modifier pointer chords.' },
    })

    for (const mods of [
      { ctrlKey: true },
      { altKey: true },
      { metaKey: true },
      { shiftKey: true },
    ]) {
      fireEvent.pointerDown(holdBtn, {
        button: 0, isPrimary: true, pointerId: 51, pointerType: 'mouse', ...mods,
      })
      expect(holdBtn.classList.contains('holding'), JSON.stringify(mods)).toBe(false)
      await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
      expect(postCount, JSON.stringify(mods)).toBe(0)
    }

    // macOS Ctrl+click context menu must remain unblocked
    fireEvent.pointerDown(holdBtn, {
      button: 0, isPrimary: true, pointerId: 52, pointerType: 'mouse', ctrlKey: true,
    })
    const ctxEv = new MouseEvent('contextmenu', {
      bubbles: true, cancelable: true, ctrlKey: true,
    })
    holdBtn.dispatchEvent(ctxEv)
    expect(ctxEv.defaultPrevented).toBe(false)
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS + 50) })
    expect(postCount).toBe(0)
  })

  it('FINDING-5: rejected 900ms hold (Space or Safari reasonInput pointer hold) restores focus from document.body to hold button without stealing moved focus', async () => {
    const replies = [deferred<Response>(), deferred<Response>(), deferred<Response>()]
    let postIdx = 0
    vi.spyOn(globalThis, 'fetch').mockImplementation((_input, init) => {
      if (init?.method === 'POST') return replies[postIdx++].promise
      return Promise.resolve(json({ quarantined: [row()] } satisfies OpenQuarantine))
    })

    const { container } = render(
      <div>
        <button type="button" id="outside-control">Outside control</button>
        <main className="console"><Quarantine seat={SEAT_A} /></main>
      </div>,
    )
    await waitFor(() => expect(container.querySelector(`#put-${QID_1}`)).toBeTruthy())
    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'] })
    vi.setSystemTime(NOW)

    const outsideBtn = container.querySelector('#outside-control') as HTMLButtonElement
    const reasonInput = container.querySelector(`#put-${QID_1}`) as HTMLInputElement
    const holdBtn = container.querySelector(`#readmit-${QID_1}`) as HTMLButtonElement
    fireEvent.change(reasonInput, { target: { value: 'Checking 900ms hold refusal focus.' } })

    // Leg A: Space hold -> button disables -> browser drops focus to document.body -> 409 restores focus to holdBtn
    holdBtn.focus()
    expect(document.activeElement).toBe(holdBtn)
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.keyUp(holdBtn, { key: ' ' })
    expect(holdBtn.disabled).toBe(true)
    holdBtn.disabled = false
    holdBtn.blur()
    holdBtn.disabled = true
    expect(document.activeElement).toBe(document.body)

    await act(async () => {
      replies[0].resolve(json({ detail: 'colleague already re-admitted' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(container.querySelector('.escact .refused')?.textContent).toBe('colleague already re-admitted')
    expect(document.activeElement).toBe(holdBtn)

    // Leg B: macOS Safari pointer hold while focus sits on reasonInput -> reasonInput disables -> 500 restores focus to holdBtn
    reasonInput.focus()
    expect(document.activeElement).toBe(reasonInput)
    fireEvent.pointerDown(holdBtn, {
      button: 0, isPrimary: true, pointerId: 61, pointerType: 'mouse',
    })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    expect(reasonInput.disabled).toBe(true)
    reasonInput.disabled = false
    reasonInput.blur()
    reasonInput.disabled = true
    expect(document.activeElement).toBe(document.body)

    await act(async () => {
      replies[1].resolve(json({ detail: 'upstream busy' }, 500))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(container.querySelector('.escact .refused')?.textContent).toBe('upstream busy')
    expect(document.activeElement).toBe(holdBtn)
    fireEvent.pointerUp(holdBtn, { button: 0, isPrimary: true, pointerId: 61 })

    // Leg C (Negative control): if operator intentionally moved focus to outsideBtn mid-flight, refusal MUST NOT steal focus
    holdBtn.focus()
    fireEvent.keyDown(holdBtn, { key: ' ' })
    await act(async () => { await vi.advanceTimersByTimeAsync(HOLD_MS) })
    fireEvent.keyUp(holdBtn, { key: ' ' })
    outsideBtn.focus()
    expect(document.activeElement).toBe(outsideBtn)

    await act(async () => {
      replies[2].resolve(json({ detail: 'still refused' }, 409))
      await Promise.resolve()
      await Promise.resolve()
    })
    expect(document.activeElement).toBe(outsideBtn)
  })
})
