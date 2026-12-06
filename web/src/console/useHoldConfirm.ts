import {
  useCallback, useEffect, useRef, useState,
  type FocusEvent, type KeyboardEvent, type MouseEvent, type RefObject,
} from 'react'

// Pure state, pointer, blur, and focus-restoration hook for the issue 961
// two-press confirm step. Contains no UI markup, no UI prose, no timers, and
// no commit callback: each acting panel renders its own confirm step in JSX
// and owns its own commit and reason-gate wiring.
//
// Browser focus/blur invariants handled here:
//   - On macOS/iOS Safari and macOS Firefox, clicking a <button> does not
//     focus it (`blur` fires with `relatedTarget === null` before `click`).
//     Tracking pointer press inside `stepRef` (with `mousedown` default
//     prevented and release deferred to a microtask) keeps the step mounted
//     until `click` runs.
//   - While an act is submitting/in-flight, `onBlur` and `Escape` do not
//     unmount the step, preserving focus stability.
//   - On `close(true)`, focus is restored to `control` only if active focus is
//     still inside `stepRef` or on `document.body` (never stealing focus if
//     the operator tabbed away while in flight).

export type HoldConfirmState = {
  control: RefObject<HTMLButtonElement | null>
  stepRef: RefObject<HTMLDivElement | null>
  confirming: boolean
  submitting: boolean
  setSubmitting: (next: boolean) => void
  clearPointer: () => void
  close: (dismissed: boolean) => void
  markPointerStart: () => void
  markPointerEnd: () => void
  markPointerCancel: () => void
  markHoldCommitted: () => void
  onHoldClick: () => void
  onHoldEnter: (ev: KeyboardEvent<HTMLButtonElement>) => void
  onStepKeyDown: (ev: KeyboardEvent<HTMLDivElement>) => void
  onStepBlur: (ev: FocusEvent<HTMLDivElement>) => void
  onStepPointerDown: () => void
  onStepMouseDown: (ev: MouseEvent<HTMLDivElement>) => void
  onCancel: () => void
}

export function useHoldConfirm(
  { ready, sending, stop }:
  { ready: boolean; sending: boolean; stop: () => void },
): HoldConfirmState {
  const [confirming, setConfirming] = useState(false)
  const [submitting, setSubmittingState] = useState(false)
  const busyRef = useRef(false)
  const pointerHolding = useRef(false)
  const suppressNextClick = useRef(false)
  const pointerInStep = useRef(false)
  const returnFocus = useRef(false)
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)

  const setSubmitting = useCallback((next: boolean) => {
    busyRef.current = next
    setSubmittingState(next)
  }, [])

  useEffect(() => {
    if (confirming) stepRef.current?.focus()
  }, [confirming])

  // Defer clearing `pointerInStep` to a microtask on window release so any
  // synchronous blur fired between mouseup/pointerup and click on touch or
  // Safari/Firefox still sees the pointer as inside the step.
  useEffect(() => {
    if (!confirming) return
    const clear = () => {
      queueMicrotask(() => { pointerInStep.current = false })
    }
    window.addEventListener('pointerup', clear)
    window.addEventListener('mouseup', clear)
    window.addEventListener('pointercancel', clear)
    return () => {
      window.removeEventListener('pointerup', clear)
      window.removeEventListener('mouseup', clear)
      window.removeEventListener('pointercancel', clear)
    }
  }, [confirming])

  // When a refusal settles, the primary hold control was disabled while
  // `sending` was true; restore focus once React has re-enabled it, provided
  // focus was not moved elsewhere while in flight.
  useEffect(() => {
    if (!confirming && !sending && returnFocus.current) {
      returnFocus.current = false
      const active = document.activeElement
      if (!active || active === document.body || active === control.current) {
        control.current?.focus()
      }
    }
  }, [confirming, sending])

  const clearPointer = useCallback(() => {
    pointerInStep.current = false
  }, [])

  const close = useCallback((dismissed: boolean) => {
    pointerInStep.current = false
    const active = document.activeElement
    const shouldRestore = dismissed && (
      !active
      || active === document.body
      || Boolean(stepRef.current && stepRef.current.contains(active))
    )
    setConfirming(false)
    if (shouldRestore) {
      if (control.current && !control.current.disabled) {
        control.current.focus()
      } else {
        returnFocus.current = true
      }
    }
  }, [])

  const openStep = useCallback(() => {
    if (!ready || sending || confirming || busyRef.current) return
    stop()
    setConfirming(true)
  }, [ready, sending, confirming, stop])

  const markPointerStart = useCallback(() => {
    pointerHolding.current = true
    suppressNextClick.current = false
  }, [])

  const markPointerEnd = useCallback(() => {
    pointerHolding.current = false
  }, [])

  const markPointerCancel = useCallback(() => {
    pointerHolding.current = false
    suppressNextClick.current = false
  }, [])

  const markHoldCommitted = useCallback(() => {
    if (pointerHolding.current) suppressNextClick.current = true
    pointerHolding.current = false
  }, [])

  const onHoldClick = useCallback(() => {
    if (suppressNextClick.current) {
      suppressNextClick.current = false
      return
    }
    openStep()
  }, [openStep])

  const onHoldEnter = useCallback((ev: KeyboardEvent<HTMLButtonElement>) => {
    if (ev.key === 'Enter') {
      ev.preventDefault()
      if (!ev.repeat) openStep()
    }
  }, [openStep])

  const onCancel = useCallback(() => {
    pointerInStep.current = false
    if (busyRef.current) return
    close(true)
  }, [close])

  const onStepKeyDown = useCallback((ev: KeyboardEvent<HTMLDivElement>) => {
    if (ev.key === 'Escape') {
      ev.preventDefault()
      if (!busyRef.current) close(true)
    }
  }, [close])

  const onStepBlur = useCallback((ev: FocusEvent<HTMLDivElement>) => {
    if (busyRef.current || pointerInStep.current) return
    const next = ev.relatedTarget as Node | null
    if (!next || !stepRef.current?.contains(next)) close(false)
  }, [close])

  const onStepPointerDown = useCallback(() => {
    pointerInStep.current = true
  }, [])

  const onStepMouseDown = useCallback((ev: MouseEvent<HTMLDivElement>) => {
    pointerInStep.current = true
    ev.preventDefault()
  }, [])

  return {
    control,
    stepRef,
    confirming,
    submitting,
    setSubmitting,
    clearPointer,
    close,
    markPointerStart,
    markPointerEnd,
    markPointerCancel,
    markHoldCommitted,
    onHoldClick,
    onHoldEnter,
    onStepKeyDown,
    onStepBlur,
    onStepPointerDown,
    onStepMouseDown,
    onCancel,
  }
}
