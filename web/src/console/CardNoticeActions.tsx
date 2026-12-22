import {
  useCallback, useContext, useEffect, useId, useLayoutEffect, useMemo, useRef, useState,
} from 'react'

import {
  type CardBannerEntry, type CardBannerKind, type CardBannerStore, type CardNoticeActKind,
  cardBannersStorageKey, clearCardBanners, dismissCardBanner, isPlainObject, makeCardBannerKey,
  parseCardNoticesWire, readCardBanners, recordCardBanner, selectApprovedNotices,
  selectEditableNotices,
} from './cardNoticeBanner'
import type { CardNotice } from './CaseRoom'
import { hasVisibleCharacter } from './reason'
import {
  type DraftStore, authEpochOf, Drafts, tagAuthError, useAct, useActed, useConsoleRead,
  useDraft, useInFlight, useRefusal, useSeatMemory,
} from './session'
import { visibleOrFallback } from './visibleText'

// Wave J (issue 3747, PR B1) — Quiet Cockpit Notice Action Controls
// (Founder Ruling B2 + Standing F5). Mounted below `<CaseRoom>` inside
// `<SessionRead>` when a card is open:
//   1. Withdraw approved notice   POST /api/console/notices/{notice_id}/withdraw
//   2. Draft instruction line     POST /api/console/notices/{notice_id}/instruction
// Routine operator labels only under Standing F5 (`DRAFT, not locked`), house
// 900ms `HoldToSign` ceremony (`data-safety-motion` + Confirm/Cancel step),
// `useDraft`/`useAct`/`useInFlight`/`useRefusal` (DON'T 6), strict payloads.

export const HOLD_MS = 900
const COMPAT_CLICK_MS = 450
const ABORTED_HOLD_CLICK_MS = 250
const SHIFT_TOLERANCE_PX = 4
const TOUCH_DRAG_FUZZ_PX = 12
const DRAFT_MARK = 'DRAFT, not locked'

type BoxRect = { left: number; top: number; right: number; bottom: number; width: number; height: number }
type PointerEventLike = {
  type?: string; pointerId?: number; button?: number; isPrimary?: boolean; isTrusted?: boolean
  pointerType?: string; clientX?: number; clientY?: number
  target?: EventTarget | null; nativeEvent?: { isTrusted?: boolean }
}
type ModifierEventLike = { ctrlKey: boolean; altKey: boolean; metaKey: boolean; shiftKey: boolean }
type KeyEventLike = { key: string; code?: string }
type CompatDeadlinesRef = { current: Map<string, number> }
export type Seat = { handle: string; display_name?: string }
type ReadOutcome<T> =
  | { kind: 'ok'; data: T }
  | { kind: 'forbidden' | 'not_found' | 'failed'; message: string }
type CardActionSnapshot = {
  cardId: string; seatHandle: string; openEpoch: number
  acted: number; caseRoomActed: number; holdsActed: number
  notices: ReadOutcome<CardNotice[]>
}
type PresentedUnmountedRefusal = { seq: number; url: string; text: string }
type HoldNamed = { act: string; name: string }
type NoticeActProps = {
  notice: CardNotice; seat: Seat
  seatSessionGenRef: { current: number }
  compatDeadlinesRef?: CompatDeadlinesRef
  onOutcome: (
    kind: CardBannerKind,
    act: CardNoticeActKind,
    targetId: string | null,
    message: string,
    expectedGen?: number,
  ) => void
  onDismissBanner: (act: CardNoticeActKind, targetId?: string | null, expectedGen?: number) => void
}
type HoldToSignProps = {
  ready: boolean; sending: boolean; seatHandle?: string | null; draftKey?: string
  label: string; small: string; weight: string; named?: HoldNamed
  compatDeadlinesRef?: CompatDeadlinesRef
  onCommit: () => Promise<boolean>
}

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`
const signerName = (seat: Seat): string => seat.display_name || seat.handle
const isDocumentHidden = (): boolean => document.hidden || document.visibilityState === 'hidden'
const hasModifierKey = (ev: ModifierEventLike): boolean =>
  ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey
const isEnterKey = (ev: KeyEventLike): boolean =>
  ev.key === 'Enter' || ev.code === 'NumpadEnter'
const isSpaceKey = (ev: KeyEventLike): boolean =>
  ev.key === ' ' || ev.code === 'Space' || ev.key === 'Spacebar'
const isForeignPointer = (trackedId: number | null, ev: { pointerId?: number }): boolean =>
  trackedId !== null && typeof ev.pointerId === 'number' && ev.pointerId !== trackedId
const isSecondaryPointer = (ev: PointerEventLike): boolean => {
  const trusted = ev.isTrusted === true || ev.nativeEvent?.isTrusted === true
  const isUntypedSyntheticDefault = !trusted && !ev.pointerType && (!ev.pointerId || ev.pointerId === 0)
  return ev.isPrimary === false && !isUntypedSyntheticDefault
}

function readBoxRect(el: HTMLElement | null): BoxRect | null {
  if (!el || typeof el.getBoundingClientRect !== 'function') return null
  const r = el.getBoundingClientRect()
  if (
    !Number.isFinite(r.left) || !Number.isFinite(r.top) || !Number.isFinite(r.right)
    || !Number.isFinite(r.bottom) || !Number.isFinite(r.width) || !Number.isFinite(r.height)
  ) return null
  if (r.width === 0 && r.height === 0 && r.left === 0 && r.top === 0) return null
  return { left: r.left, top: r.top, right: r.right, bottom: r.bottom, width: r.width, height: r.height }
}

function rectShifted(a: BoxRect | null, b: BoxRect | null): boolean {
  if (!a || !b) return false
  return Math.abs(a.left - b.left) > SHIFT_TOLERANCE_PX
    || Math.abs(a.top - b.top) > SHIFT_TOLERANCE_PX
    || Math.abs(a.right - b.right) > SHIFT_TOLERANCE_PX
    || Math.abs(a.bottom - b.bottom) > SHIFT_TOLERANCE_PX
    || Math.abs(a.width - b.width) > SHIFT_TOLERANCE_PX
    || Math.abs(a.height - b.height) > SHIFT_TOLERANCE_PX
}

const isPointInsideRect = (rect: BoxRect | null, x: number, y: number, pad = 0): boolean =>
  !rect || (x >= rect.left - pad && x <= rect.right + pad && y >= rect.top - pad && y <= rect.bottom + pad)

function isPointerOnControl(btn: HTMLButtonElement | null, ev: PointerEventLike | undefined): boolean {
  if (!btn || !ev || !(ev.target instanceof Node)) return false
  if (btn.contains(ev.target)) return true
  if (!btn.disabled || !ev.target.contains(btn)) return false
  const rect = readBoxRect(btn)
  return (
    rect !== null && rect.width > 0 && rect.height > 0
    && typeof ev.clientX === 'number' && typeof ev.clientY === 'number'
    && Number.isFinite(ev.clientX) && Number.isFinite(ev.clientY)
    && isPointInsideRect(rect, ev.clientX, ev.clientY, TOUCH_DRAG_FUZZ_PX)
  )
}

const refusalBannerStore = (store: DraftStore): CardBannerStore => ({
  get: (key) => store.refusal(key) || '',
  set: (key, value) => { store.setRefusal(key, value ? value : null) },
})

function noticeActionUrl(act: CardNoticeActKind, targetId: string | null): string | null {
  if (!targetId) return null
  if (act === 'withdraw') return `/api/console/notices/${encodeURIComponent(targetId)}/withdraw`
  if (act === 'instruction') return `/api/console/notices/${encodeURIComponent(targetId)}/instruction`
  return null
}

function clearPresentedRefusal(store: DraftStore, ref: PresentedUnmountedRefusal): void {
  if (!store.sending(ref.url) && store.refusal(ref.url) === ref.text) store.setRefusal(ref.url, null)
}

async function throwRefusal(r: Response, fallback: string): Promise<never> {
  const parsed = await r.json().catch(() => null)
  const detail = typeof parsed?.detail === 'string'
    ? parsed.detail
    : parsed?.detail !== null
      && typeof parsed?.detail === 'object'
      && !Array.isArray(parsed.detail)
      && typeof (parsed.detail as { message?: unknown }).message === 'string'
      ? (parsed.detail as { message: string }).message
      : null
  throw new Error(detail || `${fallback} (${r.status})`)
}

async function readErrorSentence(r: Response, fallback: string): Promise<string> {
  try {
    await throwRefusal(r, fallback)
    return `${fallback} (${r.status})`
  } catch (err) {
    return visibleOrFallback((err as Error).message, `${fallback} (${r.status})`)
  }
}

async function postAction({
  url,
  payload,
  fallback,
  answer,
  onStatus,
}: {
  url: string
  payload: Record<string, unknown>
  fallback: string
  answer: (r: Response) => Response
  onStatus?: (status: number) => void
}): Promise<Record<string, unknown> | null> {
  let raw: Response
  try {
    raw = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  } catch (err) {
    throw new Error(visibleOrFallback((err as Error)?.message, fallback))
  }
  const r = answer(raw)
  if (!r.ok) {
    onStatus?.(r.status)
    try {
      await throwRefusal(r, fallback)
    } catch (err) {
      const next = new Error(visibleOrFallback((err as Error)?.message, `${fallback} (${r.status})`))
      tagAuthError(next, r)
      throw next
    }
  }
  const body: unknown = await r.json().catch(() => null)
  return isPlainObject(body) ? body : null
}

function HoldToSign({
  ready, sending, seatHandle, draftKey, label, small, weight, named, compatDeadlinesRef, onCommit,
}: HoldToSignProps) {
  const weightId = useId()
  const [holding, setHolding] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [localSending, setLocalSending] = useState(false)
  const busy = sending || localSending
  const mountedRef = useRef(true)
  const confirmingRef = useRef(false)
  const inFlight = useRef(false)
  const sendingRef = useRef(busy)
  sendingRef.current = busy
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const holdSource = useRef<'pointer' | 'key' | null>(null)
  const holdStartedAt = useRef(0)
  const startRect = useRef<BoxRect | null>(null)
  const activePointerId = useRef<number | null>(null)
  const committedPointerId = useRef<number | null>(null)
  const localSuppressClickUntil = useRef<number>(0)
  const compatKey = named ? named.act : null
  const pointerHeldCommitted = useRef(false)
  const detachHoldGuards = useRef<(() => void) | null>(null)
  const detachPostCommitPointer = useRef<(() => void) | null>(null)
  const stepInteracting = useRef(false)
  const stepInteractSeq = useRef(0)
  const stepPointerActiveRef = useRef(false)
  const stepActivePointerIdRef = useRef<number | null>(null)
  const readyRef = useRef(ready)
  readyRef.current = ready
  const onCommitRef = useRef(onCommit)
  onCommitRef.current = onCommit
  const draftKeyRef = useRef(draftKey)
  draftKeyRef.current = draftKey
  const holdDraftKeyRef = useRef<string | undefined>(draftKey)
  const openedDraftKeyRef = useRef<string | undefined>(draftKey)
  const lastDraft = useRef(draftKey)
  const lastSeatHandleRef = useRef(seatHandle)
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const returnFocus = useRef(false)

  const readSuppressUntil = useCallback((): number => {
    const now = Date.now()
    const map = compatDeadlinesRef ? compatDeadlinesRef.current : null
    if (map && compatKey) {
      let deadline = 0
      for (const [k, exp] of map) {
        if (exp <= now) map.delete(k)
        else if (k === compatKey) deadline = exp
      }
      return deadline
    }
    if (localSuppressClickUntil.current <= now) {
      localSuppressClickUntil.current = 0
      return 0
    }
    return localSuppressClickUntil.current
  }, [compatDeadlinesRef, compatKey])

  const writeSuppressUntil = useCallback((deadline: number) => {
    const now = Date.now()
    const map = compatDeadlinesRef ? compatDeadlinesRef.current : null
    if (map && compatKey) {
      for (const [k, exp] of map) {
        if (exp <= now) map.delete(k)
      }
      if (deadline > now) map.set(compatKey, deadline)
      else map.delete(compatKey)
    } else {
      localSuppressClickUntil.current = deadline > now ? deadline : 0
    }
  }, [compatDeadlinesRef, compatKey])

  const clearPostCommitPointer = useCallback(() => {
    if (detachPostCommitPointer.current !== null) {
      detachPostCommitPointer.current()
      detachPostCommitPointer.current = null
    }
    pointerHeldCommitted.current = false
    committedPointerId.current = null
  }, [])
  const clearClickSuppression = useCallback(() => {
    writeSuppressUntil(0)
    clearPostCommitPointer()
  }, [writeSuppressUntil, clearPostCommitPointer])
  const armClickSuppression = useCallback(() => {
    writeSuppressUntil(Date.now() + COMPAT_CLICK_MS)
  }, [writeSuppressUntil])

  const finishPostCommitPointer = useCallback((ev?: PointerEventLike) => {
    if (!pointerHeldCommitted.current) return
    if (ev) {
      if (isSecondaryPointer(ev)) return
      if (ev.type !== 'pointercancel' && typeof ev.button === 'number' && ev.button > 0) return
      if (isForeignPointer(committedPointerId.current, ev)) return
    }
    clearPostCommitPointer()
    if (!ev || ev.type === 'pointercancel' || !isPointerOnControl(control.current, ev)) {
      writeSuppressUntil(0)
      return
    }
    armClickSuppression()
  }, [clearPostCommitPointer, writeSuppressUntil, armClickSuppression])

  const watchPostCommitPointer = useCallback((pointerId: number | null) => {
    clearPostCommitPointer()
    pointerHeldCommitted.current = true
    committedPointerId.current = pointerId
    const onWindowRelease = (ev: PointerEvent) => { finishPostCommitPointer(ev) }
    const onCancelOrHide = () => { clearClickSuppression() }
    const onVisibility = () => { if (isDocumentHidden()) onCancelOrHide() }
    window.addEventListener('pointerup', onWindowRelease, { capture: true })
    window.addEventListener('pointercancel', onWindowRelease, { capture: true })
    window.addEventListener('touchcancel', onCancelOrHide, { capture: true })
    window.addEventListener('contextmenu', onCancelOrHide, { capture: true })
    window.addEventListener('blur', onCancelOrHide)
    window.addEventListener('pagehide', onCancelOrHide)
    document.addEventListener('visibilitychange', onVisibility)
    detachPostCommitPointer.current = () => {
      window.removeEventListener('pointerup', onWindowRelease, { capture: true })
      window.removeEventListener('pointercancel', onWindowRelease, { capture: true })
      window.removeEventListener('touchcancel', onCancelOrHide, { capture: true })
      window.removeEventListener('contextmenu', onCancelOrHide, { capture: true })
      window.removeEventListener('blur', onCancelOrHide)
      window.removeEventListener('pagehide', onCancelOrHide)
      document.removeEventListener('visibilitychange', onVisibility)
    }
  }, [clearPostCommitPointer, finishPostCommitPointer, clearClickSuppression])

  const clearStepInteracting = useCallback(() => {
    stepInteractSeq.current += 1
    stepInteracting.current = false
    stepPointerActiveRef.current = false
    stepActivePointerIdRef.current = null
  }, [])

  const markStepInteracting = useCallback(() => {
    const seq = ++stepInteractSeq.current
    stepInteracting.current = true
    queueMicrotask(() => {
      if (stepInteractSeq.current === seq) stepInteracting.current = false
    })
  }, [])

  const detachGuards = useCallback(() => {
    if (detachHoldGuards.current !== null) { detachHoldGuards.current(); detachHoldGuards.current = null }
  }, [])
  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    detachGuards()
    holdSource.current = null
    holdStartedAt.current = 0
    startRect.current = null
    activePointerId.current = null
    if (mountedRef.current) setHolding(false)
  }, [detachGuards])
  const close = useCallback((dismissed: boolean) => {
    clearStepInteracting()
    confirmingRef.current = false
    if (mountedRef.current) setConfirming(false)
    if (dismissed) {
      if (control.current && !control.current.disabled) {
        returnFocus.current = false
        control.current.focus()
      } else {
        returnFocus.current = true
      }
    } else {
      returnFocus.current = false
    }
  }, [clearStepInteracting])

  const abortHold = useCallback((watchRelease = false) => {
    const wasPointerHolding = timer.current !== null && holdSource.current === 'pointer'
    const pointerId = activePointerId.current
    const hadPointerCommit = pointerHeldCommitted.current
    const committedId = committedPointerId.current
    clearPostCommitPointer()
    stop()
    if (wasPointerHolding || hadPointerCommit) {
      if (watchRelease) watchPostCommitPointer(wasPointerHolding ? pointerId : committedId)
      armClickSuppression()
    }
  }, [clearPostCommitPointer, stop, watchPostCommitPointer, armClickSuppression])

  const disarmOnInvalidation = useCallback(() => {
    if ((timer.current !== null && holdSource.current === 'pointer') || pointerHeldCommitted.current) {
      abortHold(true)
    } else {
      stop()
      clearPostCommitPointer()
      readSuppressUntil()
    }
    if (!inFlight.current) {
      if (confirmingRef.current) close(false)
      else clearStepInteracting()
    }
  }, [abortHold, stop, clearPostCommitPointer, readSuppressUntil, close, clearStepInteracting])

  const checkPointerDrag = useCallback((ev: PointerEventLike & { clientX: number; clientY: number }) => {
    if (timer.current === null || holdSource.current !== 'pointer') return
    if (isSecondaryPointer(ev) || isForeignPointer(activePointerId.current, ev)) return
    const currentRect = readBoxRect(control.current)
    if (rectShifted(startRect.current, currentRect)) {
      abortHold(true)
      return
    }
    if (
      startRect.current !== null
      && Number.isFinite(ev.clientX) && Number.isFinite(ev.clientY)
      && (ev.clientX !== 0 || ev.clientY !== 0)
    ) {
      const pad = ev.pointerType === 'touch' ? TOUCH_DRAG_FUZZ_PX : 0
      if (!isPointInsideRect(currentRect || startRect.current, ev.clientX, ev.clientY, pad)) {
        abortHold(true)
      }
    }
  }, [abortHold])

  const attachGuards = useCallback(() => {
    detachGuards()
    const onScrollOrResize = () => { abortHold(true) }
    const checkLayoutShift = () => {
      if (timer.current !== null && rectShifted(startRect.current, readBoxRect(control.current))) {
        abortHold(true)
      }
    }
    const onWindowPointerMove = (ev: PointerEvent) => { checkPointerDrag(ev) }
    const onWindowPointerUp = (ev: PointerEvent) => {
      if (timer.current === null || holdSource.current !== 'pointer') return
      if (isSecondaryPointer(ev) || (typeof ev.button === 'number' && ev.button > 0)) return
      if (isForeignPointer(activePointerId.current, ev)) return
      const elapsed = holdStartedAt.current > 0 ? Date.now() - holdStartedAt.current : 0
      stop()
      if (elapsed >= ABORTED_HOLD_CLICK_MS && isPointerOnControl(control.current, ev)) {
        armClickSuppression()
      }
    }
    const onWindowPointerCancel = (ev: PointerEvent) => {
      if (timer.current === null || holdSource.current !== 'pointer') return
      if (isSecondaryPointer(ev) || isForeignPointer(activePointerId.current, ev)) return
      stop(); clearClickSuppression()
    }
    const onWindowTouchCancel = () => {
      if (timer.current !== null && holdSource.current === 'pointer') { stop(); clearClickSuppression() }
    }
    const onWindowContextMenu = () => {
      if (timer.current !== null) { stop(); clearClickSuppression() }
    }
    const onPopState = () => {
      abortHold(true)
      if (confirmingRef.current && !inFlight.current) close(false)
    }
    const onHide = () => {
      stop(); clearClickSuppression()
      if (confirmingRef.current && !inFlight.current) close(false)
    }
    const onVisibility = () => { if (isDocumentHidden()) onHide() }
    let ro: ResizeObserver | null = null
    if (typeof ResizeObserver !== 'undefined' && control.current) {
      try { ro = new ResizeObserver(checkLayoutShift); ro.observe(control.current) } catch { ro = null }
    }
    let po: PerformanceObserver | null = null
    if (typeof PerformanceObserver !== 'undefined') {
      try {
        po = new PerformanceObserver(checkLayoutShift)
        po.observe({ type: 'layout-shift', buffered: false } as PerformanceObserverInit)
      } catch { po = null }
    }
    window.addEventListener('scroll', onScrollOrResize, { capture: true, passive: true })
    window.addEventListener('resize', onScrollOrResize, { passive: true })
    window.addEventListener('pointermove', onWindowPointerMove, { capture: true, passive: true })
    window.addEventListener('pointerup', onWindowPointerUp, { capture: true })
    window.addEventListener('pointercancel', onWindowPointerCancel, { capture: true })
    window.addEventListener('touchcancel', onWindowTouchCancel, { capture: true })
    window.addEventListener('contextmenu', onWindowContextMenu, { capture: true })
    window.addEventListener('popstate', onPopState)
    window.addEventListener('blur', onHide)
    window.addEventListener('pagehide', onHide)
    document.addEventListener('visibilitychange', onVisibility)
    const vv = window.visualViewport
    if (vv) {
      vv.addEventListener('resize', onScrollOrResize, { passive: true })
      vv.addEventListener('scroll', onScrollOrResize, { passive: true })
    }
    detachHoldGuards.current = () => {
      if (ro) ro.disconnect()
      if (po) po.disconnect()
      window.removeEventListener('scroll', onScrollOrResize, { capture: true })
      window.removeEventListener('resize', onScrollOrResize)
      window.removeEventListener('pointermove', onWindowPointerMove, { capture: true })
      window.removeEventListener('pointerup', onWindowPointerUp, { capture: true })
      window.removeEventListener('pointercancel', onWindowPointerCancel, { capture: true })
      window.removeEventListener('touchcancel', onWindowTouchCancel, { capture: true })
      window.removeEventListener('contextmenu', onWindowContextMenu, { capture: true })
      window.removeEventListener('popstate', onPopState)
      window.removeEventListener('blur', onHide)
      window.removeEventListener('pagehide', onHide)
      document.removeEventListener('visibilitychange', onVisibility)
      if (vv) {
        vv.removeEventListener('resize', onScrollOrResize)
        vv.removeEventListener('scroll', onScrollOrResize)
      }
    }
  }, [detachGuards, abortHold, checkPointerDrag, stop, armClickSuppression, clearClickSuppression, close])

  useLayoutEffect(() => {
    mountedRef.current = true
    return () => {
      mountedRef.current = false
      stop()
      clearPostCommitPointer()
      clearStepInteracting()
    }
  }, [stop, clearPostCommitPointer, clearStepInteracting])

  useEffect(() => {
    if (!confirming) return
    const dismissOnLeave = () => {
      if (confirmingRef.current && !inFlight.current) close(false)
    }
    const onVisibility = () => { if (isDocumentHidden()) dismissOnLeave() }
    const onOutsidePointerDown = (ev: PointerEvent) => {
      if (isSecondaryPointer(ev) || (typeof ev.button === 'number' && ev.button > 0)) return
      if (!confirmingRef.current || inFlight.current) return
      if (ev.target instanceof Node && stepRef.current && !stepRef.current.contains(ev.target)) close(false)
    }
    const onStepPointerEnd = (ev: PointerEvent) => {
      if (!stepPointerActiveRef.current || isSecondaryPointer(ev)) return
      if (ev.type !== 'pointercancel' && typeof ev.button === 'number' && ev.button > 0) return
      if (isForeignPointer(stepActivePointerIdRef.current, ev)) return
      stepPointerActiveRef.current = false
      stepActivePointerIdRef.current = null
      if (ev.type === 'pointercancel') {
        clearStepInteracting()
        if (confirmingRef.current && !inFlight.current) close(false)
        return
      }
      const inside = stepRef.current !== null && ev.target instanceof Node && stepRef.current.contains(ev.target)
      if (!inside) {
        clearStepInteracting()
        if (confirmingRef.current && !inFlight.current) close(false)
        return
      }
      markStepInteracting()
    }
    const onConfirmCancel = () => {
      clearStepInteracting()
      if (confirmingRef.current && !inFlight.current) close(false)
    }
    const onStepTouchCancel = () => {
      if (!stepPointerActiveRef.current || inFlight.current) return
      clearStepInteracting()
      if (confirmingRef.current) close(false)
    }
    const onOutsideFocusIn = (ev: FocusEvent) => {
      if (!confirmingRef.current || inFlight.current) return
      if (ev.target instanceof Node && stepRef.current && !stepRef.current.contains(ev.target)) close(false)
    }
    const onWindowKeyDown = (ev: KeyboardEvent) => {
      if (ev.key === 'Escape' && confirmingRef.current && !inFlight.current) {
        ev.preventDefault(); close(true)
      }
    }
    window.addEventListener('pointerdown', onOutsidePointerDown, { capture: true })
    window.addEventListener('pointerup', onStepPointerEnd, { capture: true })
    window.addEventListener('pointercancel', onStepPointerEnd, { capture: true })
    window.addEventListener('touchcancel', onStepTouchCancel, true)
    window.addEventListener('contextmenu', onConfirmCancel, true)
    document.addEventListener('focusin', onOutsideFocusIn)
    window.addEventListener('keydown', onWindowKeyDown)
    window.addEventListener('blur', dismissOnLeave)
    window.addEventListener('popstate', dismissOnLeave)
    window.addEventListener('pagehide', dismissOnLeave)
    document.addEventListener('visibilitychange', onVisibility)
    return () => {
      window.removeEventListener('pointerdown', onOutsidePointerDown, { capture: true })
      window.removeEventListener('pointerup', onStepPointerEnd, { capture: true })
      window.removeEventListener('pointercancel', onStepPointerEnd, { capture: true })
      window.removeEventListener('touchcancel', onStepTouchCancel, true)
      window.removeEventListener('contextmenu', onConfirmCancel, true)
      document.removeEventListener('focusin', onOutsideFocusIn)
      window.removeEventListener('keydown', onWindowKeyDown)
      window.removeEventListener('blur', dismissOnLeave)
      window.removeEventListener('popstate', dismissOnLeave)
      window.removeEventListener('pagehide', dismissOnLeave)
      document.removeEventListener('visibilitychange', onVisibility)
    }
  }, [confirming, close, clearStepInteracting, markStepInteracting])

  useLayoutEffect(() => { if (!ready) disarmOnInvalidation() }, [ready, disarmOnInvalidation])
  useEffect(() => { if (busy) stop() }, [busy, stop])
  useLayoutEffect(() => {
    if (sending && confirmingRef.current && !inFlight.current) close(false)
  }, [sending, close])
  useLayoutEffect(() => {
    if (lastDraft.current !== draftKey) {
      lastDraft.current = draftKey
      disarmOnInvalidation()
    }
  }, [draftKey, disarmOnInvalidation])
  useLayoutEffect(() => {
    if (lastSeatHandleRef.current !== seatHandle) {
      lastSeatHandleRef.current = seatHandle
      stop()
      clearPostCommitPointer()
      readSuppressUntil()
      clearStepInteracting()
      confirmingRef.current = false
      returnFocus.current = false
      setConfirming(false)
    }
  }, [seatHandle, stop, clearPostCommitPointer, readSuppressUntil, clearStepInteracting])
  useEffect(() => { if (confirming) stepRef.current?.focus() }, [confirming])
  useEffect(() => { if (!busy && !ready) returnFocus.current = false }, [busy, ready])
  useEffect(() => {
    if (!returnFocus.current || confirming || busy || !ready) return
    returnFocus.current = false
    const at = document.activeElement
    if (at && at !== document.body && at !== control.current) return
    control.current?.focus()
  }, [ready, confirming, busy])

  async function send(): Promise<boolean> {
    if (!mountedRef.current || inFlight.current || sendingRef.current) return false
    inFlight.current = true
    setLocalSending(true)
    try {
      return await onCommitRef.current()
    } finally {
      inFlight.current = false
      if (mountedRef.current) setLocalSending(false)
    }
  }

  const commit = () => {
    const source = holdSource.current
    const pointerId = activePointerId.current
    const startedDraft = holdDraftKeyRef.current
    const initialRect = startRect.current
    stop()
    if (
      !mountedRef.current || !readyRef.current || inFlight.current || sendingRef.current
      || startedDraft !== draftKeyRef.current || isDocumentHidden()
    ) return
    if (source === 'pointer') {
      watchPostCommitPointer(pointerId)
      armClickSuppression()
    }
    if (rectShifted(initialRect, readBoxRect(control.current))) return
    void send()
  }

  function start(source: 'pointer' | 'key', pointerId: number | null) {
    if (
      !mountedRef.current || !readyRef.current || inFlight.current || sendingRef.current
      || timer.current !== null || isDocumentHidden()
    ) return
    clearClickSuppression()
    holdSource.current = source
    holdStartedAt.current = source === 'pointer' ? Date.now() : 0
    startRect.current = readBoxRect(control.current)
    activePointerId.current = pointerId
    holdDraftKeyRef.current = draftKeyRef.current
    setHolding(true)
    attachGuards()
    timer.current = setTimeout(commit, HOLD_MS)
  }

  function openStep() {
    stop()
    if (!mountedRef.current || !ready || confirming || inFlight.current || busy || isDocumentHidden()) return
    openedDraftKeyRef.current = draftKeyRef.current
    confirmingRef.current = true
    setConfirming(true)
  }

  async function confirm() {
    clearStepInteracting()
    if (
      !mountedRef.current || !readyRef.current || !confirmingRef.current
      || inFlight.current || sendingRef.current || isDocumentHidden()
    ) return
    if (openedDraftKeyRef.current !== draftKeyRef.current) {
      if (confirmingRef.current) close(false)
      return
    }
    let accepted = false
    try {
      accepted = await send()
    } finally {
      if (mountedRef.current) {
        if (accepted) {
          if (confirmingRef.current) close(false)
          else returnFocus.current = false
        } else if (confirmingRef.current) {
          const at = document.activeElement
          close(!at || at === document.body || stepRef.current?.contains(at) === true)
        }
      }
    }
  }

  const isIgnoredTrackedPointer = (ev: PointerEventLike): boolean =>
    isSecondaryPointer(ev)
    || (holdSource.current === 'pointer' && isForeignPointer(activePointerId.current, ev))
    || (pointerHeldCommitted.current && isForeignPointer(committedPointerId.current, ev))

  const cancelPointerHold = () => {
    if (holdSource.current === 'pointer' || pointerHeldCommitted.current) {
      stop()
      clearClickSuppression()
    }
  }

  const confirmId = named ? `${named.act}-confirm` : undefined
  const cancelId = named ? `${named.act}-cancel` : undefined

  return (
    <div className="actrow">
      <button
        type="button"
        ref={control}
        id={named ? named.act : undefined}
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready || busy}
        aria-labelledby={named ? `${named.name} ${named.act}` : undefined}
        aria-describedby={weightId}
        onPointerDown={(ev) => {
          if (isSecondaryPointer(ev) || (typeof ev.button === 'number' && ev.button > 0) || hasModifierKey(ev)) return
          start('pointer', typeof ev.pointerId === 'number' ? ev.pointerId : null)
        }}
        onPointerMove={(ev) => { checkPointerDrag(ev) }}
        onPointerUp={(ev) => {
          if (isSecondaryPointer(ev) || (typeof ev.button === 'number' && ev.button > 0)) return
          if (holdSource.current === 'pointer' && isForeignPointer(activePointerId.current, ev)) return
          const elapsed = holdStartedAt.current > 0 ? Date.now() - holdStartedAt.current : 0
          const wasPointerHold = timer.current !== null && holdSource.current === 'pointer'
          if (holdSource.current === 'pointer') stop()
          if (wasPointerHold && elapsed >= ABORTED_HOLD_CLICK_MS) armClickSuppression()
          finishPostCommitPointer(ev)
        }}
        onPointerLeave={(ev) => {
          if (holdSource.current === 'key' || isIgnoredTrackedPointer(ev)) return
          abortHold(true)
        }}
        onPointerCancel={(ev) => {
          if (holdSource.current === 'key' || isIgnoredTrackedPointer(ev)) return
          cancelPointerHold()
        }}
        onTouchMove={(ev) => {
          if (timer.current === null || holdSource.current !== 'pointer') return
          const currentRect = readBoxRect(control.current)
          if (rectShifted(startRect.current, currentRect)) { abortHold(true); return }
          const touch = ev.touches && ev.touches.length > 0
            ? ev.touches[0]
            : ev.changedTouches && ev.changedTouches.length > 0 ? ev.changedTouches[0] : null
          if (
            touch && startRect.current !== null
            && Number.isFinite(touch.clientX) && Number.isFinite(touch.clientY)
            && (touch.clientX !== 0 || touch.clientY !== 0)
            && !isPointInsideRect(currentRect || startRect.current, touch.clientX, touch.clientY, TOUCH_DRAG_FUZZ_PX)
          ) {
            abortHold(true)
          }
        }}
        onTouchCancel={() => { if (holdSource.current !== 'key') cancelPointerHold() }}
        onContextMenu={() => { if (timer.current !== null) { stop(); clearClickSuppression() } }}
        onClick={(ev) => {
          if (hasModifierKey(ev)) return
          if (pointerHeldCommitted.current || Date.now() < readSuppressUntil()) {
            clearClickSuppression()
            return
          }
          clearClickSuppression()
          openStep()
        }}
        onKeyDown={(ev) => {
          if (isEnterKey(ev)) {
            ev.preventDefault()
            if (!hasModifierKey(ev) && !ev.repeat) {
              clearClickSuppression()
              openStep()
            }
          } else if (isSpaceKey(ev)) {
            ev.preventDefault()
            if (!hasModifierKey(ev) && !ev.repeat) start('key', null)
          }
        }}
        onKeyUp={(ev) => {
          if (isSpaceKey(ev)) {
            ev.preventDefault()
            if (holdSource.current === 'key') stop()
          } else if (isEnterKey(ev) && hasModifierKey(ev)) {
            ev.preventDefault()
          }
        }}
        onBlur={() => { if (timer.current !== null) abortHold(true) }}
      >
        {label}
        <small>{small}</small>
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      <p className="wnote" id={weightId}>{weight}</p>
      {confirming && (
        <div
          role="group"
          aria-label={named ? undefined : CONFIRM(label)}
          aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
          aria-describedby={weightId}
          tabIndex={-1}
          ref={stepRef}
          className="confirmstep"
          onPointerDown={(ev) => {
            if (isSecondaryPointer(ev) || (typeof ev.button === 'number' && ev.button > 0) || hasModifierKey(ev)) return
            if (stepPointerActiveRef.current) return
            stepPointerActiveRef.current = true
            stepActivePointerIdRef.current = typeof ev.pointerId === 'number' ? ev.pointerId : null
            markStepInteracting()
          }}
          onMouseDown={(ev) => {
            if ((typeof ev.button === 'number' && ev.button > 0) || hasModifierKey(ev)) return
            markStepInteracting()
          }}
          onKeyDown={(ev) => {
            if (ev.key === 'Escape') {
              ev.preventDefault()
              if (!inFlight.current) close(true)
            }
          }}
          onBlur={(ev) => {
            const next = ev.relatedTarget as Node | null
            if (!next) {
              if (inFlight.current || stepInteracting.current || stepPointerActiveRef.current) {
                return
              }
              close(false)
              return
            }
            if (!stepRef.current?.contains(next) && !inFlight.current) {
              close(false)
            }
          }}
        >
          <small>{small}</small>{' '}
          <button
            type="button"
            className="fill"
            id={confirmId}
            aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
            aria-describedby={weightId}
            disabled={!ready || busy}
            onKeyDown={(ev) => {
              if ((isEnterKey(ev) || isSpaceKey(ev)) && (hasModifierKey(ev) || ev.repeat)) ev.preventDefault()
            }}
            onKeyUp={(ev) => {
              if ((isEnterKey(ev) || isSpaceKey(ev)) && hasModifierKey(ev)) ev.preventDefault()
            }}
            onClick={(ev) => {
              clearStepInteracting()
              if (hasModifierKey(ev)) { ev.preventDefault(); return }
              void confirm()
            }}
          >
            {CONFIRM(label)}
          </button>{' '}
          <button
            type="button"
            className="quiet"
            id={cancelId}
            aria-labelledby={named && cancelId ? `${named.name} ${cancelId}` : undefined}
            disabled={busy}
            onClick={() => {
              clearStepInteracting()
              if (!inFlight.current) close(true)
            }}
          >
            Cancel
          </button>
        </div>
      )}
    </div>
  )
}

// ── Control 1: Withdraw approved notice ─────────────────────────────────────

function WithdrawNoticeAct({
  notice, seat, seatSessionGenRef, compatDeadlinesRef, onOutcome, onDismissBanner,
}: NoticeActProps) {
  const url = `/api/console/notices/${encodeURIComponent(notice.notice_id)}/withdraw`
  const [reason, setReason] = useDraft(`cna:withdraw:${notice.notice_id}`)
  const answer = useAct(setReason)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const ready = hasVisibleCharacter(reason) && !sending

  const inputId = `cna-withdraw-reason-${notice.notice_id}`
  const labelId = `cna-withdraw-reason-label-${notice.notice_id}`
  const whoId = `cna-withdraw-who-${notice.notice_id}`

  async function commit(): Promise<boolean> {
    const capturedGen = seatSessionGenRef.current
    let accepted = false
    await once(async () => {
      if (seatSessionGenRef.current !== capturedGen) return
      setRefused(null)
      onDismissBanner('withdraw', notice.notice_id, capturedGen)
      let status = 0
      try {
        await postAction({
          url, payload: { reason }, fallback: 'the withdrawal was refused',
          answer: (r) => {
            if (seatSessionGenRef.current === capturedGen) return answer(r)
            if (r.ok) setReason('')
            return r
          },
          onStatus: (s) => { status = s },
        })
        if (seatSessionGenRef.current !== capturedGen) return
        accepted = true
        onOutcome(
          'confirmed', 'withdraw', notice.notice_id,
          `Notice withdrawn (${notice.notice_id}) by ${signerName(seat)}.`,
          capturedGen,
        )
      } catch (err) {
        if (seatSessionGenRef.current !== capturedGen) return
        const msg = visibleOrFallback((err as Error)?.message, 'the withdrawal was refused')
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if ((status === 404 || status === 409) && authEpoch === undefined) {
          onOutcome('refused', 'withdraw', notice.notice_id, msg, capturedGen)
        }
      }
    })
    return accepted
  }

  return (
    <article className="esc" data-notice-id={notice.notice_id}>
      <div className="esckick">approved notice</div>
      <div className="escwho" id={whoId}>{notice.notice_id}</div>
      <div className="escmeta">
        {notice.approval
          ? `Approved by ${notice.approval.approver_ref} · owner ${notice.owner_ref}`
          : `Owner ${notice.owner_ref}`}
      </div>
      <div className="escact">
        <label className="reasonlabel" htmlFor={inputId} id={labelId}>
          Why this approved notice is withdrawn
        </label>
        <input
          id={inputId}
          className="reasonin"
          value={reason}
          disabled={sending}
          aria-labelledby={`${whoId} ${labelId}`}
          onChange={(ev) => {
            setRefused(null)
            onDismissBanner('withdraw', notice.notice_id, seatSessionGenRef.current)
            setReason(ev.target.value)
          }}
        />
        <HoldToSign
          ready={ready}
          sending={sending}
          seatHandle={seat.handle}
          draftKey={`${notice.notice_id}\u0000${reason}`}
          label="Hold to withdraw notice"
          small={`withdrawn by ${signerName(seat)} · reason required · sealed`}
          weight="Recalls this approved notice before dispatch and supersedes its prior approval on the record."
          named={{ act: `cna-withdraw-act-${notice.notice_id}`, name: whoId }}
          compatDeadlinesRef={compatDeadlinesRef}
          onCommit={commit}
        />
        {refused && <p className="refused" role="status">{refused}</p>}
      </div>
    </article>
  )
}

// ── Control 2: Draft instruction line ───────────────────────────────────────

function DraftInstructionAct({
  notice, seat, seatSessionGenRef, compatDeadlinesRef, onOutcome, onDismissBanner,
}: NoticeActProps) {
  const url = `/api/console/notices/${encodeURIComponent(notice.notice_id)}/instruction`
  const [line, setLine] = useDraft(`cna:instruction:${notice.notice_id}`)
  const answer = useAct(setLine)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)

  const saveReady = hasVisibleCharacter(line) && !sending
  const clearReady = !sending
  const inputId = `cna-inst-line-${notice.notice_id}`
  const labelId = `cna-inst-line-label-${notice.notice_id}`
  const whoId = `cna-inst-who-${notice.notice_id}`

  async function submitInstruction(
    nextLine: string | null,
    fallback: string,
    verb: 'saved' | 'cleared',
  ): Promise<boolean> {
    const capturedGen = seatSessionGenRef.current
    let accepted = false
    await once(async () => {
      if (seatSessionGenRef.current !== capturedGen) return
      setRefused(null)
      onDismissBanner('instruction', notice.notice_id, capturedGen)
      let status = 0
      try {
        const res = await postAction({
          url, payload: { line: nextLine }, fallback,
          answer: (r) => {
            if (seatSessionGenRef.current === capturedGen) return answer(r)
            if (r.ok) setLine('')
            return r
          },
          onStatus: (s) => { status = s },
        })
        if (seatSessionGenRef.current !== capturedGen) return
        accepted = true
        const typedBy = res && typeof res.typed_by === 'string'
          ? visibleOrFallback(res.typed_by, signerName(seat))
          : signerName(seat)
        onOutcome(
          'confirmed', 'instruction', notice.notice_id,
          `Instruction line ${verb} for ${notice.notice_id} by ${typedBy}.`,
          capturedGen,
        )
      } catch (err) {
        if (seatSessionGenRef.current !== capturedGen) return
        const msg = visibleOrFallback((err as Error)?.message, fallback)
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if ((status === 404 || status === 409) && authEpoch === undefined) {
          onOutcome('refused', 'instruction', notice.notice_id, msg, capturedGen)
        }
      }
    })
    return accepted
  }

  return (
    <article className="esc" data-notice-id={notice.notice_id}>
      <div className="esckick">{notice.state}</div>
      <div className="escwho" id={whoId}>{notice.notice_id}</div>
      <div className="escmeta">
        {notice.words.instruction !== null
          ? `Current instruction: ${notice.words.instruction}`
          : 'No instruction line recorded yet.'}
      </div>
      <div className="escact">
        <label className="reasonlabel" htmlFor={inputId} id={labelId}>
          Operator instruction line (editable before approval)
        </label>
        <input
          id={inputId}
          className="reasonin"
          value={line}
          disabled={sending}
          aria-labelledby={`${whoId} ${labelId}`}
          onChange={(ev) => {
            setRefused(null)
            onDismissBanner('instruction', notice.notice_id, seatSessionGenRef.current)
            setLine(ev.target.value)
          }}
        />
        <HoldToSign
          ready={saveReady}
          sending={sending}
          seatHandle={seat.handle}
          draftKey={`save\u0000${notice.notice_id}\u0000${line}`}
          label="Hold to save instruction"
          small={`typed by ${signerName(seat)} · editable until signed`}
          weight="Writes this operator-typed instruction line into the notice draft before approval."
          named={{ act: `cna-inst-save-${notice.notice_id}`, name: whoId }}
          compatDeadlinesRef={compatDeadlinesRef}
          onCommit={() => submitInstruction(line, 'the instruction update was refused', 'saved')}
        />
        <HoldToSign
          ready={clearReady}
          sending={sending}
          seatHandle={seat.handle}
          draftKey={`clear\u0000${notice.notice_id}\u0000${line}`}
          label="Hold to clear instruction"
          small={`cleared by ${signerName(seat)} · sets line to null`}
          weight="Clears the operator instruction slot on this draft so it renders empty."
          named={{ act: `cna-inst-clear-${notice.notice_id}`, name: whoId }}
          compatDeadlinesRef={compatDeadlinesRef}
          onCommit={() => submitInstruction(null, 'clearing the instruction was refused', 'cleared')}
        />
        {refused && <p className="refused" role="status">{refused}</p>}
      </div>
    </article>
  )
}

// ── Panel root ──────────────────────────────────────────────────────────────

type CardNoticeActionsProps = { cardId: string; seat?: Seat | null; collapsed?: boolean }

function CardNoticeActionsInner({ cardId, seat = null, collapsed = false }: CardNoticeActionsProps) {
  const [open, setOpen] = useState(!collapsed)
  const openRef = useRef(open)
  openRef.current = open
  const [openEpoch, setOpenEpoch] = useState(0)
  const [snapshot, setSnapshot] = useState<CardActionSnapshot | null>(null)
  const [acted, markActed] = useActed(`card-actions:${cardId}`)
  const [caseRoomActed, markCaseRoomActed] = useActed(`caseroom:${cardId}`)
  const [holdsActed, markHoldsActed] = useActed(`holds:${cardId}`)
  const read = useConsoleRead()
  const reqSeq = useRef(0)
  const unmounted = useRef(false)
  const compatSuppressUntilRef = useRef<Map<string, number>>(new Map())
  const seatHandle = seat ? seat.handle : null
  const store = useContext(Drafts)
  const seatSessionGenRef = useRef(1)
  const prevSeatRef = useRef(seatHandle)
  const prevStoreRef = useRef(store)
  if (prevSeatRef.current !== seatHandle || prevStoreRef.current !== store) {
    prevSeatRef.current = seatHandle
    prevStoreRef.current = store
    seatSessionGenRef.current += 1
  }
  const seatSessionGen = seatSessionGenRef.current
  const [bannerState, setBannerState] = useState<{
    cardId: string; seatHandle: string; entries: CardBannerEntry[]
  }>(() => ({
    cardId, seatHandle: seatHandle || '',
    entries: store && seatHandle ? readCardBanners(refusalBannerStore(store), cardId) : [],
  }))
  const presentedSeqsRef = useRef<{
    storageKey: string; seqs: Map<string, number>; unmountedRefusals: Map<string, PresentedUnmountedRefusal>
  }>({ storageKey: cardBannersStorageKey(cardId), seqs: new Map(), unmountedRefusals: new Map() })

  const prevReadActedRef = useRef({ store, cardId, seatHandle, acted, caseRoomActed, holdsActed })

  const dismissPresentedBanners = useCallback(() => {
    const storageKey = cardBannersStorageKey(cardId)
    const presented = presentedSeqsRef.current
    presentedSeqsRef.current = { storageKey, seqs: new Map(), unmountedRefusals: new Map() }
    if (presented.storageKey !== storageKey || presented.seqs.size === 0) return
    if (store) {
      const bannerStore = refusalBannerStore(store)
      for (const entry of readCardBanners(bannerStore, cardId)) {
        if (presented.seqs.get(entry.key) === entry.seq) {
          dismissCardBanner(bannerStore, cardId, entry.key)
          const presentedRefusal = presented.unmountedRefusals.get(entry.key)
          if (presentedRefusal && presentedRefusal.seq === entry.seq) {
            clearPresentedRefusal(store, presentedRefusal)
          }
        }
      }
    } else if (!unmounted.current) {
      setBannerState((prev) => ({
        ...prev,
        entries: prev.entries.filter((entry) => presented.seqs.get(entry.key) !== entry.seq),
      }))
    }
  }, [store, cardId])

  useEffect(() => {
    const compatDeadlines = compatSuppressUntilRef.current
    unmounted.current = false
    return () => {
      unmounted.current = true
      reqSeq.current += 1
      compatDeadlines.clear()
    }
  }, [])

  // Hydrate unseen status/stale banners that settled while unmounted across
  // issue 941 route transitions, and on unmount (or card/seat change) clear
  // only banner keys whose stored seq still matches what was presented on a
  // healthy settled read (never wiping a newly arrived concurrent settlement).
  useEffect(() => {
    const storageKey = cardBannersStorageKey(cardId)
    presentedSeqsRef.current = { storageKey, seqs: new Map(), unmountedRefusals: new Map() }
    if (!store || !seatHandle) {
      setBannerState({ cardId, seatHandle: seatHandle || '', entries: [] })
      return
    }
    const bannerStore = refusalBannerStore(store)
    const follow = () => {
      setBannerState({ cardId, seatHandle, entries: readCardBanners(bannerStore, cardId) })
    }
    follow()
    const unsub = store.subscribe(follow)
    return () => {
      unsub()
      dismissPresentedBanners()
    }
  }, [store, cardId, seatHandle, dismissPresentedBanners])

  useEffect(() => { setSnapshot(null) }, [cardId, seatHandle])

  useEffect(() => {
    const prev = prevReadActedRef.current
    const sameScope = prev.store === store && prev.cardId === cardId && prev.seatHandle === seatHandle
    const actedChanged = sameScope && (
      prev.acted !== acted || prev.caseRoomActed !== caseRoomActed || prev.holdsActed !== holdsActed
    )
    prevReadActedRef.current = { store, cardId, seatHandle, acted, caseRoomActed, holdsActed }
    if (!open || !seatHandle) return
    if (actedChanged) dismissPresentedBanners()
    const seq = ++reqSeq.current
    const url = `/api/console/cards/${encodeURIComponent(cardId)}/notices`
    void (async (): Promise<ReadOutcome<CardNotice[]>> => {
      try {
        const r = await read(url)
        if (r.ok) {
          const parsed = parseCardNoticesWire(await r.json().catch(() => null))
          return parsed
            ? { kind: 'ok', data: parsed.notices }
            : { kind: 'failed', message: 'Card notices response was incomplete.' }
        }
        const message = await readErrorSentence(r, 'the notices read was refused')
        return r.status === 403
          ? { kind: 'forbidden', message }
          : r.status === 404 ? { kind: 'not_found', message } : { kind: 'failed', message }
      } catch {
        return { kind: 'failed', message: 'Card notices could not be loaded.' }
      }
    })().then((notices) => {
      if (unmounted.current || seq !== reqSeq.current) return
      setSnapshot({ cardId, seatHandle, openEpoch, acted, caseRoomActed, holdsActed, notices })
    })
    return () => { if (reqSeq.current === seq) reqSeq.current += 1 }
  }, [open, openEpoch, store, cardId, seatHandle, acted, caseRoomActed, holdsActed, read, dismissPresentedBanners])

  const handleDismissBanner = useCallback((
    act: CardNoticeActKind,
    targetId?: string | null,
    expectedGen?: number,
  ) => {
    if (expectedGen !== undefined && expectedGen !== seatSessionGenRef.current) return
    const entryKey = makeCardBannerKey(act, targetId)
    presentedSeqsRef.current.seqs.delete(entryKey)
    presentedSeqsRef.current.unmountedRefusals.delete(entryKey)
    if (store) {
      dismissCardBanner(refusalBannerStore(store), cardId, entryKey)
    } else if (!unmounted.current) {
      setBannerState((prev) => ({
        ...prev,
        entries: prev.entries.filter((entry) => entry.key !== entryKey),
      }))
    }
  }, [store, cardId])

  const handleOutcome = useCallback((
    kind: CardBannerKind,
    act: CardNoticeActKind,
    targetId: string | null,
    message: string,
    expectedGen?: number,
  ) => {
    if (expectedGen !== undefined && expectedGen !== seatSessionGenRef.current) return
    const entryKey = makeCardBannerKey(act, targetId)
    presentedSeqsRef.current.seqs.delete(entryKey)
    presentedSeqsRef.current.unmountedRefusals.delete(entryKey)
    if (store) {
      recordCardBanner(refusalBannerStore(store), cardId, { kind, act, targetId, text: message })
    }
    markActed()
    markCaseRoomActed()
    markHoldsActed()
  }, [store, cardId, markActed, markCaseRoomActed, markHoldsActed])

  const handleRefresh = useCallback(() => {
    if (store) {
      for (const ref of presentedSeqsRef.current.unmountedRefusals.values()) {
        clearPresentedRefusal(store, ref)
      }
      clearCardBanners(refusalBannerStore(store), cardId)
    } else if (!unmounted.current) {
      setBannerState({ cardId, seatHandle: seatHandle || '', entries: [] })
    }
    presentedSeqsRef.current.seqs.clear()
    presentedSeqsRef.current.unmountedRefusals.clear()
    markActed()
  }, [store, cardId, seatHandle, markActed])

  const activeBanners = useMemo<CardBannerEntry[]>(
    () => (
      seatHandle !== null && bannerState.cardId === cardId && bannerState.seatHandle === seatHandle
        ? bannerState.entries
        : []
    ),
    [seatHandle, bannerState, cardId],
  )

  const settled = seatHandle !== null && snapshot !== null
    && snapshot.cardId === cardId && snapshot.seatHandle === seatHandle
    && snapshot.openEpoch === openEpoch && snapshot.acted === acted
    && snapshot.caseRoomActed === caseRoomActed && snapshot.holdsActed === holdsActed
  const current = settled ? snapshot : null

  useLayoutEffect(() => {
    if (!seatHandle || !open || current === null) return
    const approvedIds = current.notices.kind === 'ok'
      ? new Set(selectApprovedNotices(current.notices.data).map((n) => n.notice_id))
      : null
    const editableIds = current.notices.kind === 'ok'
      ? new Set(selectEditableNotices(current.notices.data).map((n) => n.notice_id))
      : null
    const storageKey = cardBannersStorageKey(cardId)
    const nextSeqs = new Map<string, number>()
    const nextUnmountedRefusals = new Map<string, PresentedUnmountedRefusal>()
    for (const entry of activeBanners) {
      nextSeqs.set(entry.key, entry.seq)
      if (entry.kind === 'refused' && entry.targetId !== null) {
        const isUnmounted =
          approvedIds === null || editableIds === null
          || (entry.act === 'withdraw' && !approvedIds.has(entry.targetId))
          || (entry.act === 'instruction' && !editableIds.has(entry.targetId))
        if (isUnmounted) {
          const actionUrl = noticeActionUrl(entry.act, entry.targetId)
          if (actionUrl) {
            nextUnmountedRefusals.set(entry.key, { seq: entry.seq, url: actionUrl, text: entry.text })
          }
        }
      }
    }
    presentedSeqsRef.current = { storageKey, seqs: nextSeqs, unmountedRefusals: nextUnmountedRefusals }
  }, [seatHandle, cardId, open, current, activeBanners])

  const renderBannerList = (entries: CardBannerEntry[], kind: CardBannerKind) =>
    entries.map((b) => (
      kind === 'refused'
        ? <p key={b.key} className="escrefused" role="status">{b.text}</p>
        : <p key={b.key} className="esccalm" role="status" aria-live="polite">{b.text}</p>
    ))

  const renderBody = () => {
    if (!seat || !seatHandle) {
      return (
        <div className="card esccard">
          <p className="unsigned">
            Asking is free; acting signs your name. Sign in to act on this card.
          </p>
        </div>
      )
    }

    const refusedBanners = activeBanners.filter((b) => b.kind === 'refused')
    const confirmedBanners = activeBanners.filter((b) => b.kind === 'confirmed')
    const statusBanners = (
      <>
        {renderBannerList(refusedBanners, 'refused')}
        {renderBannerList(confirmedBanners, 'confirmed')}
      </>
    )

    if (current === null) return activeBanners.length === 0 ? null : statusBanners
    if (current.notices.kind !== 'ok') {
      return (
        <>
          {statusBanners}
          <p className="escrefused" role="status">{current.notices.message}</p>
          {current.notices.kind === 'failed' && (
            <div className="actrow">
              <button type="button" className="quiet" onClick={handleRefresh}>Refresh</button>
            </div>
          )}
        </>
      )
    }

    const notices = current.notices.data
    const approvedNotices = selectApprovedNotices(notices)
    const editableNotices = selectEditableNotices(notices)
    const unmountedWithdrawRefusals = refusedBanners.filter(
      (b) => b.act === 'withdraw' && (b.targetId === null || !approvedNotices.some((n) => n.notice_id === b.targetId)),
    )
    const unmountedInstRefusals = refusedBanners.filter(
      (b) => b.act === 'instruction' && (b.targetId === null || !editableNotices.some((n) => n.notice_id === b.targetId)),
    )

    return (
      <>
        <div className="actrow">
          <p className="exportnote">{DRAFT_MARK}</p>
          <button type="button" className="quiet" onClick={handleRefresh}>Refresh</button>
        </div>
        {renderBannerList(confirmedBanners, 'confirmed')}

        <section className="card esccard" aria-label="Withdraw approved notice">
          <div className="escwhat">Withdraw approved notice</div>
          {renderBannerList(unmountedWithdrawRefusals, 'refused')}
          {approvedNotices.length === 0 ? (
            <p className="esccalm">No approved notices on this card to withdraw.</p>
          ) : (
            approvedNotices.map((n) => (
              <WithdrawNoticeAct
                key={`${seatSessionGen}:${n.notice_id}`} notice={n} seat={seat}
                seatSessionGenRef={seatSessionGenRef}
                compatDeadlinesRef={compatSuppressUntilRef}
                onOutcome={handleOutcome} onDismissBanner={handleDismissBanner}
              />
            ))
          )}
        </section>

        <section className="card esccard" aria-label="Draft instruction line">
          <div className="escwhat">Draft instruction line</div>
          {renderBannerList(unmountedInstRefusals, 'refused')}
          {editableNotices.length === 0 ? (
            <p className="esccalm">No draft or pending-approval notices on this card.</p>
          ) : (
            editableNotices.map((n) => (
              <DraftInstructionAct
                key={`${seatSessionGen}:${n.notice_id}`} notice={n} seat={seat}
                seatSessionGenRef={seatSessionGenRef}
                compatDeadlinesRef={compatSuppressUntilRef}
                onOutcome={handleOutcome} onDismissBanner={handleDismissBanner}
              />
            ))
          )}
        </section>
      </>
    )
  }

  return collapsed ? (
    <section className="holds" aria-label="Card and notice actions">
      <details
        className="card esccard"
        open={open}
        onToggle={(ev) => {
          const nextOpen = ev.currentTarget.open
          if (nextOpen === openRef.current) return
          openRef.current = nextOpen
          if (!nextOpen) dismissPresentedBanners()
          setSnapshot(null)
          setOpen(nextOpen)
          if (nextOpen) setOpenEpoch((n) => n + 1)
        }}
      >
        <summary>Card and notice actions</summary>
        {open && renderBody()}
      </details>
    </section>
  ) : (
    <section className="holds" aria-label="Card and notice actions">
      {renderBody()}
    </section>
  )
}

export function CardNoticeActions(props: CardNoticeActionsProps) {
  const seatHandle = props.seat ? props.seat.handle : null
  const outerDrafts = useContext(Drafts)
  const fallbackDrafts = useSeatMemory(outerDrafts ? null : seatHandle)
  const effectiveDrafts = outerDrafts || fallbackDrafts
  return (
    <Drafts.Provider value={effectiveDrafts}>
      <CardNoticeActionsInner {...props} />
    </Drafts.Provider>
  )
}
