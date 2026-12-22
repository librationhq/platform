import { StrictMode, useState } from 'react'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

import {
  DEFAULT_ABORTED_HOLD_CLICK_MS,
  DEFAULT_COMPAT_CLICK_MS,
  FREEZE_HOLD_MS,
  HOLD_MS,
  RETARGET_FUZZ_PX,
  SHIFT_TOLERANCE_PX,
  createHoldToSignStore,
  hasModifierKey,
  isEnterKey,
  isPointerOnControl,
  isSpaceKey,
  pointMoved,
  readPoint,
  rectShifted,
  useHoldToSignCeremony,
  type HoldToSignStore,
} from './holdToSign'

function makeRect(left: number, top: number, width = 120, height = 40): DOMRect {
  return {
    left,
    top,
    right: left + width,
    bottom: top + height,
    width,
    height,
    x: left,
    y: top,
    toJSON: () => ({}),
  }
}

function deferred<T = void>() {
  let resolve!: (value: T | PromiseLike<T>) => void
  let reject!: (reason?: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

function makeTouch(identifier: number, clientX = 150, clientY = 220): Touch {
  return {
    identifier,
    clientX,
    clientY,
    screenX: clientX,
    screenY: clientY,
    pageX: clientX,
    pageY: clientY,
    radiusX: 1,
    radiusY: 1,
    rotationAngle: 0,
    force: 1,
    target: document.body,
  } as Touch
}

function dispatchWindowPointer(
  type: 'pointerup' | 'pointercancel',
  init: {
    pointerId?: number
    pointerType?: string
    isPrimary?: boolean
    button?: number
    clientX?: number
    clientY?: number
  } = {},
) {
  const ev = new Event(type, { bubbles: true, cancelable: true }) as PointerEvent
  Object.defineProperty(ev, 'pointerId', { value: init.pointerId !== undefined ? init.pointerId : 1 })
  Object.defineProperty(ev, 'pointerType', { value: init.pointerType !== undefined ? init.pointerType : 'touch' })
  Object.defineProperty(ev, 'isPrimary', { value: init.isPrimary !== undefined ? init.isPrimary : true })
  Object.defineProperty(ev, 'button', { value: init.button !== undefined ? init.button : 0 })
  if (init.clientX !== undefined) Object.defineProperty(ev, 'clientX', { value: init.clientX })
  if (init.clientY !== undefined) Object.defineProperty(ev, 'clientY', { value: init.clientY })
  window.dispatchEvent(ev)
}

function dispatchWindowTouch(
  type: 'touchend' | 'touchcancel',
  changedTouches: Touch[],
  touches: Touch[] = [],
) {
  const ev = new Event(type, { bubbles: true, cancelable: true }) as TouchEvent
  Object.defineProperty(ev, 'changedTouches', { value: changedTouches })
  Object.defineProperty(ev, 'touches', { value: touches })
  window.dispatchEvent(ev)
}

function dispatchPointerOnElement(
  el: HTMLElement,
  type: 'pointerdown' | 'pointermove' | 'pointerup' | 'pointercancel' | 'pointerleave',
  init: {
    pointerId?: number
    pointerType?: string
    isPrimary?: boolean
    button?: number
    clientX?: number
    clientY?: number
  } = {},
) {
  const ev = new Event(type, { bubbles: type !== 'pointerleave', cancelable: true }) as PointerEvent
  Object.defineProperty(ev, 'pointerId', { value: init.pointerId !== undefined ? init.pointerId : 1 })
  Object.defineProperty(ev, 'pointerType', { value: init.pointerType !== undefined ? init.pointerType : 'touch' })
  Object.defineProperty(ev, 'isPrimary', { value: init.isPrimary !== undefined ? init.isPrimary : true })
  Object.defineProperty(ev, 'button', { value: init.button !== undefined ? init.button : 0 })
  if (init.clientX !== undefined) Object.defineProperty(ev, 'clientX', { value: init.clientX })
  if (init.clientY !== undefined) Object.defineProperty(ev, 'clientY', { value: init.clientY })
  el.dispatchEvent(ev)
}

function dispatchTouchOnElement(
  el: HTMLElement,
  type: 'touchstart' | 'touchmove' | 'touchend' | 'touchcancel',
  changedTouches: Touch[],
  touches: Touch[] = changedTouches,
) {
  const ev = new Event(type, { bubbles: true, cancelable: true }) as TouchEvent
  Object.defineProperty(ev, 'changedTouches', { value: changedTouches })
  Object.defineProperty(ev, 'touches', { value: touches })
  el.dispatchEvent(ev)
}

type HarnessProps = {
  id?: string
  holdMs?: number
  ready?: boolean
  busy?: boolean
  draftKey?: string
  seatEpoch?: number
  ceremonyKey?: string
  store?: HoldToSignStore
  onCommit: () => Promise<void> | void
  clockNow?: () => number
}

function CeremonyHarness({
  id = 'act',
  holdMs = HOLD_MS,
  ready = true,
  busy = false,
  draftKey = 'draft-1',
  seatEpoch = 1,
  ceremonyKey = 'withdraw:notice-1',
  store,
  onCommit,
  clockNow,
}: HarnessProps) {
  const ceremony = useHoldToSignCeremony({
    holdMs,
    ready,
    busy,
    draftKey,
    seatEpoch,
    ceremonyKey,
    store,
    onCommit,
    clockNow,
  })

  return (
    <div data-testid={`actrow-${id}`} className="actrow">
      <button
        type="button"
        data-testid={`hold-${id}`}
        ref={ceremony.controlRef}
        disabled={!ready || busy || ceremony.localSending}
        data-holding={ceremony.holding ? 'yes' : 'no'}
        data-sending={ceremony.localSending ? 'yes' : 'no'}
        {...ceremony.holdButtonProps}
      >
        Hold {id}
      </button>
      {ceremony.confirming && (
        <div
          data-testid={`step-${id}`}
          className="confirmstep"
          data-stale={ceremony.staleConfirm ? 'yes' : 'no'}
          {...ceremony.confirmStepProps}
        >
          <button
            type="button"
            data-testid={`confirm-${id}`}
            {...ceremony.confirmButtonProps}
          >
            Confirm {id}
          </button>
          <button
            type="button"
            data-testid={`cancel-${id}`}
            {...ceremony.cancelButtonProps}
          >
            Cancel {id}
          </button>
        </div>
      )}
      <button type="button" data-testid={`outside-${id}`}>
        Outside {id}
      </button>
    </div>
  )
}

function TwinPeersHarness({
  onCommitA,
  onCommitB,
  store,
}: {
  onCommitA: () => Promise<void> | void
  onCommitB: () => Promise<void> | void
  store?: HoldToSignStore
}) {
  const [busyA, setBusyA] = useState(false)
  const [busyB, setBusyB] = useState(false)
  const sharedBusy = busyA || busyB

  const runA = async () => {
    setBusyA(true)
    try {
      await onCommitA()
    } finally {
      setBusyA(false)
    }
  }
  const runB = async () => {
    setBusyB(true)
    try {
      await onCommitB()
    } finally {
      setBusyB(false)
    }
  }

  return (
    <div>
      <CeremonyHarness
        id="a"
        busy={sharedBusy}
        draftKey="draft-a"
        ceremonyKey="withdraw:notice-a"
        store={store}
        onCommit={runA}
      />
      <CeremonyHarness
        id="b"
        busy={sharedBusy}
        draftKey="draft-b"
        ceremonyKey="withdraw:notice-b"
        store={store}
        onCommit={runB}
      />
    </div>
  )
}

afterEach(() => {
  cleanup()
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('holdToSign pure geometry, pointer, and keyboard helpers', () => {
  it('readPoint accepts all finite coordinates including (0, 0) and rejects non-finite values', () => {
    expect(readPoint({ clientX: 0, clientY: 0 })).toEqual({ x: 0, y: 0 })
    expect(readPoint({ clientX: -12, clientY: 34.5 })).toEqual({ x: -12, y: 34.5 })
    expect(readPoint({ clientX: Number.NaN, clientY: 0 })).toBeNull()
    expect(readPoint({ clientX: 10, clientY: Number.POSITIVE_INFINITY })).toBeNull()
    expect(readPoint({ clientX: '10', clientY: 20 })).toBeNull()
    expect(readPoint(null)).toBeNull()
    expect(readPoint(undefined)).toBeNull()
  })

  it('pointMoved and rectShifted enforce SHIFT_TOLERANCE_PX = 4 including (0, 0)', () => {
    expect(SHIFT_TOLERANCE_PX).toBe(4)
    expect(pointMoved({ x: 100, y: 200 }, { x: 104, y: 200 })).toBe(false)
    expect(pointMoved({ x: 100, y: 200 }, { x: 105, y: 200 })).toBe(true)
    expect(pointMoved({ x: 100, y: 200 }, { x: 0, y: 0 })).toBe(true)

    const base = { left: 100, top: 200, right: 220, bottom: 240, width: 120, height: 40 }
    expect(rectShifted(base, { ...base, left: 104, right: 224 })).toBe(false)
    expect(rectShifted(base, { ...base, left: 105, right: 225 })).toBe(true)
    expect(rectShifted(base, { ...base, top: 205, bottom: 245 })).toBe(true)
  })

  it('isPointerOnControl enforces bounds even under implicit touch capture and disabled-ancestor retargeting', () => {
    expect(RETARGET_FUZZ_PX).toBe(12)
    const parent = document.createElement('div')
    const btn = document.createElement('button')
    const child = document.createElement('span')
    const sibling = document.createElement('button')
    btn.appendChild(child)
    parent.appendChild(btn)
    parent.appendChild(sibling)
    document.body.appendChild(parent)
    btn.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    // Inside bounds with direct target
    expect(isPointerOnControl(btn, { target: child, clientX: 150, clientY: 220 })).toBe(true)
    // Implicit touch pointer capture: target is still inside btn, but coords dragged off to (10, 10)
    expect(isPointerOnControl(btn, { target: btn, clientX: 10, clientY: 10 })).toBe(false)
    expect(isPointerOnControl(btn, { target: btn, clientX: 0, clientY: 0 })).toBe(false)

    // Enabled button: ancestor target is NOT treated as on control
    expect(isPointerOnControl(btn, { target: parent, clientX: 150, clientY: 220 })).toBe(false)

    // Disabled button: ancestor-retargeted pointerup uses RETARGET_FUZZ_PX = 12 via target.contains(el)
    btn.disabled = true
    expect(isPointerOnControl(btn, { target: parent, clientX: 90, clientY: 220 })).toBe(true)
    expect(isPointerOnControl(btn, { target: parent, clientX: 87, clientY: 220 })).toBe(false)
    expect(isPointerOnControl(btn, { target: parent, clientX: 10, clientY: 10 })).toBe(false)
    expect(isPointerOnControl(btn, { target: sibling, clientX: 150, clientY: 220 })).toBe(false)

    // Non-Node targets never throw
    expect(isPointerOnControl(btn, { target: window, clientX: 150, clientY: 220 })).toBe(true)
    expect(isPointerOnControl(btn, { target: window, clientX: 10, clientY: 10 })).toBe(false)
    expect(isPointerOnControl(btn, { target: null })).toBe(false)

    parent.remove()
  })

  it('symmetric keyboard predicates match Enter/NumpadEnter and all Space spellings', () => {
    expect(isEnterKey({ key: 'Enter' })).toBe(true)
    expect(isEnterKey({ key: 'Enter', code: 'NumpadEnter' })).toBe(true)
    expect(isEnterKey({ key: '', code: 'NumpadEnter' })).toBe(true)
    expect(isEnterKey({ key: 'Escape' })).toBe(false)

    for (const ev of [
      { key: ' ' },
      { key: '\u00a0' },
      { key: 'Space' },
      { key: 'Spacebar' },
      { key: '', code: 'Space' },
    ]) {
      expect(isSpaceKey(ev)).toBe(true)
    }
    expect(isSpaceKey({ key: 'Enter' })).toBe(false)
    expect(hasModifierKey({ shiftKey: true })).toBe(true)
    expect(hasModifierKey({ ctrlKey: true })).toBe(true)
    expect(hasModifierKey({ metaKey: true })).toBe(true)
    expect(hasModifierKey({ altKey: true })).toBe(true)
    expect(hasModifierKey({})).toBe(false)
  })
})

describe('core hold-to-sign and two-step confirm ceremony', () => {
  it('commits on 900ms hold, ignores early release, and supports FREEZE_HOLD_MS = 3000', async () => {
    vi.useFakeTimers()
    const onCommit = vi.fn()
    const { rerender } = render(<CeremonyHarness onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')

    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', { pointerId: 1, pointerType: 'mouse' })
      vi.advanceTimersByTime(HOLD_MS - 1)
    })
    expect(onCommit).not.toHaveBeenCalled()
    expect(holdBtn.getAttribute('data-holding')).toBe('yes')

    await act(async () => {
      vi.advanceTimersByTime(1)
      await Promise.resolve()
    })
    expect(onCommit).toHaveBeenCalledTimes(1)
    expect(holdBtn.getAttribute('data-holding')).toBe('no')

    // Release prior pointer cleanly before starting freeze hold
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerup', { pointerId: 1, pointerType: 'mouse' })
    })

    // Freeze switch duration = 3000ms
    const onFreeze = vi.fn()
    rerender(<CeremonyHarness holdMs={FREEZE_HOLD_MS} onCommit={onFreeze} />)
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', { pointerId: 2, pointerType: 'mouse' })
      vi.advanceTimersByTime(HOLD_MS)
    })
    expect(onFreeze).not.toHaveBeenCalled()
    await act(async () => {
      vi.advanceTimersByTime(FREEZE_HOLD_MS - HOLD_MS)
      await Promise.resolve()
    })
    expect(onFreeze).toHaveBeenCalledTimes(1)
  })

  it('keyboard Space hold, Enter/NumpadEnter confirm step, focus discipline, and modified/repeated rejection', async () => {
    vi.useFakeTimers()
    const onCommit = vi.fn()
    render(<CeremonyHarness onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')

    // Modified and repeated Space/Enter are prevented and ignored
    for (const bad of [
      { key: ' ', shiftKey: true },
      { key: ' ', ctrlKey: true },
      { key: ' ', repeat: true },
      { key: 'Enter', metaKey: true },
      { key: 'Enter', altKey: true },
      { key: 'Enter', repeat: true },
    ]) {
      const ev = new KeyboardEvent('keydown', { bubbles: true, cancelable: true, ...bad })
      act(() => { holdBtn.dispatchEvent(ev) })
      expect(ev.defaultPrevented).toBe(true)
    }
    expect(holdBtn.getAttribute('data-holding')).toBe('no')
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Clean Space hold for 900ms commits
    await act(async () => {
      fireEvent.keyDown(holdBtn, { key: '\u00a0' })
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(onCommit).toHaveBeenCalledTimes(1)
    act(() => { fireEvent.keyUp(holdBtn, { key: '\u00a0' }) })

    // NumpadEnter opens confirm step and focuses the step container, NEVER Confirm
    act(() => { fireEvent.keyDown(holdBtn, { key: 'Enter', code: 'NumpadEnter' }) })
    const step = screen.getByTestId('step-act')
    const confirmBtn = screen.getByTestId('confirm-act')
    expect(document.activeElement).toBe(step)
    expect(document.activeElement).not.toBe(confirmBtn)

    // Second Enter while focus is on step commits nothing
    act(() => { fireEvent.keyDown(step, { key: 'Enter' }) })
    expect(onCommit).toHaveBeenCalledTimes(1)

    // Modified/repeated Enter and Space on Confirm call preventDefault and do not commit
    for (const bad of [
      { key: 'Enter', ctrlKey: true },
      { key: 'Enter', repeat: true },
      { key: ' ', shiftKey: true },
      { key: ' ', repeat: true },
    ]) {
      const ev = new KeyboardEvent('keydown', { bubbles: true, cancelable: true, ...bad })
      act(() => { confirmBtn.dispatchEvent(ev) })
      expect(ev.defaultPrevented).toBe(true)
    }
    act(() => { fireEvent.keyUp(confirmBtn, { key: ' ' }) })
    expect(onCommit).toHaveBeenCalledTimes(1)

    // Escape dismisses and returns focus to holdBtn
    act(() => { fireEvent.keyDown(step, { key: 'Escape' }) })
    expect(screen.queryByTestId('step-act')).toBeNull()
    expect(document.activeElement).toBe(holdBtn)

    // Re-open with Enter, activate Confirm via macOS NBSP Space keyDown + keyUp
    act(() => { fireEvent.keyDown(holdBtn, { key: 'Enter' }) })
    const confirmBtn2 = screen.getByTestId('confirm-act')
    await act(async () => {
      fireEvent.keyDown(confirmBtn2, { key: '\u00a0' })
      fireEvent.keyUp(confirmBtn2, { key: '\u00a0' })
      await Promise.resolve()
    })
    expect(onCommit).toHaveBeenCalledTimes(2)
  })

  it('recovers cleanly if onCommit rejects and prevents double-commit while in flight', async () => {
    const first = deferred<void>()
    const onCommit = vi.fn().mockReturnValueOnce(first.promise)
    render(<CeremonyHarness onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')

    act(() => { fireEvent.click(holdBtn) })
    const confirmBtn = screen.getByTestId('confirm-act')
    act(() => {
      fireEvent.click(confirmBtn)
      fireEvent.click(confirmBtn)
    })
    expect(onCommit).toHaveBeenCalledTimes(1)
    expect(confirmBtn).toHaveProperty('disabled', true)

    await act(async () => {
      first.reject(new Error('network refused'))
      await Promise.resolve()
    })
    expect(screen.queryByTestId('step-act')).toBeNull()
    expect(holdBtn.getAttribute('data-sending')).toBe('no')
  })
})

describe('issue 3837 R3 F1a/F1b/F1c — remount-persistent HoldToSignStore and leak-free dispose()', () => {
  it('F1a: fast 200 OK unmount/remount while finger stays down swallows trailing click after remount', async () => {
    vi.useFakeTimers()
    const store = createHoldToSignStore()
    const onCommit = vi.fn().mockResolvedValue(undefined)

    const { rerender } = render(
      <CeremonyHarness key="mount-1" store={store} onCommit={onCommit} />,
    )
    const btn1 = screen.getByTestId('hold-act')
    btn1.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    // Hold 900ms with touch -> commits while finger is still down
    act(() => {
      dispatchPointerOnElement(btn1, 'pointerdown', {
        pointerId: 7,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(onCommit).toHaveBeenCalledTimes(1)
    expect(store.getState('withdraw:notice-1')?.pointerHeldCommitted).toBe(true)

    // Fast 200 OK + re-read unmounts mount-1 and mounts mount-2 while finger is STILL down
    rerender(<div data-testid="re-reading" />)
    expect(screen.queryByTestId('hold-act')).toBeNull()

    rerender(<CeremonyHarness key="mount-2" store={store} onCommit={onCommit} />)
    const btn2 = screen.getByTestId('hold-act')
    btn2.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    // Finger finally lifts on the remounted button -> arms 450ms suppression
    act(() => {
      dispatchPointerOnElement(btn2, 'pointerup', {
        pointerId: 7,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    expect(store.getState('withdraw:notice-1')?.suppressNextClick).toBe(true)
    expect(store.getState('withdraw:notice-1')?.suppressClickUntil).toBeGreaterThan(0)

    // Trailing click arrives 100ms later -> SWALLOWED, .confirmstep NEVER opens unasked!
    act(() => {
      vi.advanceTimersByTime(100)
      fireEvent.click(btn2)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Subsequent genuine click works cleanly
    act(() => { fireEvent.click(btn2) })
    expect(screen.getByTestId('step-act')).toBeTruthy()
    store.dispose()
  })

  it('F1a (window release while unmounted): pointerup while unmounted still suppresses trailing click after remount', async () => {
    vi.useFakeTimers()
    const store = createHoldToSignStore()
    const onCommit = vi.fn().mockResolvedValue(undefined)

    const { rerender } = render(
      <CeremonyHarness key="m1" store={store} onCommit={onCommit} />,
    )
    const btn1 = screen.getByTestId('hold-act')
    btn1.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    act(() => {
      dispatchPointerOnElement(btn1, 'pointerdown', {
        pointerId: 9,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })

    // Unmount before finger lifts
    rerender(<div data-testid="empty" />)
    act(() => {
      dispatchWindowPointer('pointerup', {
        pointerId: 9,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    expect(store.getState('withdraw:notice-1')?.suppressNextClick).toBe(true)

    // Remount within 450ms and receive trailing click -> swallowed!
    rerender(<CeremonyHarness key="m2" store={store} onCommit={onCommit} />)
    const btn2 = screen.getByTestId('hold-act')
    act(() => {
      vi.advanceTimersByTime(50)
      fireEvent.click(btn2)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()
    store.dispose()
  })

  it('F1b: mid-hold >= 250ms re-read unmount/remount transfers release tracking to store and swallows trailing click', () => {
    vi.useFakeTimers()
    const store = createHoldToSignStore()
    const onCommit = vi.fn()

    const { rerender } = render(
      <CeremonyHarness key="m1" store={store} onCommit={onCommit} />,
    )
    const btn1 = screen.getByTestId('hold-act')
    btn1.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    act(() => {
      dispatchPointerOnElement(btn1, 'pointerdown', {
        pointerId: 11,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(DEFAULT_ABORTED_HOLD_CLICK_MS + 50)
    })

    // Background re-read unmounts and remounts component mid-hold
    rerender(<div data-testid="re-reading" />)
    expect(store.getState('withdraw:notice-1')?.pointerHeldCommitted).toBe(true)

    // Even advancing past 900ms never commits the unmounted hold
    act(() => { vi.advanceTimersByTime(HOLD_MS) })
    expect(onCommit).not.toHaveBeenCalled()

    rerender(<CeremonyHarness key="m2" store={store} onCommit={onCommit} />)
    const btn2 = screen.getByTestId('hold-act')
    btn2.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    // Lifting after remount arms 450ms suppression and swallows trailing click
    act(() => {
      dispatchPointerOnElement(btn2, 'pointerup', {
        pointerId: 11,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      fireEvent.click(btn2)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()
    expect(onCommit).not.toHaveBeenCalled()
    store.dispose()
  })

  it('F1c: cross-seat SEAT_A -> SEAT_B remount and seatEpoch switch preserve BOTH 450ms timed AND rAF suppression without leaking', async () => {
    vi.useFakeTimers()
    const store = createHoldToSignStore()
    const onCommit = vi.fn().mockResolvedValue(undefined)

    // Part 1: timed 450ms touch suppression across seatEpoch switch AND remount
    const { rerender } = render(
      <CeremonyHarness key="seat-a" seatEpoch={1} store={store} onCommit={onCommit} />,
    )
    const btnA = screen.getByTestId('hold-act')
    btnA.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    act(() => {
      dispatchPointerOnElement(btnA, 'pointerdown', {
        pointerId: 1,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    act(() => {
      dispatchPointerOnElement(btnA, 'pointerup', {
        pointerId: 1,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    expect(store.getState('withdraw:notice-1')?.suppressNextClick).toBe(true)
    expect(store.getState('withdraw:notice-1')?.suppressClickUntil).toBeGreaterThan(0)

    // Switch SEAT_A -> SEAT_B (remount + seatEpoch=2)
    rerender(<div />)
    rerender(<CeremonyHarness key="seat-b" seatEpoch={2} store={store} onCommit={onCommit} />)
    const btnB = screen.getByTestId('hold-act')
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS - 50)
      fireEvent.click(btnB)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Part 2: single-frame rAF mouse suppression (suppressClickUntil === 0) across seatEpoch switch & remount
    const rafCallbacks: Array<{ id: number; cb: FrameRequestCallback }> = []
    let nextRafId = 100
    const rafSpy = vi.spyOn(window, 'requestAnimationFrame').mockImplementation((cb) => {
      const id = nextRafId
      nextRafId += 1
      rafCallbacks.push({ id, cb })
      return id
    })
    const cancelRafSpy = vi.spyOn(window, 'cancelAnimationFrame').mockImplementation((id) => {
      const idx = rafCallbacks.findIndex((entry) => entry.id === id)
      if (idx >= 0) rafCallbacks.splice(idx, 1)
    })

    btnB.getBoundingClientRect = () => makeRect(100, 200, 120, 40)
    act(() => {
      dispatchPointerOnElement(btnB, 'pointerdown', {
        pointerId: 2,
        pointerType: 'mouse',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    act(() => {
      dispatchPointerOnElement(btnB, 'pointerup', {
        pointerId: 2,
        pointerType: 'mouse',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    expect(store.getState('withdraw:notice-1')?.suppressNextClick).toBe(true)
    expect(store.getState('withdraw:notice-1')?.suppressClickUntil).toBe(0)
    expect(rafSpy).toHaveBeenCalled()

    // Switch to seatEpoch=3 via prop update AND remount before next animation frame
    rerender(<CeremonyHarness key="seat-b" seatEpoch={3} store={store} onCommit={onCommit} />)
    rerender(<div />)
    rerender(<CeremonyHarness key="seat-c" seatEpoch={4} store={store} onCommit={onCommit} />)
    expect(store.getState('withdraw:notice-1')?.suppressNextClick).toBe(true)
    expect(store.getState('withdraw:notice-1')?.suppressClickUntil).toBe(0)

    // Same-frame trailing click on SEAT_C is swallowed and cancels the rAF cleanly
    const btnC = screen.getByTestId('hold-act')
    act(() => { fireEvent.click(btnC) })
    expect(screen.queryByTestId('step-act')).toBeNull()
    expect(cancelRafSpy).toHaveBeenCalled()
    expect(rafCallbacks).toHaveLength(0)

    store.dispose()
  })

  it('store.dispose() and fallback store unmount achieve 100% capture-flag symmetry with zero leaked listeners or rAFs', async () => {
    vi.useFakeTimers()
    const activeListeners = new Map<string, number>()
    const normCapture = (opts?: boolean | AddEventListenerOptions): boolean => {
      if (typeof opts === 'boolean') return opts
      if (opts && typeof opts === 'object') return Boolean(opts.capture)
      return false
    }
    const origWinAdd = window.addEventListener.bind(window)
    const origWinRem = window.removeEventListener.bind(window)
    const origDocAdd = document.addEventListener.bind(document)
    const origDocRem = document.removeEventListener.bind(document)

    const bump = (scope: string, type: string, capture: boolean, delta: number) => {
      const k = `${scope}:${type}:${capture ? 'cap' : 'bub'}`
      const next = (activeListeners.get(k) !== undefined ? (activeListeners.get(k) as number) : 0) + delta
      if (next === 0) activeListeners.delete(k)
      else activeListeners.set(k, next)
    }

    vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
      bump('win', String(type), normCapture(options), 1)
      origWinAdd(type, listener, options)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
      bump('win', String(type), normCapture(options), -1)
      origWinRem(type, listener, options)
    })
    vi.spyOn(document, 'addEventListener').mockImplementation((type, listener, options) => {
      bump('doc', String(type), normCapture(options), 1)
      origDocAdd(type, listener, options)
    })
    vi.spyOn(document, 'removeEventListener').mockImplementation((type, listener, options) => {
      bump('doc', String(type), normCapture(options), -1)
      origDocRem(type, listener, options)
    })

    const activeRafs = new Set<number>()
    let rafSeq = 1
    vi.spyOn(window, 'requestAnimationFrame').mockImplementation(() => {
      const id = rafSeq
      rafSeq += 1
      activeRafs.add(id)
      return id
    })
    vi.spyOn(window, 'cancelAnimationFrame').mockImplementation((id) => {
      activeRafs.delete(id)
    })

    // 1. External store: active watchPointerRelease + active rAF -> dispose() tears everything down
    const store = createHoldToSignStore()
    const onCommit = vi.fn().mockResolvedValue(undefined)
    const { unmount } = render(<CeremonyHarness store={store} onCommit={onCommit} />)
    const btn = screen.getByTestId('hold-act')
    act(() => {
      dispatchPointerOnElement(btn, 'pointerdown', { pointerId: 1, pointerType: 'mouse' })
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    // Also trigger mouse pointerup to arm rAF, then start another hold and unmount
    act(() => {
      dispatchPointerOnElement(btn, 'pointerup', { pointerId: 1, pointerType: 'mouse' })
    })
    expect(activeRafs.size).toBe(1)
    unmount()
    store.dispose()
    expect(activeRafs.size).toBe(0)
    expect([...activeListeners.entries()].filter(([k]) => !k.startsWith('win:error'))).toEqual([])

    // 2. Default per-component fallback store (omitting `store`): unmount tears everything down
    const view2 = render(<CeremonyHarness onCommit={onCommit} />)
    const btn2 = screen.getByTestId('hold-act')
    act(() => {
      dispatchPointerOnElement(btn2, 'pointerdown', { pointerId: 2, pointerType: 'mouse' })
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    act(() => {
      dispatchPointerOnElement(btn2, 'pointerup', { pointerId: 2, pointerType: 'mouse' })
    })
    expect(activeRafs.size).toBe(1)
    view2.unmount()
    expect(activeRafs.size).toBe(0)
    expect([...activeListeners.entries()].filter(([k]) => !k.startsWith('win:error'))).toEqual([])
  })
})

describe('issue 3837 R3 F2a/F2b and disabled-button ancestor retargeting', () => {
  it('F2a: dragging far off .confirmstep to (10, 10) under implicit touch capture dismisses cleanly without hijacking focus', () => {
    const onCommit = vi.fn()
    render(<CeremonyHarness onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')

    act(() => { fireEvent.click(holdBtn) })
    const step = screen.getByTestId('step-act')
    const confirmBtn = screen.getByTestId('confirm-act')
    step.getBoundingClientRect = () => makeRect(100, 200, 200, 80)

    // Touch down on confirmBtn, drag far off to (10, 10), release with target STILL confirmBtn
    act(() => {
      dispatchPointerOnElement(confirmBtn, 'pointerdown', {
        pointerId: 3,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 230,
      })
      dispatchPointerOnElement(confirmBtn, 'pointerup', {
        pointerId: 3,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 10,
        clientY: 10,
      })
    })
    expect(screen.queryByTestId('step-act')).toBeNull()
    expect(onCommit).not.toHaveBeenCalled()
    expect(document.activeElement).not.toBe(holdBtn)
  })

  it('F2b: dragging far off holdBtn to (10, 10) under implicit capture clears suppression so bare assistive click works immediately', async () => {
    vi.useFakeTimers()
    const onCommit = vi.fn().mockResolvedValue(undefined)
    render(<CeremonyHarness onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')
    holdBtn.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 4,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(onCommit).toHaveBeenCalledTimes(1)

    // Drag far off holdBtn to (10, 10) while target remains holdBtn (implicit touch capture)
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 4,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 10,
        clientY: 10,
      })
    })

    // Bare assistive click opens .confirmstep IMMEDIATELY
    act(() => { fireEvent.click(holdBtn) })
    expect(screen.getByTestId('step-act')).toBeTruthy()
  })

  it('disabled-button ancestor-retargeted pointerup uses RETARGET_FUZZ_PX = 12 bounds check', async () => {
    vi.useFakeTimers()
    const commit1 = deferred<void>()
    const onCommit = vi.fn().mockReturnValueOnce(commit1.promise)
    render(<CeremonyHarness onCommit={onCommit} />)
    const actrow = screen.getByTestId('actrow-act')
    const holdBtn = screen.getByTestId('hold-act')
    holdBtn.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    // Commit hold -> button is disabled while commit1 is in flight
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 5,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(HOLD_MS)
    })
    expect(holdBtn).toHaveProperty('disabled', true)

    // Ancestor-retargeted pointerup on actrow within 12px of button edge (left=100, x=90 => 10px <= 12px)
    act(() => {
      dispatchPointerOnElement(actrow, 'pointerup', {
        pointerId: 5,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 90,
        clientY: 220,
      })
    })

    await act(async () => {
      commit1.resolve()
      await Promise.resolve()
    })
    expect(holdBtn).toHaveProperty('disabled', false)

    // Trailing click within 450ms is SWALLOWED
    act(() => {
      vi.advanceTimersByTime(100)
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Second run: ancestor-retargeted pointerup FAR outside 12px clears suppression
    const commit2 = deferred<void>()
    onCommit.mockReturnValueOnce(commit2.promise)
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 6,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(HOLD_MS)
    })
    act(() => {
      dispatchPointerOnElement(actrow, 'pointerup', {
        pointerId: 6,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 10,
        clientY: 10,
      })
    })
    await act(async () => {
      commit2.resolve()
      await Promise.resolve()
    })
    act(() => { fireEvent.click(holdBtn) })
    expect(screen.getByTestId('step-act')).toBeTruthy()
  })
})

describe('issue 3837 R3 F3a & issue 3840 R1 F3 — < 250ms shift/move checks, (0,0) no-bypass, and <= 4px positive control', () => {
  it('suppresses trailing click when rect shifts > 4px or pointer moves > 4px (including to (0,0)) during < 250ms press', () => {
    vi.useFakeTimers()
    const onCommit = vi.fn()
    render(<CeremonyHarness onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')

    // Case 1: rect shifts > 4px before < 250ms pointerup
    let currentRect = makeRect(100, 200, 120, 40)
    holdBtn.getBoundingClientRect = () => currentRect
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 1,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(100)
      currentRect = makeRect(100, 210, 120, 40)
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 1,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Case 2: pointer moves to (0, 0) before < 250ms pointerup (NO (0,0) bypass!)
    currentRect = makeRect(100, 200, 120, 40)
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 2,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(100)
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 2,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 0,
        clientY: 0,
      })
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Case 3: mid-hold pointermove > 4px aborts and suppresses trailing click
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 3,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(50)
      dispatchPointerOnElement(holdBtn, 'pointermove', {
        pointerId: 3,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 156,
        clientY: 220,
      })
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 3,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 156,
        clientY: 220,
      })
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Case 4: rect shifts > 4px before 900ms commit() -> refuses commit & suppresses click
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 4,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      currentRect = makeRect(100, 220, 120, 40)
      vi.advanceTimersByTime(HOLD_MS)
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 4,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      fireEvent.click(holdBtn)
    })
    expect(onCommit).not.toHaveBeenCalled()
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Case 5: touchmove > 4px and < 250ms touchend with > 4px shift both abort & suppress click
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      const tStart = makeTouch(31, 150, 220)
      const tMoved = makeTouch(31, 157, 220)
      dispatchTouchOnElement(holdBtn, 'touchstart', [tStart], [tStart])
      vi.advanceTimersByTime(40)
      dispatchTouchOnElement(holdBtn, 'touchmove', [tMoved], [tMoved])
      dispatchTouchOnElement(holdBtn, 'touchend', [tMoved], [])
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      const tStart = makeTouch(32, 150, 220)
      const tZero = makeTouch(32, 0, 0)
      dispatchTouchOnElement(holdBtn, 'touchstart', [tStart], [tStart])
      vi.advanceTimersByTime(80)
      dispatchTouchOnElement(holdBtn, 'touchend', [tZero], [])
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Positive control: <= 4px jitter during < 250ms press STILL opens .confirmstep!
    currentRect = makeRect(100, 200, 120, 40)
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 5,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(100)
      currentRect = makeRect(103, 200, 120, 40)
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 5,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 154,
        clientY: 220,
      })
      fireEvent.click(holdBtn)
    })
    expect(screen.getByTestId('step-act')).toBeTruthy()
  })
})

describe('issue 3840 Pre-Attack F2/F3 — multi-touch isolation', () => {
  it('supports bezel thumb resting, touchstart-before-pointerdown, secondary finger lift/cancel, primary lift with resting secondary, and stray touchcancel immunity', async () => {
    vi.useFakeTimers()
    const onCommit = vi.fn().mockResolvedValue(undefined)
    render(<CeremonyHarness onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')
    holdBtn.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    const bezelThumb = makeTouch(0, 5, 5)
    const primaryFinger = makeTouch(1, 150, 220)
    const secondaryFinger = makeTouch(2, 300, 300)

    // 1. Bezel thumb already resting (`touches.length === 2`), touchstart fires BEFORE pointerdown
    act(() => {
      dispatchTouchOnElement(holdBtn, 'touchstart', [primaryFinger], [bezelThumb, primaryFinger])
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 21,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('yes')

    // 2. Secondary finger touches, lifts, and cancels mid-hold -> primary hold stays alive!
    act(() => {
      vi.advanceTimersByTime(400)
      dispatchTouchOnElement(holdBtn, 'touchstart', [secondaryFinger], [bezelThumb, primaryFinger, secondaryFinger])
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 22,
        pointerType: 'touch',
        isPrimary: false,
        clientX: 300,
        clientY: 300,
      })
      dispatchTouchOnElement(holdBtn, 'touchend', [secondaryFinger], [bezelThumb, primaryFinger])
      dispatchTouchOnElement(holdBtn, 'touchcancel', [bezelThumb], [primaryFinger])
      dispatchPointerOnElement(holdBtn, 'pointercancel', {
        pointerId: 22,
        pointerType: 'touch',
        isPrimary: false,
      })
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('yes')

    // Complete 900ms hold -> commits and arms watchPointerRelease
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS - 400)
      await Promise.resolve()
    })
    expect(onCommit).toHaveBeenCalledTimes(1)

    // 3. Secondary finger touchend/touchcancel/pointercancel keeps watchPointerRelease ALIVE
    act(() => {
      dispatchWindowTouch('touchend', [secondaryFinger], [primaryFinger])
      dispatchWindowTouch('touchcancel', [bezelThumb], [primaryFinger])
      dispatchWindowPointer('pointercancel', {
        pointerId: 22,
        pointerType: 'touch',
        isPrimary: false,
      })
    })

    // 4. Primary finger lifts while bezel thumb remains in touches -> arms 450ms suppression
    act(() => {
      dispatchTouchOnElement(holdBtn, 'touchend', [primaryFinger], [bezelThumb])
    })

    // 5. Stray/secondary touchcancel during 450ms window does NOT wipe suppression!
    act(() => {
      vi.advanceTimersByTime(50)
      dispatchWindowTouch('touchcancel', [bezelThumb], [])
      dispatchTouchOnElement(holdBtn, 'touchcancel', [secondaryFinger], [])
      vi.advanceTimersByTime(50)
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // 6. Primary finger lift ends an active hold even when bezel thumb remains in ev.touches
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      dispatchTouchOnElement(holdBtn, 'touchstart', [primaryFinger], [bezelThumb, primaryFinger])
      vi.advanceTimersByTime(300)
      dispatchTouchOnElement(holdBtn, 'touchend', [primaryFinger], [bezelThumb])
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('no')
    act(() => { vi.advanceTimersByTime(HOLD_MS) })
    expect(onCommit).toHaveBeenCalledTimes(1)
  })
})

describe('issue 3835 / 3837 / 3840 F1 — instance inFlightRef vs shared peer busy & universal guards', () => {
  it('peer busy closes open pre-flight .confirmstep immediately and never disables peer Cancel; own inFlight protects .confirmstep', async () => {
    const commitA = deferred<void>()
    const commitB = deferred<void>()
    const onCommitA = vi.fn().mockReturnValue(commitA.promise)
    const onCommitB = vi.fn().mockReturnValue(commitB.promise)

    render(<TwinPeersHarness onCommitA={onCommitA} onCommitB={onCommitB} />)
    const holdA = screen.getByTestId('hold-a')
    const holdB = screen.getByTestId('hold-b')

    // Panel A opens pre-flight .confirmstep
    act(() => { fireEvent.click(holdA) })
    expect(screen.getByTestId('step-a')).toBeTruthy()

    // Panel B opens and commits -> shared busy becomes true -> Panel A's pre-flight step closes IMMEDIATELY!
    act(() => { fireEvent.click(holdB) })
    const confirmB = screen.getByTestId('confirm-b')
    act(() => { fireEvent.click(confirmB) })
    expect(screen.queryByTestId('step-a')).toBeNull()

    // Panel B's own .confirmstep IS in flight: Cancel is disabled and EVERY dismissal guard leaves it open
    const stepB = screen.getByTestId('step-b')
    const cancelB = screen.getByTestId('cancel-b')
    expect(cancelB).toHaveProperty('disabled', true)
    act(() => {
      fireEvent.keyDown(stepB, { key: 'Escape' })
      fireEvent.blur(stepB, { relatedTarget: screen.getByTestId('outside-b') })
      fireEvent.contextMenu(stepB)
      window.dispatchEvent(new Event('pagehide'))
      window.dispatchEvent(new Event('popstate'))
      dispatchWindowPointer('pointercancel', { pointerId: 1, pointerType: 'touch', isPrimary: true })
      dispatchWindowTouch('touchcancel', [makeTouch(1)], [])
    })
    expect(screen.getByTestId('step-b')).toBeTruthy()

    // Once Panel B settles, Panel B's .confirmstep closes cleanly
    await act(async () => {
      commitB.resolve()
      await Promise.resolve()
    })
    expect(screen.queryByTestId('step-b')).toBeNull()
  })

  it('all pre-flight .confirmstep dismissal guards work when !inFlight (including peer busy), contextMenu dismisses, and stray cancel is ignored', () => {
    const onCommit = vi.fn()
    const { rerender } = render(<CeremonyHarness ready={true} busy={false} draftKey="d1" onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')

    // Stray pointercancel/touchcancel when !stepPointerDownRef.current is IGNORED
    act(() => { fireEvent.click(holdBtn) })
    expect(screen.getByTestId('step-act')).toBeTruthy()
    act(() => {
      dispatchWindowPointer('pointercancel', { pointerId: 1, pointerType: 'touch', isPrimary: true })
      dispatchWindowTouch('touchcancel', [makeTouch(1)], [])
    })
    expect(screen.getByTestId('step-act')).toBeTruthy()

    // contextMenu on .confirmstep clears step-pointer state and calls dismissStep(false)
    const step = screen.getByTestId('step-act')
    act(() => {
      dispatchPointerOnElement(step, 'pointerdown', { pointerId: 1, pointerType: 'mouse' })
      fireEvent.contextMenu(step)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()
    expect(document.activeElement).not.toBe(holdBtn)

    // !ready closes pre-flight .confirmstep
    act(() => { fireEvent.click(holdBtn) })
    expect(screen.getByTestId('step-act')).toBeTruthy()
    rerender(<CeremonyHarness ready={false} busy={false} draftKey="d1" onCommit={onCommit} />)
    expect(screen.queryByTestId('step-act')).toBeNull()

    // draftKey change closes pre-flight .confirmstep
    rerender(<CeremonyHarness ready={true} busy={false} draftKey="d1" onCommit={onCommit} />)
    act(() => { fireEvent.click(holdBtn) })
    expect(screen.getByTestId('step-act')).toBeTruthy()
    rerender(<CeremonyHarness ready={true} busy={false} draftKey="d2" onCommit={onCommit} />)
    expect(screen.queryByTestId('step-act')).toBeNull()

    // pagehide / popstate / visibilitychange(hidden) close pre-flight .confirmstep
    for (const fire of [
      () => window.dispatchEvent(new Event('pagehide')),
      () => window.dispatchEvent(new Event('popstate')),
      () => {
        Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
        document.dispatchEvent(new Event('visibilitychange'))
        Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
      },
    ]) {
      act(() => { fireEvent.click(holdBtn) })
      expect(screen.getByTestId('step-act')).toBeTruthy()
      act(() => { fire() })
      expect(screen.queryByTestId('step-act')).toBeNull()
    }

    // Cancel button is NEVER disabled by peer busy (cancelButtonProps.disabled === localSending)
    act(() => { fireEvent.click(holdBtn) })
    expect(screen.getByTestId('cancel-act')).toHaveProperty('disabled', false)
    act(() => { fireEvent.click(screen.getByTestId('cancel-act')) })
    expect(screen.queryByTestId('step-act')).toBeNull()
    expect(document.activeElement).toBe(holdBtn)
  })

  it('non-primary mouse buttons never arm a hold and window scroll/resize aborts active hold', () => {
    vi.useFakeTimers()
    const onCommit = vi.fn()
    render(<CeremonyHarness onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')

    // Right-click (button 2) and middle-click (button 1) ignored
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', { pointerId: 1, pointerType: 'mouse', button: 2 })
      dispatchPointerOnElement(holdBtn, 'pointerdown', { pointerId: 2, pointerType: 'mouse', button: 1 })
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('no')

    // Window scroll aborts active hold without committing
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', { pointerId: 3, pointerType: 'mouse', button: 0 })
      vi.advanceTimersByTime(400)
      window.dispatchEvent(new Event('scroll'))
      vi.advanceTimersByTime(HOLD_MS)
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('no')
    expect(onCommit).not.toHaveBeenCalled()
  })
})

function OmittedCeremonyKeyHarness({
  onCommit,
}: {
  onCommit: () => Promise<void> | void
}) {
  const [reason, setReason] = useState('initial-reason')
  const ceremony = useHoldToSignCeremony({
    ready: true,
    busy: false,
    draftKey: reason,
    seatEpoch: 1,
    onCommit: async () => {
      await onCommit()
      setReason('')
    },
  })

  return (
    <div data-testid="actrow-omit" className="actrow">
      <button
        type="button"
        data-testid="hold-omit"
        ref={ceremony.controlRef}
        disabled={ceremony.localSending}
        data-holding={ceremony.holding ? 'yes' : 'no'}
        data-draft={reason}
        {...ceremony.holdButtonProps}
      >
        Hold omit
      </button>
      {ceremony.confirming && (
        <div
          data-testid="step-omit"
          className="confirmstep"
          {...ceremony.confirmStepProps}
        >
          <button
            type="button"
            data-testid="confirm-omit"
            {...ceremony.confirmButtonProps}
          >
            Confirm omit
          </button>
          <button
            type="button"
            data-testid="cancel-omit"
            {...ceremony.cancelButtonProps}
          >
            Cancel omit
          </button>
        </div>
      )}
    </div>
  )
}

describe('Pre-Attack Cure Regressions F1-F7', () => {
  it('F1: stationary-finger layout shift > button height (>=25px) preserves trailing-click suppression across onHoldComplete, pointermove, scroll, and F1b unmount/remount while keeping F2b drag rejection', async () => {
    vi.useFakeTimers()
    const store = createHoldToSignStore()
    const onCommit = vi.fn().mockResolvedValue(undefined)
    const { rerender } = render(
      <CeremonyHarness key="f1-1" store={store} onCommit={onCommit} />,
    )
    const holdBtn = screen.getByTestId('hold-act')

    // Case A: onHoldComplete sees >= 25px shift (60px > 40px button height); stationary finger lifts later at (150, 220)
    let currentRect = makeRect(100, 200, 120, 40)
    holdBtn.getBoundingClientRect = () => currentRect
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 101,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      currentRect = makeRect(100, 260, 120, 40)
      vi.advanceTimersByTime(HOLD_MS)
      // Wait past initial 450ms window while finger stays down, then lift at original stationary coords
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 100)
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 101,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      fireEvent.click(holdBtn)
    })
    expect(onCommit).not.toHaveBeenCalled()
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Case B: pointermove detects >= 25px shift (60px); stationary finger lifts later at (150, 220)
    currentRect = makeRect(100, 200, 120, 40)
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 102,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(50)
      currentRect = makeRect(100, 265, 120, 40)
      dispatchPointerOnElement(holdBtn, 'pointermove', {
        pointerId: 102,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 100)
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 102,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Case C: scroll aborts hold and shifts button >= 25px (70px); stationary finger lifts later at (150, 220)
    currentRect = makeRect(100, 200, 120, 40)
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 103,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(100)
      currentRect = makeRect(100, 270, 120, 40)
      window.dispatchEvent(new Event('scroll'))
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 100)
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 103,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Case C2: ResizeObserver detects >= 25px shift (65px); stationary finger lifts later at (150, 220)
    const origRO = window.ResizeObserver
    let roCb: ResizeObserverCallback | null = null
    class MockRO {
      constructor(cb: ResizeObserverCallback) {
        roCb = cb
      }
      observe() {}
      unobserve() {}
      disconnect() {}
    }
    window.ResizeObserver = MockRO as unknown as typeof ResizeObserver
    try {
      currentRect = makeRect(100, 200, 120, 40)
      act(() => {
        vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
        dispatchPointerOnElement(holdBtn, 'pointerdown', {
          pointerId: 106,
          pointerType: 'touch',
          isPrimary: true,
          clientX: 150,
          clientY: 220,
        })
        vi.advanceTimersByTime(100)
        currentRect = makeRect(100, 265, 120, 40)
        if (roCb !== null) {
          roCb([], {} as ResizeObserver)
        }
        vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 100)
        dispatchPointerOnElement(holdBtn, 'pointerup', {
          pointerId: 106,
          pointerType: 'touch',
          isPrimary: true,
          clientX: 150,
          clientY: 220,
        })
        fireEvent.click(holdBtn)
      })
      expect(screen.queryByTestId('step-act')).toBeNull()
    } finally {
      window.ResizeObserver = origRO
    }

    // Case D: F1b mid-hold unmount & remount shifted >= 25px (65px); stationary finger lifts at (150, 220)
    currentRect = makeRect(100, 200, 120, 40)
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 104,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(DEFAULT_ABORTED_HOLD_CLICK_MS + 50)
    })
    rerender(<div data-testid="f1-re-reading" />)
    rerender(<CeremonyHarness key="f1-2" store={store} onCommit={onCommit} />)
    const holdBtn2 = screen.getByTestId('hold-act')
    holdBtn2.getBoundingClientRect = () => makeRect(100, 265, 120, 40)
    act(() => {
      dispatchPointerOnElement(holdBtn2, 'pointerup', {
        pointerId: 104,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      fireEvent.click(holdBtn2)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Positive control (F2b): dragging to (10, 10) outside BOTH startRect and currentRect still clears suppression
    holdBtn2.getBoundingClientRect = () => makeRect(100, 200, 120, 40)
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      dispatchPointerOnElement(holdBtn2, 'pointerdown', {
        pointerId: 105,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      holdBtn2.getBoundingClientRect = () => makeRect(100, 265, 120, 40)
      vi.advanceTimersByTime(HOLD_MS)
      dispatchPointerOnElement(holdBtn2, 'pointerup', {
        pointerId: 105,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 10,
        clientY: 10,
      })
      fireEvent.click(holdBtn2)
    })
    expect(screen.getByTestId('step-act')).toBeTruthy()
    store.dispose()
  })

  it('F2: enforces symmetric channel ownership against stray touchcancel on PointerEvents-only flow, bezel-thumb pointerup on TouchEvents-only flow, and stray mouse pointermove/pointerleave', async () => {
    vi.useFakeTimers()
    const onCommit = vi.fn().mockResolvedValue(undefined)
    render(<CeremonyHarness onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')
    holdBtn.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    const secondaryTouch = makeTouch(2, 300, 300)

    // 1. PointerEvents-only flow (pointerId: 7, pointerType: 'touch', no touchstart):
    //    stray touchcancel / touchend / touchmove MUST NOT cancel hold or resolve watchPointerRelease
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 7,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(300)
      dispatchTouchOnElement(holdBtn, 'touchmove', [secondaryTouch], [secondaryTouch])
      dispatchTouchOnElement(holdBtn, 'touchend', [secondaryTouch], [])
      dispatchTouchOnElement(holdBtn, 'touchcancel', [secondaryTouch], [])
      dispatchWindowTouch('touchcancel', [secondaryTouch], [])
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('yes')

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS - 300)
      await Promise.resolve()
    })
    expect(onCommit).toHaveBeenCalledTimes(1)

    // Stray touchcancel / touchend while watchPointerRelease is active MUST NOT clear pointerHeldCommitted
    act(() => {
      dispatchWindowTouch('touchend', [secondaryTouch], [])
      dispatchWindowTouch('touchcancel', [secondaryTouch], [])
      // Even after > 450ms, finger is still down so release has not happened yet
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 100)
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 7,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // 2. TouchEvents-only flow (touchId: 41, no pointerdown):
    //    bezel-thumb isPrimary: true pointerup AND stray mouse pointermove/pointerleave MUST NOT cancel hold
    const primaryTouch = makeTouch(41, 150, 220)
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      dispatchTouchOnElement(holdBtn, 'touchstart', [primaryTouch], [primaryTouch])
      vi.advanceTimersByTime(300)
      dispatchPointerOnElement(holdBtn, 'pointermove', {
        pointerId: 1,
        pointerType: 'mouse',
        isPrimary: true,
        clientX: 10,
        clientY: 10,
      })
      dispatchPointerOnElement(holdBtn, 'pointerleave', {
        pointerId: 1,
        pointerType: 'mouse',
        isPrimary: true,
        clientX: 10,
        clientY: 10,
      })
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 99,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 5,
        clientY: 5,
      })
      dispatchWindowPointer('pointerup', {
        pointerId: 99,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 5,
        clientY: 5,
      })
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('yes')

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS - 300)
      await Promise.resolve()
    })
    expect(onCommit).toHaveBeenCalledTimes(2)

    // Bezel-thumb isPrimary: true pointerup after commit MUST NOT clear watchPointerRelease
    act(() => {
      dispatchWindowPointer('pointerup', {
        pointerId: 99,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 5,
        clientY: 5,
      })
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 100)
      dispatchTouchOnElement(holdBtn, 'touchend', [primaryTouch], [])
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // 3. onStepPointerEnd symmetric channel ownership:
    //    when .confirmstep tracks only a touchId, a bezel-thumb pointerup outside step MUST NOT dismiss it
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      fireEvent.click(holdBtn)
    })
    const stepEl = screen.getByTestId('step-act')
    stepEl.getBoundingClientRect = () => makeRect(100, 200, 200, 80)
    const stepTouch = makeTouch(42, 150, 230)
    act(() => {
      dispatchTouchOnElement(stepEl, 'touchstart', [stepTouch], [stepTouch])
      dispatchWindowPointer('pointerup', {
        pointerId: 99,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 5,
        clientY: 5,
      })
    })
    expect(screen.getByTestId('step-act')).toBeTruthy()
    act(() => {
      dispatchTouchOnElement(stepEl, 'touchend', [stepTouch], [])
    })
    expect(screen.getByTestId('step-act')).toBeTruthy()
  })

  it('F3: Enter or bare onClick mid-hold cancels the live 900ms hold timer so Escape never leads to unasked commit', async () => {
    vi.useFakeTimers()
    const onCommit = vi.fn()
    render(<CeremonyHarness onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')

    // Case 1: Space hold -> Enter mid-hold -> Escape -> advance past HOLD_MS -> ZERO commits
    act(() => {
      fireEvent.keyDown(holdBtn, { key: ' ' })
      vi.advanceTimersByTime(400)
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('yes')

    act(() => {
      fireEvent.keyDown(holdBtn, { key: 'Enter' })
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('no')
    const step1 = screen.getByTestId('step-act')

    act(() => {
      fireEvent.keyDown(step1, { key: 'Escape' })
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(onCommit).not.toHaveBeenCalled()

    // Case 2: pointerdown hold -> bare onClick mid-hold -> Escape -> advance past HOLD_MS -> ZERO commits
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 51,
        pointerType: 'mouse',
        isPrimary: true,
      })
      vi.advanceTimersByTime(400)
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('yes')

    act(() => {
      fireEvent.click(holdBtn)
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('no')
    const step2 = screen.getByTestId('step-act')

    act(() => {
      fireEvent.keyDown(step2, { key: 'Escape' })
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(onCommit).not.toHaveBeenCalled()
  })

  it('F4: dynamic ceremonyKey switch aborts hold & closes .confirmstep, and omitted ceremonyKey survives 200 OK draft clear', async () => {
    vi.useFakeTimers()
    const onCommit = vi.fn().mockResolvedValue(undefined)

    // Part 1: dynamic ceremonyKey switch on same mounted component
    const { rerender, unmount } = render(
      <CeremonyHarness ceremonyKey="withdraw:notice-1" onCommit={onCommit} />,
    )
    const holdBtn = screen.getByTestId('hold-act')
    holdBtn.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    // Active hold aborted on ceremonyKey change
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 61,
        pointerType: 'mouse',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(400)
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('yes')
    rerender(<CeremonyHarness ceremonyKey="withdraw:notice-2" onCommit={onCommit} />)
    expect(holdBtn.getAttribute('data-holding')).toBe('no')
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(onCommit).not.toHaveBeenCalled()

    // Clear pointer release watch from aborted hold before testing confirmstep
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 61,
        pointerType: 'mouse',
        isPrimary: true,
        clientX: 10,
        clientY: 10,
      })
    })

    // Open pre-flight .confirmstep dismissed on ceremonyKey change
    act(() => { fireEvent.click(holdBtn) })
    expect(screen.getByTestId('step-act')).toBeTruthy()
    rerender(<CeremonyHarness ceremonyKey="withdraw:notice-3" onCommit={onCommit} />)
    expect(screen.queryByTestId('step-act')).toBeNull()
    unmount()

    // Part 2: omitted ceremonyKey defaults to stable per-mount key so 200 OK clearing draftKey
    //         does NOT drop watchPointerRelease or trailing-click suppression
    const onOmitCommit = vi.fn().mockResolvedValue(undefined)
    render(<OmittedCeremonyKeyHarness onCommit={onOmitCommit} />)
    const omitBtn = screen.getByTestId('hold-omit')
    omitBtn.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    act(() => {
      dispatchPointerOnElement(omitBtn, 'pointerdown', {
        pointerId: 62,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(onOmitCommit).toHaveBeenCalledTimes(1)
    expect(omitBtn.getAttribute('data-draft')).toBe('')

    // Finger lifts AFTER draftKey cleared to '' -> trailing click MUST still be swallowed!
    act(() => {
      dispatchPointerOnElement(omitBtn, 'pointerup', {
        pointerId: 62,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      fireEvent.click(omitBtn)
    })
    expect(screen.queryByTestId('step-omit')).toBeNull()
  })

  it('F5: React.StrictMode double-effect invocation recreates fallback store so shifted tap suppression stays active', () => {
    vi.useFakeTimers()
    const onCommit = vi.fn()
    render(
      <StrictMode>
        <CeremonyHarness onCommit={onCommit} />
      </StrictMode>,
    )
    const holdBtn = screen.getByTestId('hold-act')
    let currentRect = makeRect(100, 200, 120, 40)
    holdBtn.getBoundingClientRect = () => currentRect

    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 71,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(80)
      currentRect = makeRect(100, 215, 120, 40)
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 71,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()
  })

  it('F6: holdButtonProps.onBlur transfers active pointer to store so lifting >450ms later still swallows trailing click', () => {
    vi.useFakeTimers()
    const onCommit = vi.fn()
    render(<CeremonyHarness onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')
    holdBtn.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 81,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(DEFAULT_ABORTED_HOLD_CLICK_MS + 50)
      fireEvent.blur(holdBtn)
      // Finger stays down well past 450ms after blur, then finally lifts on the button
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 200)
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 81,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      fireEvent.click(holdBtn)
    })
    expect(onCommit).not.toHaveBeenCalled()
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Also < 250ms press with > 4px rect shift before onBlur arms suppression
    let shiftedRect = makeRect(100, 200, 120, 40)
    holdBtn.getBoundingClientRect = () => shiftedRect
    act(() => {
      vi.advanceTimersByTime(DEFAULT_COMPAT_CLICK_MS + 10)
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 82,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(60)
      shiftedRect = makeRect(100, 215, 120, 40)
      fireEvent.blur(holdBtn)
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()
  })

  it('F7: Space down on confirmBtn then blur to cancelBtn clears confirmSpaceDownRef so stray Space up never commits', () => {
    const onCommit = vi.fn()
    render(<CeremonyHarness onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')

    act(() => { fireEvent.click(holdBtn) })
    const confirmBtn = screen.getByTestId('confirm-act')
    const cancelBtn = screen.getByTestId('cancel-act')

    act(() => {
      fireEvent.keyDown(confirmBtn, { key: ' ' })
      fireEvent.blur(confirmBtn, { relatedTarget: cancelBtn })
      fireEvent.keyUp(confirmBtn, { key: ' ' })
    })
    expect(onCommit).not.toHaveBeenCalled()
    expect(screen.getByTestId('step-act')).toBeTruthy()
  })
})

describe('PR 3843 R2 P1 Cure Regressions (#1-#3)', () => {
  it('P1 #1: dropped pointerup cleans up on window blur/pagehide/popstate and document visibilitychange(hidden) with zero listener leaks and no assistive-click lockout', async () => {
    vi.useFakeTimers()
    const activeListeners = new Map<string, number>()
    const normCapture = (opts?: boolean | AddEventListenerOptions): boolean => {
      if (typeof opts === 'boolean') return opts
      if (opts && typeof opts === 'object') return Boolean(opts.capture)
      return false
    }
    const origWinAdd = window.addEventListener.bind(window)
    const origWinRem = window.removeEventListener.bind(window)
    const origDocAdd = document.addEventListener.bind(document)
    const origDocRem = document.removeEventListener.bind(document)

    const bump = (scope: string, type: string, capture: boolean, delta: number) => {
      const k = `${scope}:${type}:${capture ? 'cap' : 'bub'}`
      const next = (activeListeners.get(k) !== undefined ? (activeListeners.get(k) as number) : 0) + delta
      if (next === 0) activeListeners.delete(k)
      else activeListeners.set(k, next)
    }

    vi.spyOn(window, 'addEventListener').mockImplementation((type, listener, options) => {
      bump('win', String(type), normCapture(options), 1)
      origWinAdd(type, listener, options)
    })
    vi.spyOn(window, 'removeEventListener').mockImplementation((type, listener, options) => {
      bump('win', String(type), normCapture(options), -1)
      origWinRem(type, listener, options)
    })
    vi.spyOn(document, 'addEventListener').mockImplementation((type, listener, options) => {
      bump('doc', String(type), normCapture(options), 1)
      origDocAdd(type, listener, options)
    })
    vi.spyOn(document, 'removeEventListener').mockImplementation((type, listener, options) => {
      bump('doc', String(type), normCapture(options), -1)
      origDocRem(type, listener, options)
    })

    const store = createHoldToSignStore()
    const onCommit = vi.fn().mockResolvedValue(undefined)
    const { unmount } = render(<CeremonyHarness store={store} onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')
    holdBtn.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    const scenarios: Array<{ label: string; triggerAbandon: () => void; pointerId: number }> = [
      {
        label: 'window blur (Alt-Tab / viewport drop)',
        pointerId: 201,
        triggerAbandon: () => {
          window.dispatchEvent(new Event('blur'))
        },
      },
      {
        label: 'window pagehide',
        pointerId: 202,
        triggerAbandon: () => {
          window.dispatchEvent(new Event('pagehide'))
        },
      },
      {
        label: 'window popstate',
        pointerId: 203,
        triggerAbandon: () => {
          window.dispatchEvent(new Event('popstate'))
        },
      },
      {
        label: 'document visibilitychange hidden',
        pointerId: 204,
        triggerAbandon: () => {
          // Visible state must NOT prematurely abandon the watch
          Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
          document.dispatchEvent(new Event('visibilitychange'))
          expect(store.getState('withdraw:notice-1')?.pointerHeldCommitted).toBe(true)

          Object.defineProperty(document, 'visibilityState', { value: 'hidden', configurable: true })
          document.dispatchEvent(new Event('visibilitychange'))
          Object.defineProperty(document, 'visibilityState', { value: 'visible', configurable: true })
        },
      },
    ]

    for (const sc of scenarios) {
      // Arm watchPointerRelease via pointerdown -> onPointerLeave (pointerup dropped outside viewport)
      act(() => {
        dispatchPointerOnElement(holdBtn, 'pointerdown', {
          pointerId: sc.pointerId,
          pointerType: 'mouse',
          isPrimary: true,
          clientX: 150,
          clientY: 220,
        })
        vi.advanceTimersByTime(300)
        const leaveEv = new Event('pointerout', { bubbles: true, cancelable: true }) as PointerEvent
        Object.defineProperty(leaveEv, 'pointerId', { value: sc.pointerId })
        Object.defineProperty(leaveEv, 'pointerType', { value: 'mouse' })
        Object.defineProperty(leaveEv, 'isPrimary', { value: true })
        Object.defineProperty(leaveEv, 'button', { value: 0 })
        Object.defineProperty(leaveEv, 'clientX', { value: 10 })
        Object.defineProperty(leaveEv, 'clientY', { value: 10 })
        holdBtn.dispatchEvent(leaveEv)
      })
      expect(store.getState('withdraw:notice-1')?.pointerHeldCommitted).toBe(true)

      // Even after Enter -> Escape, abandon event must clear lockout and detach every listener
      act(() => {
        fireEvent.keyDown(holdBtn, { key: 'Enter' })
      })
      const step = screen.getByTestId('step-act')
      act(() => {
        fireEvent.keyDown(step, { key: 'Escape' })
      })
      expect(screen.queryByTestId('step-act')).toBeNull()

      act(() => {
        sc.triggerAbandon()
      })

      expect(store.getState('withdraw:notice-1')?.pointerHeldCommitted).toBe(false)
      expect(store.getState('withdraw:notice-1')?.suppressNextClick).toBe(false)
      expect(
        [...activeListeners.entries()].filter(([k]) => !k.startsWith('win:error')),
      ).toEqual([])

      // Bare assistive click must open .confirmstep immediately (NO permanent issue-961 lockout)
      act(() => {
        fireEvent.click(holdBtn)
      })
      expect(screen.getByTestId('step-act')).toBeTruthy()
      act(() => {
        fireEvent.keyDown(screen.getByTestId('step-act'), { key: 'Escape' })
      })
      expect(screen.queryByTestId('step-act')).toBeNull()
    }

    unmount()
    store.dispose()
    expect(
      [...activeListeners.entries()].filter(([k]) => !k.startsWith('win:error')),
    ).toEqual([])
  })

  it('P1 #2: fast 200 OK in-place ceremonyKey advance (notice-1 -> notice-2) migrates active release watch (post-commit) and transient suppression (post-lift timed & rAF) so trailing click never opens notice-2 unasked', async () => {
    vi.useFakeTimers()
    const store = createHoldToSignStore()

    // Part A: Post-commit while finger is STILL down -> fast 200 OK advances ceremonyKey notice-1 -> notice-2 in-place
    const onCommitA = vi.fn().mockResolvedValue(undefined)
    const { rerender, unmount } = render(
      <CeremonyHarness
        ceremonyKey="withdraw:notice-1"
        draftKey="draft-1"
        store={store}
        onCommit={onCommitA}
      />,
    )
    const holdBtn = screen.getByTestId('hold-act')
    holdBtn.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 301,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(onCommitA).toHaveBeenCalledTimes(1)
    expect(store.getState('withdraw:notice-1')?.pointerHeldCommitted).toBe(true)

    // Fast 200 OK advances ceremonyKey in-place on the SAME mounted component while finger is still down
    rerender(
      <CeremonyHarness
        ceremonyKey="withdraw:notice-2"
        draftKey="draft-2"
        store={store}
        onCommit={onCommitA}
      />,
    )
    expect(store.getState('withdraw:notice-1')?.pointerHeldCommitted).toBe(false)
    expect(store.getState('withdraw:notice-2')?.pointerHeldCommitted).toBe(true)

    // Finger lifts on notice-2 and browser fires trailing touch click -> SWALLOWED!
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 301,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(80)
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Subsequent genuine click on notice-2 opens .confirmstep cleanly
    act(() => {
      fireEvent.click(holdBtn)
    })
    expect(screen.getByTestId('step-act')).toBeTruthy()
    act(() => {
      fireEvent.keyDown(screen.getByTestId('step-act'), { key: 'Escape' })
    })

    // Part B: Post-lift during 450ms compat window -> fast 200 OK advances ceremonyKey notice-2 -> notice-3 in-place
    const commitB = deferred<void>()
    const onCommitB = vi.fn().mockReturnValueOnce(commitB.promise)
    rerender(
      <CeremonyHarness
        ceremonyKey="withdraw:notice-2"
        draftKey="draft-2"
        store={store}
        onCommit={onCommitB}
      />,
    )
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 302,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(HOLD_MS)
    })
    expect(onCommitB).toHaveBeenCalledTimes(1)

    // Finger lifts on notice-2 while commit is in flight -> arms 450ms suppression on notice-2
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 302,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    expect(store.getState('withdraw:notice-2')?.suppressNextClick).toBe(true)

    // Fast 200 OK resolves 50ms later and advances ceremonyKey in-place to notice-3 BEFORE trailing click arrives
    await act(async () => {
      vi.advanceTimersByTime(50)
      commitB.resolve()
      await Promise.resolve()
    })
    rerender(
      <CeremonyHarness
        ceremonyKey="withdraw:notice-3"
        draftKey="draft-3"
        store={store}
        onCommit={onCommitB}
      />,
    )
    expect(store.getState('withdraw:notice-2')?.suppressNextClick).toBe(false)
    expect(store.getState('withdraw:notice-3')?.suppressNextClick).toBe(true)

    // Trailing touch click arrives 50ms later on notice-3 -> SWALLOWED!
    act(() => {
      vi.advanceTimersByTime(50)
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Genuine click after that opens .confirmstep on notice-3
    act(() => {
      fireEvent.click(holdBtn)
    })
    expect(screen.getByTestId('step-act')).toBeTruthy()
    act(() => {
      fireEvent.keyDown(screen.getByTestId('step-act'), { key: 'Escape' })
    })

    // Part C: Post-lift same-frame mouse rAF suppression migrates notice-3 -> notice-4 with zero leaked rAFs
    const activeRafs = new Set<number>()
    let rafSeq = 500
    vi.spyOn(window, 'requestAnimationFrame').mockImplementation(() => {
      const id = rafSeq
      rafSeq += 1
      activeRafs.add(id)
      return id
    })
    vi.spyOn(window, 'cancelAnimationFrame').mockImplementation((id) => {
      activeRafs.delete(id)
    })
    const onCommitC = vi.fn().mockResolvedValue(undefined)
    rerender(
      <CeremonyHarness
        ceremonyKey="withdraw:notice-3"
        draftKey="draft-3"
        store={store}
        onCommit={onCommitC}
      />,
    )
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 303,
        pointerType: 'mouse',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 303,
        pointerType: 'mouse',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
    })
    expect(store.getState('withdraw:notice-3')?.suppressNextClick).toBe(true)
    expect(activeRafs.size).toBe(1)

    rerender(
      <CeremonyHarness
        ceremonyKey="withdraw:notice-4"
        draftKey="draft-4"
        store={store}
        onCommit={onCommitC}
      />,
    )
    expect(store.getState('withdraw:notice-3')?.suppressNextClick).toBe(false)
    expect(store.getState('withdraw:notice-4')?.suppressNextClick).toBe(true)
    expect(activeRafs.size).toBe(1)

    act(() => {
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()
    expect(activeRafs.size).toBe(0)

    unmount()
    store.dispose()
  })

  it('P1 #3: live pointerdown -> Enter or bare click mid-hold -> Escape -> pointerup + trailing click never commits and never re-opens .confirmstep unasked', async () => {
    vi.useFakeTimers()
    const store = createHoldToSignStore()
    const onCommit = vi.fn()
    const { unmount } = render(<CeremonyHarness store={store} onCommit={onCommit} />)
    const holdBtn = screen.getByTestId('hold-act')
    holdBtn.getBoundingClientRect = () => makeRect(100, 200, 120, 40)

    // Case 1: live touch pointerdown -> Enter mid-hold -> Escape -> pointerup + trailing click
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 401,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(400)
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('yes')

    act(() => {
      fireEvent.keyDown(holdBtn, { key: 'Enter' })
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('no')
    expect(store.getState('withdraw:notice-1')?.pointerHeldCommitted).toBe(true)
    const step1 = screen.getByTestId('step-act')

    act(() => {
      fireEvent.keyDown(step1, { key: 'Escape' })
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    // Advancing past HOLD_MS never commits (F3 stays intact)
    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(onCommit).not.toHaveBeenCalled()

    // Later pointerup + trailing click MUST NOT re-open .confirmstep unasked
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 401,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(50)
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()
    expect(onCommit).not.toHaveBeenCalled()

    // Subsequent genuine click opens .confirmstep cleanly
    act(() => {
      fireEvent.click(holdBtn)
    })
    expect(screen.getByTestId('step-act')).toBeTruthy()
    act(() => {
      fireEvent.keyDown(screen.getByTestId('step-act'), { key: 'Escape' })
    })

    // Case 2: live touch pointerdown -> bare click mid-hold -> Escape -> pointerup + trailing click
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 402,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(400)
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('yes')

    act(() => {
      fireEvent.click(holdBtn)
    })
    expect(holdBtn.getAttribute('data-holding')).toBe('no')
    expect(store.getState('withdraw:notice-1')?.pointerHeldCommitted).toBe(true)
    const step2 = screen.getByTestId('step-act')

    act(() => {
      fireEvent.keyDown(step2, { key: 'Escape' })
    })
    expect(screen.queryByTestId('step-act')).toBeNull()

    await act(async () => {
      vi.advanceTimersByTime(HOLD_MS)
      await Promise.resolve()
    })
    expect(onCommit).not.toHaveBeenCalled()

    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 402,
        pointerType: 'touch',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(50)
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()
    expect(onCommit).not.toHaveBeenCalled()

    // Case 3: mouse pointerdown -> Enter mid-hold -> Escape -> pointerup + same-frame trailing click
    act(() => {
      dispatchPointerOnElement(holdBtn, 'pointerdown', {
        pointerId: 403,
        pointerType: 'mouse',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      vi.advanceTimersByTime(300)
      fireEvent.keyDown(holdBtn, { key: 'Enter' })
    })
    act(() => {
      fireEvent.keyDown(screen.getByTestId('step-act'), { key: 'Escape' })
      dispatchPointerOnElement(holdBtn, 'pointerup', {
        pointerId: 403,
        pointerType: 'mouse',
        isPrimary: true,
        clientX: 150,
        clientY: 220,
      })
      fireEvent.click(holdBtn)
    })
    expect(screen.queryByTestId('step-act')).toBeNull()
    expect(onCommit).not.toHaveBeenCalled()

    unmount()
    store.dispose()
  })
})
