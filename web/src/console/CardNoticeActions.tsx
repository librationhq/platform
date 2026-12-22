import {
  useCallback, useContext, useEffect, useId, useLayoutEffect, useMemo, useRef,
  useState,
} from 'react'

import {
  type CardBannerEntry,
  type CardBannerKind,
  type CardBannerStore,
  type CardNoticeActKind,
  REOPENABLE_CARD_STATES,
  cardBannersStorageKey,
  clearCardBanners,
  dismissCardBanner,
  isPlainObject,
  isTzAwareIso,
  isUuid,
  makeCardBannerKey,
  parseCardBase,
  parseCardLedgerWire,
  parseCardNoticesWire,
  readCardBanners,
  recordCardBanner,
  selectApprovedNotices,
  selectCorrectionEntries,
  selectEditableNotices,
} from './cardNoticeBanner'
import type { CardNotice } from './CaseRoom'
import type { LedgerEntry } from './Ledger'
import { hasVisibleCharacter } from './reason'
import {
  type DraftStore, authEpochOf, Drafts, tagAuthError, useAct, useActed,
  useConsoleRead, useDraft, useInFlight, useRefusal, useSeatMemory,
} from './session'
import { visibleOrFallback } from './visibleText'

// Wave J (issue 3747) — Quiet Cockpit CaseRoom / Notice Action Controls (5 controls)
// per Founder Ruling B2 + Standing F5 (`DRAFT, not locked` operator labels).
//
// Sibling surface mounted below `<CaseRoom>` inside `<SessionRead>` when a
// card is open:
//   1. Withdraw approved notice      POST /api/console/notices/{notice_id}/withdraw
//   2. Draft instruction line        POST /api/console/notices/{notice_id}/instruction
//   3. Record correction             POST /api/console/cards/{card_id}/corrections
//   4. Open confession notice        POST /api/console/cards/{card_id}/confessions
//   5. Reopen terminal card          POST /api/console/cards/{card_id}/reopen
//
// Routine operator labels only under Standing F5, carrying the single
// `DRAFT, not locked` mark. Every committing act uses the house 900ms
// `HoldToSign` ceremony (ink ring with `data-safety-motion` + accessible
// Enter/click Confirm/Cancel step), `useDraft` wired to `useAct`, `useInFlight`
// single-flight disarming, `useRefusal` with DON'T 6 visible-glyph fallback,
// and strict server payloads with no client-supplied actor fields.

export const HOLD_MS = 900

const COMPAT_CLICK_MS = 450
const ABORTED_HOLD_CLICK_MS = 250
const SHIFT_TOLERANCE_PX = 4
const TOUCH_DRAG_FUZZ_PX = 12
const DRAFT_MARK = 'DRAFT, not locked'

type BoxRect = {
  left: number
  top: number
  right: number
  bottom: number
  width: number
  height: number
}

function readBoxRect(el: HTMLElement | null): BoxRect | null {
  if (!el || typeof el.getBoundingClientRect !== 'function') return null
  const r = el.getBoundingClientRect()
  if (
    !Number.isFinite(r.left)
    || !Number.isFinite(r.top)
    || !Number.isFinite(r.right)
    || !Number.isFinite(r.bottom)
    || !Number.isFinite(r.width)
    || !Number.isFinite(r.height)
  ) {
    return null
  }
  if (r.width === 0 && r.height === 0 && r.left === 0 && r.top === 0) {
    return null
  }
  return {
    left: r.left,
    top: r.top,
    right: r.right,
    bottom: r.bottom,
    width: r.width,
    height: r.height,
  }
}

function rectShifted(a: BoxRect | null, b: BoxRect | null): boolean {
  if (!a || !b) return false
  return (
    Math.abs(a.left - b.left) > SHIFT_TOLERANCE_PX
    || Math.abs(a.top - b.top) > SHIFT_TOLERANCE_PX
    || Math.abs(a.right - b.right) > SHIFT_TOLERANCE_PX
    || Math.abs(a.bottom - b.bottom) > SHIFT_TOLERANCE_PX
    || Math.abs(a.width - b.width) > SHIFT_TOLERANCE_PX
    || Math.abs(a.height - b.height) > SHIFT_TOLERANCE_PX
  )
}

function isPointInsideRect(rect: BoxRect | null, x: number, y: number, pad = 0): boolean {
  if (!rect) return true
  return (
    x >= rect.left - pad
    && x <= rect.right + pad
    && y >= rect.top - pad
    && y <= rect.bottom + pad
  )
}
// Local pure validators for RecordCorrectionAct only: `test_reason_visible.py`'s
// single-file AST arming analyzer restricts reason-collecting components to its
// built-in `SAFE_IMPORT_MODULES` allowlist (`./reason`, `./session`, `./visibleText`,
// `./lexicon`), so these three pure helpers stay local here while all non-reason
// surfaces and the panel root consume `./cardNoticeBanner` directly.
const CORRECTION_MAX_HARMED_RECIPIENTS = 500
const CORRECTION_UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i
const CORRECTION_MEMBER_REF_RE = /^[!-~]{1,64}$/

function parseCorrectionHarmedRefs(raw: string): {
  refs: string[]
  invalid: string[]
  blankOnlyPunctuation: boolean
  tooMany: boolean
} {
  const parts = raw
    .split(/[\s,]+/)
    .map((part) => part.trim())
    .filter((part) => part.length > 0)
  const invalid = parts.filter((part) => !CORRECTION_MEMBER_REF_RE.test(part))
  const blankOnlyPunctuation = hasVisibleCharacter(raw) && parts.length === 0
  const tooMany = parts.length > CORRECTION_MAX_HARMED_RECIPIENTS
  return { refs: parts, invalid, blankOnlyPunctuation, tooMany }
}

export type Seat = {
  handle: string
  display_name?: string
}

type ReadOutcome<T> =
  | { kind: 'ok'; data: T }
  | { kind: 'forbidden'; message: string }
  | { kind: 'not_found'; message: string }
  | { kind: 'failed'; message: string }

type CardActionSnapshot = {
  cardId: string
  seatHandle: string
  openEpoch: number
  acted: number
  caseRoomActed: number
  holdsActed: number
  notices: ReadOutcome<CardNotice[]>
  ledger: ReadOutcome<LedgerEntry[]>
  cardBase: string | null
}

function refusalBannerStore(store: DraftStore): CardBannerStore {
  return {
    get: (key) => store.refusal(key) || '',
    set: (key, value) => {
      store.setRefusal(key, value ? value : null)
    },
  }
}

function handoffKey(cardId: string): string {
  return `cna:conf-handoff:${cardId}`
}

type HoldNamed = { act: string; name: string }

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`

function signerName(seat: Seat): string {
  return seat.display_name || seat.handle
}

function isSecondaryPointer(ev: {
  isPrimary?: boolean
  isTrusted?: boolean
  pointerType?: string
  pointerId?: number
  nativeEvent?: { isTrusted?: boolean }
}): boolean {
  const trusted = ev.isTrusted === true || ev.nativeEvent?.isTrusted === true
  const isUntypedSyntheticPointer = !trusted && !ev.pointerType
  return ev.isPrimary === false && !isUntypedSyntheticPointer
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
      const next = new Error(
        visibleOrFallback((err as Error)?.message, `${fallback} (${r.status})`),
      )
      tagAuthError(next, r)
      throw next
    }
  }
  const body: unknown = await r.json().catch(() => null)
  return isPlainObject(body) ? body : null
}

function HoldToSign({
  ready,
  sending,
  seatHandle,
  draftKey,
  label,
  small,
  weight,
  named,
  onCommit,
}: {
  ready: boolean
  sending: boolean
  seatHandle?: string | null
  draftKey?: string
  label: string
  small: string
  weight: string
  named?: HoldNamed
  onCommit: () => Promise<boolean>
}) {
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
  const suppressClickUntil = useRef<number>(0)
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

  const clearPostCommitPointer = useCallback(() => {
    if (detachPostCommitPointer.current !== null) {
      detachPostCommitPointer.current()
      detachPostCommitPointer.current = null
    }
    pointerHeldCommitted.current = false
    committedPointerId.current = null
  }, [])

  const clearClickSuppression = useCallback(() => {
    suppressClickUntil.current = 0
    clearPostCommitPointer()
  }, [clearPostCommitPointer])

  const armClickSuppression = useCallback(() => {
    suppressClickUntil.current = Date.now() + COMPAT_CLICK_MS
  }, [])

  const finishPostCommitPointer = useCallback((ev?: {
    type?: string
    pointerId?: number
    button?: number
    isPrimary?: boolean
    isTrusted?: boolean
    pointerType?: string
    target?: EventTarget | null
    nativeEvent?: { isTrusted?: boolean }
  }) => {
    if (!pointerHeldCommitted.current) return
    if (ev) {
      if (isSecondaryPointer(ev)) return
      if (ev.type !== 'pointercancel' && typeof ev.button === 'number' && ev.button > 0) return
      const pid = typeof ev.pointerId === 'number' ? ev.pointerId : undefined
      if (
        committedPointerId.current !== null
        && pid !== undefined
        && pid !== committedPointerId.current
      ) {
        return
      }
    }
    clearPostCommitPointer()
    if (ev?.type === 'pointercancel') {
      suppressClickUntil.current = 0
      return
    }
    const btn = control.current
    if (!btn || btn.disabled || sendingRef.current || inFlight.current) {
      suppressClickUntil.current = 0
      return
    }
    if (ev?.target instanceof Node && !btn.contains(ev.target)) {
      suppressClickUntil.current = 0
      return
    }
    armClickSuppression()
  }, [clearPostCommitPointer, armClickSuppression])

  const watchPostCommitPointer = useCallback((pointerId: number | null) => {
    clearPostCommitPointer()
    pointerHeldCommitted.current = true
    committedPointerId.current = pointerId
    const onWindowRelease = (ev: PointerEvent) => {
      finishPostCommitPointer(ev)
    }
    const onTouchCancel = () => {
      clearClickSuppression()
    }
    const onHide = () => {
      clearClickSuppression()
    }
    const onVisibility = () => {
      if (document.hidden || document.visibilityState === 'hidden') {
        onHide()
      }
    }
    window.addEventListener('pointerup', onWindowRelease, { capture: true })
    window.addEventListener('pointercancel', onWindowRelease, { capture: true })
    window.addEventListener('touchcancel', onTouchCancel, { capture: true })
    window.addEventListener('blur', onHide)
    window.addEventListener('pagehide', onHide)
    document.addEventListener('visibilitychange', onVisibility)
    detachPostCommitPointer.current = () => {
      window.removeEventListener('pointerup', onWindowRelease, { capture: true })
      window.removeEventListener('pointercancel', onWindowRelease, { capture: true })
      window.removeEventListener('touchcancel', onTouchCancel, { capture: true })
      window.removeEventListener('blur', onHide)
      window.removeEventListener('pagehide', onHide)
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
    if (detachHoldGuards.current !== null) {
      detachHoldGuards.current()
      detachHoldGuards.current = null
    }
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
      if (watchRelease) {
        watchPostCommitPointer(wasPointerHolding ? pointerId : committedId)
      }
      armClickSuppression()
    }
  }, [clearPostCommitPointer, stop, watchPostCommitPointer, armClickSuppression])

  const checkPointerDrag = useCallback((ev: {
    pointerId?: number
    pointerType?: string
    clientX: number
    clientY: number
    isPrimary?: boolean
    isTrusted?: boolean
    nativeEvent?: { isTrusted?: boolean }
  }) => {
    if (timer.current === null || holdSource.current !== 'pointer') return
    if (isSecondaryPointer(ev)) return
    const pid = typeof ev.pointerId === 'number' ? ev.pointerId : undefined
    if (
      activePointerId.current !== null
      && pid !== undefined
      && pid !== activePointerId.current
    ) {
      return
    }
    const currentRect = readBoxRect(control.current)
    if (rectShifted(startRect.current, currentRect)) {
      abortHold(true)
      return
    }
    if (
      startRect.current !== null
      && Number.isFinite(ev.clientX)
      && Number.isFinite(ev.clientY)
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
    const onScrollOrResize = () => {
      abortHold(true)
    }
    const checkLayoutShift = () => {
      if (timer.current !== null && rectShifted(startRect.current, readBoxRect(control.current))) {
        abortHold(true)
      }
    }
    const onWindowPointerMove = (ev: PointerEvent) => {
      checkPointerDrag(ev)
    }
    const onWindowPointerUp = (ev: PointerEvent) => {
      if (timer.current === null || holdSource.current !== 'pointer') return
      if (isSecondaryPointer(ev)) return
      if (typeof ev.button === 'number' && ev.button > 0) return
      const pid = typeof ev.pointerId === 'number' ? ev.pointerId : undefined
      if (
        activePointerId.current !== null
        && pid !== undefined
        && pid !== activePointerId.current
      ) {
        return
      }
      const elapsed = holdStartedAt.current > 0 ? Date.now() - holdStartedAt.current : 0
      stop()
      if (
        elapsed >= ABORTED_HOLD_CLICK_MS
        && control.current
        && (!ev.target || !(ev.target instanceof Node) || control.current.contains(ev.target))
      ) {
        armClickSuppression()
      }
    }
    const onWindowPointerCancel = (ev: PointerEvent) => {
      if (timer.current === null || holdSource.current !== 'pointer') return
      if (isSecondaryPointer(ev)) return
      const pid = typeof ev.pointerId === 'number' ? ev.pointerId : undefined
      if (
        activePointerId.current !== null
        && pid !== undefined
        && pid !== activePointerId.current
      ) {
        return
      }
      stop()
      clearClickSuppression()
    }
    const onWindowTouchCancel = () => {
      if (timer.current !== null && holdSource.current === 'pointer') {
        stop()
        clearClickSuppression()
      }
    }
    const onPopState = () => {
      abortHold(true)
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onHide = () => {
      stop()
      clearClickSuppression()
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onVisibility = () => {
      if (document.hidden || document.visibilityState === 'hidden') {
        onHide()
      }
    }
    let ro: ResizeObserver | null = null
    if (typeof ResizeObserver !== 'undefined' && control.current) {
      try {
        ro = new ResizeObserver(checkLayoutShift)
        ro.observe(control.current)
      } catch {
        ro = null
      }
    }
    let po: PerformanceObserver | null = null
    if (typeof PerformanceObserver !== 'undefined') {
      try {
        po = new PerformanceObserver(checkLayoutShift)
        po.observe({ type: 'layout-shift', buffered: false } as PerformanceObserverInit)
      } catch {
        po = null
      }
    }
    window.addEventListener('scroll', onScrollOrResize, { capture: true, passive: true })
    window.addEventListener('resize', onScrollOrResize, { passive: true })
    window.addEventListener('pointermove', onWindowPointerMove, { capture: true, passive: true })
    window.addEventListener('pointerup', onWindowPointerUp, { capture: true })
    window.addEventListener('pointercancel', onWindowPointerCancel, { capture: true })
    window.addEventListener('touchcancel', onWindowTouchCancel, { capture: true })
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
      clearClickSuppression()
      clearStepInteracting()
    }
  }, [stop, clearClickSuppression, clearStepInteracting])
  useEffect(() => {
    if (!confirming) return
    const dismissOnLeave = () => {
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onVisibility = () => {
      if (document.hidden || document.visibilityState === 'hidden') {
        dismissOnLeave()
      }
    }
    const onOutsidePointerDown = (ev: PointerEvent) => {
      if (isSecondaryPointer(ev)) return
      if (typeof ev.button === 'number' && ev.button > 0) return
      if (!confirmingRef.current || inFlight.current || sendingRef.current) return
      if (ev.target instanceof Node && stepRef.current && !stepRef.current.contains(ev.target)) {
        close(false)
      }
    }
    const onStepPointerEnd = (ev: PointerEvent) => {
      if (!stepPointerActiveRef.current) return
      if (isSecondaryPointer(ev)) return
      if (ev.type !== 'pointercancel' && typeof ev.button === 'number' && ev.button > 0) return
      const pid = typeof ev.pointerId === 'number' ? ev.pointerId : undefined
      if (
        stepActivePointerIdRef.current !== null
        && pid !== undefined
        && pid !== stepActivePointerIdRef.current
      ) {
        return
      }
      stepPointerActiveRef.current = false
      stepActivePointerIdRef.current = null
      if (ev.type === 'pointercancel') {
        clearStepInteracting()
      } else {
        markStepInteracting()
      }
    }
    const onOutsideFocusIn = (ev: FocusEvent) => {
      if (!confirmingRef.current || inFlight.current || sendingRef.current) return
      if (ev.target instanceof Node && stepRef.current && !stepRef.current.contains(ev.target)) {
        close(false)
      }
    }
    const onWindowKeyDown = (ev: KeyboardEvent) => {
      if (ev.key === 'Escape' && confirmingRef.current && !inFlight.current && !sendingRef.current) {
        ev.preventDefault()
        close(true)
      }
    }
    window.addEventListener('pointerdown', onOutsidePointerDown, { capture: true })
    window.addEventListener('pointerup', onStepPointerEnd, { capture: true })
    window.addEventListener('pointercancel', onStepPointerEnd, { capture: true })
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
      document.removeEventListener('focusin', onOutsideFocusIn)
      window.removeEventListener('keydown', onWindowKeyDown)
      window.removeEventListener('blur', dismissOnLeave)
      window.removeEventListener('popstate', dismissOnLeave)
      window.removeEventListener('pagehide', dismissOnLeave)
      document.removeEventListener('visibilitychange', onVisibility)
    }
  }, [confirming, close, clearStepInteracting, markStepInteracting])
  useEffect(() => {
    if (!ready) {
      if (
        (timer.current !== null && holdSource.current === 'pointer')
        || pointerHeldCommitted.current
      ) {
        abortHold(true)
      } else {
        stop()
        if (!inFlight.current && !sendingRef.current) {
          clearClickSuppression()
        }
      }
      if (!inFlight.current && !sendingRef.current) {
        clearStepInteracting()
        confirmingRef.current = false
        setConfirming(false)
      }
    }
  }, [ready, abortHold, stop, clearClickSuppression, clearStepInteracting])
  useEffect(() => {
    if (busy) stop()
  }, [busy, stop])
  useLayoutEffect(() => {
    if (lastDraft.current !== draftKey) {
      lastDraft.current = draftKey
      if (
        (timer.current !== null && holdSource.current === 'pointer')
        || pointerHeldCommitted.current
      ) {
        abortHold(true)
      } else {
        stop()
        if (!inFlight.current && !sendingRef.current) {
          clearClickSuppression()
        }
      }
      if (!inFlight.current && !sendingRef.current) {
        clearStepInteracting()
        confirmingRef.current = false
        setConfirming(false)
      }
    }
  }, [draftKey, abortHold, stop, clearClickSuppression, clearStepInteracting])
  useLayoutEffect(() => {
    if (lastSeatHandleRef.current !== seatHandle) {
      lastSeatHandleRef.current = seatHandle
      stop()
      clearClickSuppression()
      clearStepInteracting()
      confirmingRef.current = false
      returnFocus.current = false
      setConfirming(false)
    }
  }, [seatHandle, stop, clearClickSuppression, clearStepInteracting])
  useEffect(() => {
    if (confirming) stepRef.current?.focus()
  }, [confirming])
  useEffect(() => {
    if (!busy && !ready) returnFocus.current = false
  }, [busy, ready])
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
      !mountedRef.current
      || !readyRef.current
      || inFlight.current
      || sendingRef.current
      || startedDraft !== draftKeyRef.current
      || document.hidden
      || document.visibilityState === 'hidden'
    ) {
      return
    }
    if (rectShifted(initialRect, readBoxRect(control.current))) {
      if (source === 'pointer') {
        watchPostCommitPointer(pointerId)
        armClickSuppression()
      }
      return
    }
    if (source === 'pointer') {
      watchPostCommitPointer(pointerId)
      armClickSuppression()
    }
    void send()
  }

  function start(source: 'pointer' | 'key', pointerId: number | null) {
    if (
      !mountedRef.current
      || !readyRef.current
      || inFlight.current
      || sendingRef.current
      || timer.current !== null
    ) {
      return
    }
    if (document.hidden || document.visibilityState === 'hidden') return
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
    if (
      !mountedRef.current
      || !ready
      || confirming
      || inFlight.current
      || busy
      || document.hidden
      || document.visibilityState === 'hidden'
    ) {
      return
    }
    openedDraftKeyRef.current = draftKeyRef.current
    confirmingRef.current = true
    setConfirming(true)
  }

  async function confirm() {
    clearStepInteracting()
    if (
      !mountedRef.current
      || !readyRef.current
      || !confirmingRef.current
      || inFlight.current
      || sendingRef.current
      || document.hidden
      || document.visibilityState === 'hidden'
    ) {
      return
    }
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
          const stillHere = !at || at === document.body
            || stepRef.current?.contains(at) === true
          close(stillHere)
        }
      }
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
          if (isSecondaryPointer(ev)) return
          if (typeof ev.button === 'number' && ev.button > 0) return
          if (ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return
          start('pointer', typeof ev.pointerId === 'number' ? ev.pointerId : null)
        }}
        onPointerMove={(ev) => {
          checkPointerDrag(ev)
        }}
        onPointerUp={(ev) => {
          if (isSecondaryPointer(ev)) return
          if (typeof ev.button === 'number' && ev.button > 0) return
          const pid = typeof ev.pointerId === 'number' ? ev.pointerId : undefined
          if (
            holdSource.current === 'pointer'
            && activePointerId.current !== null
            && pid !== undefined
            && pid !== activePointerId.current
          ) {
            return
          }
          const elapsed = holdStartedAt.current > 0 ? Date.now() - holdStartedAt.current : 0
          const wasPointerHold = timer.current !== null && holdSource.current === 'pointer'
          if (holdSource.current === 'pointer') {
            stop()
          }
          if (wasPointerHold && elapsed >= ABORTED_HOLD_CLICK_MS) {
            armClickSuppression()
          }
          finishPostCommitPointer(ev)
        }}
        onPointerLeave={(ev) => {
          if (isSecondaryPointer(ev)) return
          if (holdSource.current === 'key') return
          const pid = typeof ev.pointerId === 'number' ? ev.pointerId : undefined
          if (
            holdSource.current === 'pointer'
            && activePointerId.current !== null
            && pid !== undefined
            && pid !== activePointerId.current
          ) {
            return
          }
          if (
            pointerHeldCommitted.current
            && committedPointerId.current !== null
            && pid !== undefined
            && pid !== committedPointerId.current
          ) {
            return
          }
          abortHold(true)
        }}
        onPointerCancel={(ev) => {
          if (holdSource.current === 'key') return
          if (isSecondaryPointer(ev)) return
          const pid = typeof ev.pointerId === 'number' ? ev.pointerId : undefined
          if (
            holdSource.current === 'pointer'
            && activePointerId.current !== null
            && pid !== undefined
            && pid !== activePointerId.current
          ) {
            return
          }
          if (
            pointerHeldCommitted.current
            && committedPointerId.current !== null
            && pid !== undefined
            && pid !== committedPointerId.current
          ) {
            return
          }
          if (holdSource.current === 'pointer' || pointerHeldCommitted.current) {
            stop()
            clearClickSuppression()
          }
        }}
        onTouchMove={(ev) => {
          if (timer.current === null || holdSource.current !== 'pointer') return
          const currentRect = readBoxRect(control.current)
          if (rectShifted(startRect.current, currentRect)) {
            abortHold(true)
            return
          }
          const touch = ev.touches && ev.touches.length > 0
            ? ev.touches[0]
            : ev.changedTouches && ev.changedTouches.length > 0
              ? ev.changedTouches[0]
              : null
          if (
            touch
            && startRect.current !== null
            && Number.isFinite(touch.clientX)
            && Number.isFinite(touch.clientY)
            && (touch.clientX !== 0 || touch.clientY !== 0)
          ) {
            if (
              !isPointInsideRect(
                currentRect || startRect.current,
                touch.clientX,
                touch.clientY,
                TOUCH_DRAG_FUZZ_PX,
              )
            ) {
              abortHold(true)
            }
          }
        }}
        onTouchCancel={() => {
          if (holdSource.current === 'key') return
          if (holdSource.current === 'pointer' || pointerHeldCommitted.current) {
            stop()
            clearClickSuppression()
          }
        }}
        onContextMenu={() => { abortHold(true) }}
        onClick={(ev) => {
          if (ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return
          if (pointerHeldCommitted.current || Date.now() < suppressClickUntil.current) {
            clearClickSuppression()
            return
          }
          clearClickSuppression()
          openStep()
        }}
        onKeyDown={(ev) => {
          if (
            ev.key === 'Enter'
            && !ev.ctrlKey && !ev.altKey && !ev.metaKey && !ev.shiftKey
          ) {
            ev.preventDefault()
            clearClickSuppression()
            if (!ev.repeat) openStep()
          }
          if (
            ev.key === ' '
            && !ev.ctrlKey && !ev.altKey && !ev.metaKey && !ev.shiftKey
          ) {
            ev.preventDefault()
            if (!ev.repeat) start('key', null)
          }
        }}
        onKeyUp={(ev) => {
          if (ev.key === ' ' || ev.code === 'Space' || ev.key === 'Spacebar') {
            ev.preventDefault()
            if (holdSource.current === 'key') stop()
          }
        }}
        onBlur={() => {
          if (timer.current !== null) {
            abortHold(true)
          }
        }}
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
            if (isSecondaryPointer(ev)) return
            if (typeof ev.button === 'number' && ev.button > 0) return
            if (stepPointerActiveRef.current) return
            stepPointerActiveRef.current = true
            stepActivePointerIdRef.current = typeof ev.pointerId === 'number' ? ev.pointerId : null
            markStepInteracting()
          }}
          onMouseDown={(ev) => {
            if (typeof ev.button === 'number' && ev.button > 0) return
            markStepInteracting()
          }}
          onKeyDown={(ev) => {
            if (ev.key === 'Escape') {
              ev.preventDefault()
              if (!inFlight.current && !sendingRef.current) close(true)
            }
          }}
          onBlur={(ev) => {
            const next = ev.relatedTarget as Node | null
            if (!next) {
              if (
                inFlight.current
                || sendingRef.current
                || stepInteracting.current
                || stepPointerActiveRef.current
              ) {
                return
              }
              close(false)
              return
            }
            if (!stepRef.current?.contains(next) && !inFlight.current && !sendingRef.current) {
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
            onClick={(ev) => {
              if (ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return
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
              if (!inFlight.current && !sendingRef.current) close(true)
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
  notice,
  seat,
  onActed,
  onStale,
  onDismissBanner,
}: {
  notice: CardNotice
  seat: Seat
  onActed: (act: CardNoticeActKind, targetId: string | null, message: string) => void
  onStale: (act: CardNoticeActKind, targetId: string | null, message: string) => void
  onDismissBanner: (act: CardNoticeActKind, targetId?: string | null) => void
}) {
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
    let accepted = false
    await once(async () => {
      setRefused(null)
      onDismissBanner('withdraw', notice.notice_id)
      let status = 0
      try {
        await postAction({
          url,
          payload: { reason },
          fallback: 'the withdrawal was refused',
          answer,
          onStatus: (s) => { status = s },
        })
        accepted = true
        onActed('withdraw', notice.notice_id, `Notice withdrawn (${notice.notice_id}) by ${signerName(seat)}.`)
      } catch (err) {
        const msg = visibleOrFallback((err as Error)?.message, 'the withdrawal was refused')
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if ((status === 404 || status === 409) && authEpoch === undefined) {
          onStale('withdraw', notice.notice_id, msg)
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
            onDismissBanner('withdraw', notice.notice_id)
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
          onCommit={commit}
        />
        {refused && (
          <p className="refused" role="status">{refused}</p>
        )}
      </div>
    </article>
  )
}

// ── Control 2: Draft instruction line ───────────────────────────────────────

function NoticeInstructionAct({
  notice,
  seat,
  onActed,
  onStale,
  onDismissBanner,
}: {
  notice: CardNotice
  seat: Seat
  onActed: (act: CardNoticeActKind, targetId: string | null, message: string) => void
  onStale: (act: CardNoticeActKind, targetId: string | null, message: string) => void
  onDismissBanner: (act: CardNoticeActKind, targetId?: string | null) => void
}) {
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

  async function saveLine(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onDismissBanner('instruction', notice.notice_id)
      let status = 0
      try {
        const res = await postAction({
          url,
          payload: { line },
          fallback: 'the instruction update was refused',
          answer,
          onStatus: (s) => { status = s },
        })
        accepted = true
        const typedBy = res && typeof res.typed_by === 'string' ? res.typed_by : signerName(seat)
        onActed('instruction', notice.notice_id, `Instruction line saved for ${notice.notice_id} by ${typedBy}.`)
      } catch (err) {
        const msg = visibleOrFallback((err as Error)?.message, 'the instruction update was refused')
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if ((status === 404 || status === 409) && authEpoch === undefined) {
          onStale('instruction', notice.notice_id, msg)
        }
      }
    })
    return accepted
  }

  async function clearLine(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onDismissBanner('instruction', notice.notice_id)
      let status = 0
      try {
        const res = await postAction({
          url,
          payload: { line: null },
          fallback: 'clearing the instruction was refused',
          answer,
          onStatus: (s) => { status = s },
        })
        accepted = true
        const typedBy = res && typeof res.typed_by === 'string' ? res.typed_by : signerName(seat)
        onActed('instruction', notice.notice_id, `Instruction line cleared for ${notice.notice_id} by ${typedBy}.`)
      } catch (err) {
        const msg = visibleOrFallback((err as Error)?.message, 'clearing the instruction was refused')
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if ((status === 404 || status === 409) && authEpoch === undefined) {
          onStale('instruction', notice.notice_id, msg)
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
            onDismissBanner('instruction', notice.notice_id)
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
          onCommit={saveLine}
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
          onCommit={clearLine}
        />
        {refused && (
          <p className="refused" role="status">{refused}</p>
        )}
      </div>
    </article>
  )
}

// ── Control 3: Record correction ────────────────────────────────────────────

function RecordCorrectionAct({
  cardId,
  notices,
  entries,
  ledgerError,
  ledgerNotFound,
  noticesError,
  seat,
  onRefresh,
  onActed,
  onStale,
  onCorrectionEventId,
  onDismissBanner,
}: {
  cardId: string
  notices: CardNotice[]
  entries: LedgerEntry[]
  ledgerError: string | null
  ledgerNotFound: boolean
  noticesError: string | null
  seat: Seat
  onRefresh: () => void
  onActed: (act: CardNoticeActKind, targetId: string | null, message: string) => void
  onStale: (act: CardNoticeActKind, targetId: string | null, message: string) => void
  onCorrectionEventId: (eventId: string) => void
  onDismissBanner: (act: CardNoticeActKind, targetId?: string | null) => void
}) {
  const url = `/api/console/cards/${encodeURIComponent(cardId)}/corrections`
  const [correctsEventId, setCorrectsEventId] = useDraft(`cna:corr-event:${cardId}`)
  const [correctsNoticeId, setCorrectsNoticeId] = useDraft(`cna:corr-notice:${cardId}`)
  const [harmedRaw, setHarmedRaw] = useDraft(`cna:corr-harmed:${cardId}`)
  const [reason, setReason] = useDraft(`cna:corr-reason:${cardId}`)
  const answer = useAct(setReason, setCorrectsEventId, setCorrectsNoticeId, setHarmedRaw)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)

  const trimmedEventId = correctsEventId.trim()
  const trimmedNoticeId = correctsNoticeId.trim()
  const validEventId = CORRECTION_UUID_RE.test(trimmedEventId)
  const validNoticeId = trimmedNoticeId.length === 0 || CORRECTION_UUID_RE.test(trimmedNoticeId)
  const parsedHarmed = parseCorrectionHarmedRefs(harmedRaw)
  const validHarmed = parsedHarmed.invalid.length === 0
    && !parsedHarmed.blankOnlyPunctuation
    && !parsedHarmed.tooMany
  const ready = hasVisibleCharacter(reason) && validEventId && validNoticeId && validHarmed && !sending

  const selectEventId = `cna-corr-event-select-${cardId}`
  const inputEventId = `cna-corr-event-input-${cardId}`
  const eventHintId = `cna-corr-event-hint-${cardId}`
  const selectNoticeId = `cna-corr-notice-select-${cardId}`
  const noticeHintId = `cna-corr-notice-hint-${cardId}`
  const inputHarmedId = `cna-corr-harmed-${cardId}`
  const harmedHintId = `cna-corr-harmed-hint-${cardId}`
  const inputReasonId = `cna-corr-reason-${cardId}`
  const eventInvalid = trimmedEventId.length > 0 && !validEventId
  const noticeInvalid = trimmedNoticeId.length > 0 && !validNoticeId
  const harmedInvalid = !validHarmed
  const selectedLedgerMatch = entries.some((e) => e.event_id === trimmedEventId) ? trimmedEventId : ''
  const hasUnlistedNotice = trimmedNoticeId.length > 0
    && !notices.some((n) => n.notice_id === trimmedNoticeId)
  const harmedHintText = parsedHarmed.blankOnlyPunctuation
    ? 'Enter at least one harmed recipient member ref, or clear the field if no recipients were harmed.'
    : parsedHarmed.tooMany
      ? `At most ${CORRECTION_MAX_HARMED_RECIPIENTS} harmed recipient refs may be listed on one correction.`
      : 'Each harmed recipient ref must be 1–64 printable ASCII characters with no spaces.'

  async function commit(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onDismissBanner('correction')
      let status = 0
      try {
        const res = await postAction({
          url,
          payload: {
            reason,
            corrects_event_id: trimmedEventId,
            corrects_notice_id: trimmedNoticeId.length > 0 ? trimmedNoticeId : null,
            harmed_recipients: parsedHarmed.refs,
          },
          fallback: 'the correction was refused',
          answer,
          onStatus: (s) => { status = s },
        })
        accepted = true
        const issuedBy = res && typeof res.issued_by === 'string' ? res.issued_by : signerName(seat)
        const harmFlag = res && res.harm_correction === true
        const returnedEventId = res && typeof res.event_id === 'string'
          && hasVisibleCharacter(res.event_id)
          ? res.event_id
          : null
        if (returnedEventId) {
          if (harmFlag) onCorrectionEventId(returnedEventId)
          onActed(
            'correction',
            null,
            `Correction recorded (${returnedEventId}) by ${issuedBy}${harmFlag ? ' — prefilled for confession below' : ''}.`,
          )
        } else {
          onActed(
            'correction',
            null,
            `Correction staged by ${issuedBy}${harmFlag ? ' (harm correction — confession opens once folded into the ledger)' : ''}.`,
          )
        }
      } catch (err) {
        const msg = visibleOrFallback((err as Error)?.message, 'the correction was refused')
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if ((status === 404 || status === 409) && authEpoch === undefined) {
          onStale('correction', null, msg)
        }
      }
    })
    return accepted
  }

  return (
    <div className="escact">
      {ledgerError !== null && (
        <>
          <p className="escrefused" role="status">{ledgerError}</p>
          <div className="actrow">
            <button type="button" className="quiet" onClick={onRefresh}>
              Refresh
            </button>
          </div>
        </>
      )}
      {ledgerError === null && ledgerNotFound && (
        <p className="escmeta">
          Sealed ledger events could not be listed here; enter the corrected event UUID directly.
        </p>
      )}
      {entries.length > 0 && (
        <>
          <label className="reasonlabel" htmlFor={selectEventId}>
            Select sealed event from card ledger
          </label>
          <select
            id={selectEventId}
            className="reasonin"
            value={selectedLedgerMatch}
            disabled={sending}
            onChange={(ev) => {
              setRefused(null)
              onDismissBanner('correction')
              if (ev.target.value) setCorrectsEventId(ev.target.value)
            }}
          >
            <option value="">Choose a sealed event…</option>
            {entries.map((entry) => (
              <option key={entry.event_id} value={entry.event_id}>
                {`#${entry.seq} · ${entry.literal} · ${entry.event_id}`}
              </option>
            ))}
          </select>
        </>
      )}
      <label className="reasonlabel" htmlFor={inputEventId}>
        Corrected event ID (UUID)
      </label>
      <input
        id={inputEventId}
        className="reasonin"
        value={correctsEventId}
        disabled={sending}
        aria-invalid={eventInvalid || undefined}
        aria-describedby={eventInvalid ? eventHintId : undefined}
        onChange={(ev) => {
          setRefused(null)
          onDismissBanner('correction')
          setCorrectsEventId(ev.target.value)
        }}
      />
      {eventInvalid && (
        <p className="sehint" id={eventHintId}>Enter a valid UUID for the event being corrected.</p>
      )}

      {noticesError !== null && (
        <>
          <p className="escrefused" role="status">{noticesError}</p>
          <div className="actrow">
            <button type="button" className="quiet" onClick={onRefresh}>
              Refresh
            </button>
          </div>
        </>
      )}
      <label className="reasonlabel" htmlFor={selectNoticeId}>
        Corrected notice (optional)
      </label>
      <select
        id={selectNoticeId}
        className="reasonin"
        value={trimmedNoticeId}
        disabled={sending}
        aria-invalid={noticeInvalid || undefined}
        aria-describedby={noticeInvalid ? noticeHintId : undefined}
        onChange={(ev) => {
          setRefused(null)
          onDismissBanner('correction')
          setCorrectsNoticeId(ev.target.value)
        }}
      >
        <option value="">None (no specific notice)</option>
        {hasUnlistedNotice && (
          <option value={trimmedNoticeId}>
            {`${trimmedNoticeId} · not in current notices list`}
          </option>
        )}
        {notices.map((n) => (
          <option key={n.notice_id} value={n.notice_id}>
            {`${n.notice_id} · ${n.state}`}
          </option>
        ))}
      </select>
      {noticeInvalid && (
        <p className="sehint" id={noticeHintId}>
          Select a valid notice UUID or choose None.
        </p>
      )}

      <label className="reasonlabel" htmlFor={inputHarmedId}>
        Harmed recipient refs (optional, up to 500 comma- or space-separated member refs)
      </label>
      <input
        id={inputHarmedId}
        className="reasonin"
        value={harmedRaw}
        disabled={sending}
        aria-invalid={harmedInvalid || undefined}
        aria-describedby={harmedInvalid ? harmedHintId : undefined}
        onChange={(ev) => {
          setRefused(null)
          onDismissBanner('correction')
          setHarmedRaw(ev.target.value)
        }}
      />
      {harmedInvalid && (
        <p className="sehint" id={harmedHintId}>
          {harmedHintText}
        </p>
      )}

      <label className="reasonlabel" htmlFor={inputReasonId}>
        Why the record is being corrected
      </label>
      <input
        id={inputReasonId}
        className="reasonin"
        value={reason}
        disabled={sending}
        onChange={(ev) => {
          setRefused(null)
          onDismissBanner('correction')
          setReason(ev.target.value)
        }}
      />

      <HoldToSign
        ready={ready}
        sending={sending}
        seatHandle={seat.handle}
        draftKey={`${cardId}\u0000${correctsEventId}\u0000${correctsNoticeId}\u0000${harmedRaw}\u0000${reason}`}
        label="Hold to record correction"
        small={`issued by ${signerName(seat)} · reason required · append-only`}
        weight="Appends a correction event pointing to the sealed event without rewriting prior records."
        onCommit={commit}
      />
      {refused && (
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

// ── Control 4: Open confession notice ───────────────────────────────────────

function OpenConfessionAct({
  cardId,
  correctionEntries,
  ledgerError,
  handoffEventId,
  seat,
  onRefresh,
  onHandoffConsumed,
  onActed,
  onStale,
  onDismissBanner,
}: {
  cardId: string
  correctionEntries: LedgerEntry[]
  ledgerError: string | null
  handoffEventId: string | null
  seat: Seat
  onRefresh: () => void
  onHandoffConsumed: (consumedEventId: string) => void
  onActed: (submittedEventId: string, message: string) => void
  onStale: (act: CardNoticeActKind, targetId: string | null, message: string) => void
  onDismissBanner: (
    act: CardNoticeActKind,
    targetId?: string | null,
    onlyKind?: CardBannerKind,
  ) => void
}) {
  const url = `/api/console/cards/${encodeURIComponent(cardId)}/confessions`
  const [correctionEventId, setCorrectionEventId] = useDraft(`cna:conf-event:${cardId}`)
  const [expiry, setExpiry] = useDraft(`cna:conf-expiry:${cardId}`)
  const answer = useAct(setCorrectionEventId, setExpiry)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)

  useEffect(() => {
    if (handoffEventId && !sending) {
      setCorrectionEventId(handoffEventId)
      onHandoffConsumed(handoffEventId)
    }
  }, [handoffEventId, sending, setCorrectionEventId, onHandoffConsumed])

  const trimmedEventId = correctionEventId.trim()
  const trimmedExpiry = expiry.trim()
  const validEventId = isUuid(trimmedEventId)
  const validExpiry = isTzAwareIso(trimmedExpiry)
  const ready = validEventId && validExpiry && !sending

  const selectId = `cna-conf-select-${cardId}`
  const eventInputId = `cna-conf-event-${cardId}`
  const eventHintId = `cna-conf-event-hint-${cardId}`
  const expiryInputId = `cna-conf-expiry-${cardId}`
  const expiryHintId = `cna-conf-expiry-hint-${cardId}`
  const eventInvalid = trimmedEventId.length > 0 && !validEventId
  const expiryInvalid = trimmedExpiry.length > 0 && !validExpiry
  const selectedMatch = correctionEntries.some((e) => e.event_id === trimmedEventId)
    ? trimmedEventId
    : ''

  async function commit(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onDismissBanner('confession')
      let status = 0
      try {
        const res = await postAction({
          url,
          payload: {
            correction_event_id: trimmedEventId,
            expiry: trimmedExpiry,
          },
          fallback: 'authorizing the confession was refused',
          answer,
          onStatus: (s) => { status = s },
        })
        accepted = true
        const noticeId = res && typeof res.notice_id === 'string' ? res.notice_id : 'approved'
        const approvedBy = res && typeof res.approved_by === 'string' ? res.approved_by : signerName(seat)
        const authorizedBy = res && typeof res.authorized_by === 'string'
          ? res.authorized_by
          : signerName(seat)
        onActed(
          trimmedEventId,
          `Confession notice opened (${noticeId}) — approved by ${approvedBy}, authorized by ${authorizedBy}.`,
        )
      } catch (err) {
        const msg = visibleOrFallback(
          (err as Error)?.message,
          'authorizing the confession was refused',
        )
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if ((status === 404 || status === 409) && authEpoch === undefined) {
          onStale('confession', null, msg)
        }
      }
    })
    return accepted
  }

  return (
    <div className="escact">
      {ledgerError !== null && (
        <>
          <p className="escrefused" role="status">{ledgerError}</p>
          <div className="actrow">
            <button type="button" className="quiet" onClick={onRefresh}>
              Refresh
            </button>
          </div>
        </>
      )}
      {correctionEntries.length > 0 && (
        <>
          <label className="reasonlabel" htmlFor={selectId}>
            Select folded correction event
          </label>
          <select
            id={selectId}
            className="reasonin"
            value={selectedMatch}
            disabled={sending}
            onChange={(ev) => {
              setRefused(null)
              onDismissBanner('confession')
              if (ev.target.value) setCorrectionEventId(ev.target.value)
            }}
          >
            <option value="">Choose a folded correction…</option>
            {correctionEntries.map((entry) => (
              <option key={entry.event_id} value={entry.event_id}>
                {`#${entry.seq} · ${entry.event_id}`}
              </option>
            ))}
          </select>
        </>
      )}

      <label className="reasonlabel" htmlFor={eventInputId}>
        Correction event ID (folded UUID)
      </label>
      <input
        id={eventInputId}
        className="reasonin"
        value={correctionEventId}
        disabled={sending}
        aria-invalid={eventInvalid || undefined}
        aria-describedby={eventInvalid ? eventHintId : undefined}
        onChange={(ev) => {
          setRefused(null)
          onDismissBanner('confession')
          setCorrectionEventId(ev.target.value)
        }}
      />
      {eventInvalid && (
        <p className="sehint" id={eventHintId}>Enter a valid UUID for the folded correction event.</p>
      )}

      <label className="reasonlabel" htmlFor={expiryInputId}>
        Confession expiry (ISO-8601 with timezone offset, e.g. 2026-12-22T18:00:00Z)
      </label>
      <input
        id={expiryInputId}
        className="reasonin"
        value={expiry}
        disabled={sending}
        aria-invalid={expiryInvalid || undefined}
        aria-describedby={expiryInvalid ? expiryHintId : undefined}
        onChange={(ev) => {
          setRefused(null)
          onDismissBanner('confession')
          setExpiry(ev.target.value)
        }}
      />
      {expiryInvalid && (
        <p className="sehint" id={expiryHintId}>
          Confession expiry must be a valid calendar ISO-8601 timestamp with an explicit timezone offset (Z or ±HH:MM).
        </p>
      )}

      <HoldToSign
        ready={ready}
        sending={sending}
        seatHandle={seat.handle}
        draftKey={`${cardId}\u0000${correctionEventId}\u0000${expiry}`}
        label="Hold to authorize confession"
        small={`authorized by ${signerName(seat)} · uses sealed correction reason`}
        weight="Authorizes the confession notice for the harmed set named in the folded correction event."
        onCommit={commit}
      />
      {refused && (
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

// ── Control 5: Reopen terminal card ─────────────────────────────────────────

function ReopenCardAct({
  cardId,
  cardBase,
  seat,
  onActed,
  onStale,
  onDismissBanner,
}: {
  cardId: string
  cardBase: string | null
  seat: Seat
  onActed: (act: CardNoticeActKind, targetId: string | null, message: string) => void
  onStale: (act: CardNoticeActKind, targetId: string | null, message: string) => void
  onDismissBanner: (act: CardNoticeActKind, targetId?: string | null) => void
}) {
  const url = `/api/console/cards/${encodeURIComponent(cardId)}/reopen`
  const [reason, setReason] = useDraft(`cna:reopen:${cardId}`)
  const answer = useAct(setReason)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const ready = hasVisibleCharacter(reason) && !sending

  const inputId = `cna-reopen-reason-${cardId}`

  async function commit(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      setRefused(null)
      onDismissBanner('reopen')
      let status = 0
      try {
        const res = await postAction({
          url,
          payload: { reason },
          fallback: 'reopening the card was refused',
          answer,
          onStatus: (s) => { status = s },
        })
        accepted = true
        const prior = res && typeof res.prior_terminal === 'string'
          ? res.prior_terminal
          : cardBase || 'terminal'
        const reopenedBy = res && typeof res.reopened_by === 'string'
          ? res.reopened_by
          : signerName(seat)
        onActed('reopen', null, `Card reopened for correction from ${prior} by ${reopenedBy}.`)
      } catch (err) {
        const msg = visibleOrFallback((err as Error)?.message, 'reopening the card was refused')
        const authEpoch = authEpochOf(err)
        setRefused(msg, authEpoch)
        if ((status === 404 || status === 409) && authEpoch === undefined) {
          onStale('reopen', null, msg)
        }
      }
    })
    return accepted
  }

  return (
    <div className="escact">
      <p className="escmeta">
        {cardBase !== null
          ? `Card state: ${cardBase} (eligible to reopen for correction).`
          : 'Card terminal state was not read from preflight; the server enforces terminal-state eligibility.'}
      </p>
      <label className="reasonlabel" htmlFor={inputId}>
        Why this closed card must be reopened
      </label>
      <input
        id={inputId}
        className="reasonin"
        value={reason}
        disabled={sending}
        onChange={(ev) => {
          setRefused(null)
          onDismissBanner('reopen')
          setReason(ev.target.value)
        }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        seatHandle={seat.handle}
        draftKey={`${cardId}\u0000${reason}`}
        label="Hold to reopen card"
        small={`reopened by ${signerName(seat)} · reason required · sealed`}
        weight="Moves a terminal card to reopened_for_correction so a confession can ride its frozen audience."
        onCommit={commit}
      />
      {refused && (
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

// ── Panel root ──────────────────────────────────────────────────────────────

type CardNoticeActionsProps = {
  cardId: string
  seat?: Seat | null
  collapsed?: boolean
}

function CardNoticeActionsInner({
  cardId,
  seat = null,
  collapsed = false,
}: CardNoticeActionsProps) {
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
  const seatHandle = seat ? seat.handle : null
  const store = useContext(Drafts)
  const [handoffState, setHandoffState] = useState<{
    cardId: string
    seatHandle: string
    eventId: string | null
  }>(() => ({
    cardId,
    seatHandle: seatHandle || '',
    eventId: store && seatHandle ? store.refusal(handoffKey(cardId)) : null,
  }))
  const [bannerState, setBannerState] = useState<{
    cardId: string
    seatHandle: string
    entries: CardBannerEntry[]
  }>(() => ({
    cardId,
    seatHandle: seatHandle || '',
    entries: store && seatHandle ? readCardBanners(refusalBannerStore(store), cardId) : [],
  }))
  const presentedSeqsRef = useRef<{
    storageKey: string
    seqs: Map<string, number>
  }>({ storageKey: cardBannersStorageKey(cardId), seqs: new Map() })
  const activeContextRef = useRef({ cardId, seatHandle })
  activeContextRef.current = { cardId, seatHandle }

  useEffect(() => {
    unmounted.current = false
    return () => {
      unmounted.current = true
      reqSeq.current += 1
    }
  }, [])

  // Hydrate unseen status/stale banners that settled while unmounted across
  // issue 941 route transitions, and on unmount (or card/seat change) clear
  // only banner keys whose stored seq still matches what was presented on a
  // healthy settled read (never wiping a newly arrived concurrent settlement).
  useEffect(() => {
    const storageKey = cardBannersStorageKey(cardId)
    presentedSeqsRef.current = { storageKey, seqs: new Map() }
    if (!store || !seatHandle) {
      setBannerState({ cardId, seatHandle: seatHandle || '', entries: [] })
      setHandoffState({ cardId, seatHandle: seatHandle || '', eventId: null })
      return
    }
    const bannerStore = refusalBannerStore(store)
    const hKey = handoffKey(cardId)
    const follow = () => {
      setBannerState({
        cardId,
        seatHandle,
        entries: readCardBanners(bannerStore, cardId),
      })
      const nextHandoff = store.refusal(hKey)
      setHandoffState((prev) => (
        prev.cardId === cardId && prev.seatHandle === seatHandle && prev.eventId === nextHandoff
          ? prev
          : { cardId, seatHandle, eventId: nextHandoff }
      ))
    }
    follow()
    const unsub = store.subscribe(follow)
    return () => {
      unsub()
      const presented = presentedSeqsRef.current
      presentedSeqsRef.current = { storageKey: '', seqs: new Map() }
      if (presented.storageKey !== storageKey || presented.seqs.size === 0) return
      const currentEntries = readCardBanners(bannerStore, cardId)
      for (const entry of currentEntries) {
        if (presented.seqs.get(entry.key) === entry.seq) {
          dismissCardBanner(bannerStore, cardId, entry.key)
        }
      }
    }
  }, [store, cardId, seatHandle])

  useEffect(() => {
    setSnapshot(null)
  }, [cardId, seatHandle])

  useEffect(() => {
    if (!open || !seatHandle) return
    const seq = ++reqSeq.current
    const encoded = encodeURIComponent(cardId)

    async function readNotices(): Promise<ReadOutcome<CardNotice[]>> {
      try {
        const r = await read(`/api/console/cards/${encoded}/notices`)
        if (r.ok) {
          const body: unknown = await r.json().catch(() => null)
          const parsed = parseCardNoticesWire(body)
          if (parsed) {
            return { kind: 'ok', data: parsed.notices }
          }
          return { kind: 'failed', message: 'Card notices response was incomplete.' }
        }
        const message = await readErrorSentence(r, 'the notices read was refused')
        if (r.status === 403) return { kind: 'forbidden', message }
        if (r.status === 404) return { kind: 'not_found', message }
        return { kind: 'failed', message }
      } catch {
        return { kind: 'failed', message: 'Card notices could not be loaded.' }
      }
    }

    async function readLedger(): Promise<ReadOutcome<LedgerEntry[]>> {
      try {
        const r = await read(`/api/console/cards/${encoded}/ledger`)
        if (r.ok) {
          const body: unknown = await r.json().catch(() => null)
          const parsed = parseCardLedgerWire(body)
          if (parsed) {
            return { kind: 'ok', data: parsed.entries }
          }
          return { kind: 'failed', message: 'Card ledger response was incomplete.' }
        }
        const message = await readErrorSentence(r, 'the ledger read was refused')
        if (r.status === 403) return { kind: 'forbidden', message }
        if (r.status === 404) return { kind: 'not_found', message }
        return { kind: 'failed', message }
      } catch {
        return { kind: 'failed', message: 'Card ledger could not be loaded.' }
      }
    }

    async function readCardBase(): Promise<string | null> {
      try {
        const r = await read(`/api/console/cards/${encoded}/late-disposition`)
        if (!r.ok) return null
        const body: unknown = await r.json().catch(() => null)
        return parseCardBase(body)
      } catch {
        return null
      }
    }

    void Promise.all([readNotices(), readLedger(), readCardBase()]).then(
      ([notices, ledger, cardBase]) => {
        if (unmounted.current || seq !== reqSeq.current) return
        setSnapshot({
          cardId,
          seatHandle,
          openEpoch,
          acted,
          caseRoomActed,
          holdsActed,
          notices,
          ledger,
          cardBase,
        })
      },
    )

    return () => {
      if (reqSeq.current === seq) reqSeq.current += 1
    }
  }, [open, openEpoch, cardId, seatHandle, acted, caseRoomActed, holdsActed, read])

  const handleDismissBanner = useCallback((
    act: CardNoticeActKind,
    targetId?: string | null,
    onlyKind?: CardBannerKind,
  ) => {
    const entryKey = makeCardBannerKey(act, targetId)
    if (store) {
      const bannerStore = refusalBannerStore(store)
      if (onlyKind !== undefined) {
        const existing = readCardBanners(bannerStore, cardId).find((entry) => entry.key === entryKey)
        if (!existing || existing.kind !== onlyKind) return
      }
      presentedSeqsRef.current.seqs.delete(entryKey)
      dismissCardBanner(bannerStore, cardId, entryKey)
    } else if (!unmounted.current) {
      setBannerState((prev) => {
        if (onlyKind !== undefined) {
          const existing = prev.entries.find((entry) => entry.key === entryKey)
          if (!existing || existing.kind !== onlyKind) return prev
        }
        presentedSeqsRef.current.seqs.delete(entryKey)
        return {
          ...prev,
          entries: prev.entries.filter((entry) => entry.key !== entryKey),
        }
      })
    }
  }, [store, cardId])

  const handleActed = useCallback((
    act: CardNoticeActKind,
    targetId: string | null,
    message: string,
  ) => {
    const entryKey = makeCardBannerKey(act, targetId)
    presentedSeqsRef.current.seqs.delete(entryKey)
    if (store) {
      recordCardBanner(refusalBannerStore(store), cardId, {
        kind: 'confirmed',
        act,
        targetId,
        text: message,
      })
    }
    markActed()
    markCaseRoomActed()
    markHoldsActed()
  }, [store, cardId, markActed, markCaseRoomActed, markHoldsActed])

  const handleStale = useCallback((
    act: CardNoticeActKind,
    targetId: string | null,
    message: string,
  ) => {
    const entryKey = makeCardBannerKey(act, targetId)
    presentedSeqsRef.current.seqs.delete(entryKey)
    if (store) {
      recordCardBanner(refusalBannerStore(store), cardId, {
        kind: 'refused',
        act,
        targetId,
        text: message,
      })
    }
    markActed()
    markCaseRoomActed()
    markHoldsActed()
  }, [store, cardId, markActed, markCaseRoomActed, markHoldsActed])

  const handleConfessionActed = useCallback((
    submittedEventId: string,
    message: string,
  ) => {
    if (store) {
      const hKey = handoffKey(cardId)
      if (store.refusal(hKey) === submittedEventId) {
        store.setRefusal(hKey, null)
      }
    } else if (
      !unmounted.current
      && activeContextRef.current.cardId === cardId
      && activeContextRef.current.seatHandle === seatHandle
    ) {
      setHandoffState((prev) => (
        prev.cardId === cardId
        && prev.seatHandle === (seatHandle || '')
        && prev.eventId === submittedEventId
          ? { ...prev, eventId: null }
          : prev
      ))
    }
    handleActed('confession', null, message)
  }, [store, cardId, seatHandle, handleActed])

  const handleCorrectionEventId = useCallback((eventId: string) => {
    if (store) {
      const confUrl = `/api/console/cards/${encodeURIComponent(cardId)}/confessions`
      if (!store.sending(confUrl)) {
        store.setRefusal(confUrl, null)
        handleDismissBanner('confession', null, 'refused')
      }
      store.setRefusal(handoffKey(cardId), eventId)
    } else if (
      !unmounted.current
      && activeContextRef.current.cardId === cardId
      && activeContextRef.current.seatHandle === seatHandle
    ) {
      setHandoffState({ cardId, seatHandle: seatHandle || '', eventId })
    }
  }, [store, cardId, seatHandle, handleDismissBanner])

  const handleHandoffConsumed = useCallback((consumedEventId: string) => {
    if (store) {
      const hKey = handoffKey(cardId)
      if (store.refusal(hKey) === consumedEventId) {
        store.setRefusal(hKey, null)
      }
    } else if (!unmounted.current) {
      setHandoffState((prev) => (
        prev.cardId === cardId
        && prev.seatHandle === (seatHandle || '')
        && prev.eventId === consumedEventId
          ? { ...prev, eventId: null }
          : prev
      ))
    }
  }, [store, cardId, seatHandle])

  const handleRefresh = useCallback(() => {
    presentedSeqsRef.current.seqs.clear()
    if (store) {
      clearCardBanners(refusalBannerStore(store), cardId)
    } else if (!unmounted.current) {
      setBannerState({ cardId, seatHandle: seatHandle || '', entries: [] })
    }
    markActed()
  }, [store, cardId, seatHandle, markActed])

  const activeHandoffEventId =
    seatHandle !== null
    && handoffState.cardId === cardId
    && handoffState.seatHandle === seatHandle
      ? handoffState.eventId
      : null

  const activeBanners = useMemo<CardBannerEntry[]>(
    () => (
      seatHandle !== null
      && bannerState.cardId === cardId
      && bannerState.seatHandle === seatHandle
        ? bannerState.entries
        : []
    ),
    [seatHandle, bannerState, cardId],
  )

  const settled = seatHandle !== null
    && snapshot !== null
    && snapshot.cardId === cardId
    && snapshot.seatHandle === seatHandle
    && snapshot.openEpoch === openEpoch
    && snapshot.acted === acted
    && snapshot.caseRoomActed === caseRoomActed
    && snapshot.holdsActed === holdsActed
  const current = settled ? snapshot : null

  useEffect(() => {
    if (!seatHandle || !open || current === null) return
    const healthySettled =
      current.notices.kind !== 'forbidden'
      && current.ledger.kind !== 'forbidden'
      && !(current.notices.kind === 'not_found' && current.ledger.kind === 'not_found')
      && (current.notices.kind === 'ok' || current.ledger.kind === 'ok')
    if (!healthySettled) return
    const storageKey = cardBannersStorageKey(cardId)
    const nextSeqs = new Map<string, number>()
    for (const entry of activeBanners) {
      nextSeqs.set(entry.key, entry.seq)
    }
    presentedSeqsRef.current = { storageKey, seqs: nextSeqs }
  }, [seatHandle, cardId, open, current, activeBanners])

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
        {refusedBanners.map((b) => (
          <p key={b.key} className="escrefused" role="status">{b.text}</p>
        ))}
        {confirmedBanners.map((b) => (
          <p key={b.key} className="esccalm" role="status" aria-live="polite">{b.text}</p>
        ))}
      </>
    )

    if (current === null) {
      if (activeBanners.length === 0) return null
      return statusBanners
    }

    if (current.notices.kind === 'forbidden' || current.ledger.kind === 'forbidden') {
      const msg = current.notices.kind === 'forbidden'
        ? current.notices.message
        : current.ledger.kind === 'forbidden'
          ? current.ledger.message
          : 'This seat is not authorized to read card actions.'
      return (
        <>
          {statusBanners}
          <p className="escrefused" role="status">{msg}</p>
        </>
      )
    }

    if (current.notices.kind === 'not_found' && current.ledger.kind === 'not_found') {
      return (
        <>
          {statusBanners}
          <p className="escrefused" role="status">{current.ledger.message}</p>
        </>
      )
    }

    if (current.notices.kind !== 'ok' && current.ledger.kind !== 'ok') {
      const msg = current.notices.kind === 'failed'
        ? current.notices.message
        : current.ledger.kind === 'failed'
          ? current.ledger.message
          : 'Card actions are unavailable from this seat.'
      return (
        <>
          {statusBanners}
          <p className="escrefused" role="status">{msg}</p>
          <div className="actrow">
            <button type="button" className="quiet" onClick={handleRefresh}>
              Refresh
            </button>
          </div>
        </>
      )
    }

    const noticesFailed = current.notices.kind === 'failed' ? current.notices.message : null
    const ledgerFailed = current.ledger.kind === 'failed' ? current.ledger.message : null
    const ledgerNotFound = current.ledger.kind === 'not_found'
    const notices = current.notices.kind === 'ok' ? current.notices.data : []
    const entries = current.ledger.kind === 'ok' ? current.ledger.data : []
    const approvedNotices = selectApprovedNotices(notices)
    const editableNotices = selectEditableNotices(notices)
    const correctionEntries = selectCorrectionEntries(entries)
    const showReopenForm = current.cardBase === null || REOPENABLE_CARD_STATES.has(current.cardBase)

    const unmountedWithdrawRefusals = refusedBanners.filter(
      (b) => b.act === 'withdraw'
        && (b.targetId === null || !approvedNotices.some((n) => n.notice_id === b.targetId)),
    )
    const unmountedInstRefusals = refusedBanners.filter(
      (b) => b.act === 'instruction'
        && (b.targetId === null || !editableNotices.some((n) => n.notice_id === b.targetId)),
    )
    const unmountedReopenRefusals = !showReopenForm
      ? refusedBanners.filter((b) => b.act === 'reopen')
      : []

    return (
      <>
        <div className="actrow">
          <p className="exportnote">{DRAFT_MARK}</p>
          <button type="button" className="quiet" onClick={handleRefresh}>
            Refresh
          </button>
        </div>
        {confirmedBanners.map((b) => (
          <p key={b.key} className="esccalm" role="status" aria-live="polite">{b.text}</p>
        ))}

        <section className="card esccard" aria-label="Withdraw approved notice">
          <div className="escwhat">Withdraw approved notice</div>
          {unmountedWithdrawRefusals.map((b) => (
            <p key={b.key} className="escrefused" role="status">{b.text}</p>
          ))}
          {noticesFailed !== null ? (
            <>
              <p className="escrefused" role="status">{noticesFailed}</p>
              <div className="actrow">
                <button type="button" className="quiet" onClick={handleRefresh}>
                  Refresh
                </button>
              </div>
            </>
          ) : approvedNotices.length === 0 ? (
            <p className="esccalm">No approved notices on this card to withdraw.</p>
          ) : (
            approvedNotices.map((n) => (
              <WithdrawNoticeAct
                key={n.notice_id}
                notice={n}
                seat={seat}
                onActed={handleActed}
                onStale={handleStale}
                onDismissBanner={handleDismissBanner}
              />
            ))
          )}
        </section>

        <section className="card esccard" aria-label="Draft instruction line">
          <div className="escwhat">Draft instruction line</div>
          {unmountedInstRefusals.map((b) => (
            <p key={b.key} className="escrefused" role="status">{b.text}</p>
          ))}
          {noticesFailed !== null ? (
            <>
              <p className="escrefused" role="status">{noticesFailed}</p>
              <div className="actrow">
                <button type="button" className="quiet" onClick={handleRefresh}>
                  Refresh
                </button>
              </div>
            </>
          ) : editableNotices.length === 0 ? (
            <p className="esccalm">No draft or pending-approval notices on this card.</p>
          ) : (
            editableNotices.map((n) => (
              <NoticeInstructionAct
                key={n.notice_id}
                notice={n}
                seat={seat}
                onActed={handleActed}
                onStale={handleStale}
                onDismissBanner={handleDismissBanner}
              />
            ))
          )}
        </section>

        <section className="card esccard" aria-label="Record correction">
          <div className="escwhat">Record correction</div>
          <RecordCorrectionAct
            cardId={cardId}
            notices={notices}
            entries={entries}
            ledgerError={ledgerFailed}
            ledgerNotFound={ledgerNotFound}
            noticesError={noticesFailed}
            seat={seat}
            onRefresh={handleRefresh}
            onActed={handleActed}
            onStale={handleStale}
            onCorrectionEventId={handleCorrectionEventId}
            onDismissBanner={handleDismissBanner}
          />
        </section>

        <section className="card esccard" aria-label="Open confession notice">
          <div className="escwhat">Open confession notice</div>
          <OpenConfessionAct
            cardId={cardId}
            correctionEntries={correctionEntries}
            ledgerError={ledgerFailed}
            handoffEventId={activeHandoffEventId}
            seat={seat}
            onRefresh={handleRefresh}
            onHandoffConsumed={handleHandoffConsumed}
            onActed={handleConfessionActed}
            onStale={handleStale}
            onDismissBanner={handleDismissBanner}
          />
        </section>

        <section className="card esccard" aria-label="Reopen terminal card">
          <div className="escwhat">Reopen terminal card</div>
          {unmountedReopenRefusals.map((b) => (
            <p key={b.key} className="escrefused" role="status">{b.text}</p>
          ))}
          {showReopenForm ? (
            <ReopenCardAct
              cardId={cardId}
              cardBase={current.cardBase}
              seat={seat}
              onActed={handleActed}
              onStale={handleStale}
              onDismissBanner={handleDismissBanner}
            />
          ) : (
            <p className="esccalm">
              {`Card state is ${current.cardBase}. Reopen applies only to closed or resolved terminal cards.`}
            </p>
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
          setSnapshot(null)
          setOpen(nextOpen)
          if (nextOpen) {
            setOpenEpoch((n) => n + 1)
          }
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
