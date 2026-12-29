import { createContext, useCallback, useContext, useEffect, useId, useLayoutEffect, useRef, useState } from 'react'
import type { RefObject } from 'react'
import { isSpaceKey } from './holdToSign'
import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, Drafts, useAct, useActed, useConsoleRead, useDraft, useInFlight,
  useRefusal, type DraftStore,
} from './session'

// Issue 528: a person asked what the campus holds or did about her, and the
// shield officer or its named backup answers. This panel is theirs alone:
// for any other seat the read answers 403 and the panel renders nothing.
// Her words are shown as text (React escapes them); nothing typed here
// reaches her page, because every answer is one of four classes and a pass
// takes a reason from a closed set. The labels are routine (the hand's).
//
// Round two (the attack on the pull request): requests that share words are
// a GROUP here and nowhere else, and each request of a group is listed whole,
// with its own reference and its own controls, so the seat can answer the
// one whose number she gives. With no active backup no pass is offered.
// Every read asks through the console's read seam and every act's answer
// passes through its `useAct`, which empties the act's choice when the
// server accepts it and keeps it on any refusal (ruling 213, issue 534).
// It is an ACTING panel (each act seals a seat's answer, pass or bulk
// answer in that seat's name), so every act is the house's hold ceremony:
// pointer-hold or Space-hold, an early release committing nothing, the ink
// ring, and the accountability line naming the human.
//
// Round three (the founder's ruling on issue 961, "Two separate presses"):
// the hold gains a second route for a seat who cannot hold. Enter, or a
// click that does not end a completed hold, opens a confirm step in place:
// the accountability line and two distinct controls, Confirm and Cancel. The
// act commits only on Confirm. No timing; deliberateness is kept by two
// activations of two different controls.

type Request = { request_id: string; reference: string; created_at?: string;
  age_minutes?: number; state?: string; routed_to?: string; escalated?: boolean;
  passed_by?: string | null; pass_reason?: string | null;
  interim_class?: string | null; final_class: string | null;
  final_by?: string | null; words?: string | null; words_removed?: boolean;
  tripwire?: boolean; flood?: string | null; folded_count?: number;
  folded?: Request[] }
type Flood = { flood_id: string; reference: string; opened_at: string;
  marked: number; unanswered: number }
type Listing = { requests: Request[]; floods: Flood[]; reference_is: string;
  second_seat?: boolean }
type Act = (url: string, body: unknown, done: string,
  answer: (r: Response) => Response) => Promise<boolean>
type Seat = { handle: string; display_name?: string }

/** THE HOLD'S DURATION (§7.5): the same number as `--dur-hold-sign` and as
 *  every sibling's `HOLD_MS`; `test_console_design.py` collects every one
 *  and holds them all equal to the token. It is deliberation time, not
 *  decoration, so reduced motion does not touch it. */
export const HOLD_MS = 900

/** Bounded compatibility-click suppression, cancelled-hold drain, and
 *  confirm-step pointer settle window (issues 3671 / 563). Tracked via
 *  timestamps (`Date.now()`), never `setTimeout`, so the only timer in this
 *  file stays the drawn `HOLD_MS` deliberation clock. */
const COMPAT_CLICK_WINDOW_MS = 450
/** Pointer-hold duration past which an early release is treated as an aborted
 *  hold (arming the cancel drain) rather than a deliberate slow tap (Issue 961). */
const EARLY_RELEASE_MIN_MS = 450
/** Radius within which a repeated tap at the opening point is treated as the
 *  same contact spot across focus-scroll / touch fuzzing (Hazard 1). */
const SAME_POINT_RADIUS_PX = 24
/** Minimum deliberate pointer travel after a reflow to clear stale aim (Hazard 2). */
const REAIM_MOVE_PX = 8
/** Touch-adjustment fuzz margin applied to displaced pre-refusal and
 *  pre-resize button rects so Chromium touch fuzzing (~5-12px outside an edge)
 *  cannot cross into a sibling or Confirm button (issue 563). */
const TOUCH_FUZZ_PX = 12
/** Hard upper bound for a displaced-sibling refusal guard so an operator is
 *  never permanently locked out of acting on the sibling control. */
const DISPLACED_SIBLING_TTL_MS = 5000
/** Upper bound for retained pre-shift Cancel rects so stepped resizes can
 *  never permanently deadlock Confirm taps (R5-ATTACK-1). */
const CANCEL_RECT_TTL_MS = 3000
/** Cap on retained pre-shift Cancel rects inside the TTL window (R4-ATTACK-2). */
const MAX_PREV_CANCEL_RECTS = 8
/** Minimum pixels of a held control that must remain inside the layout and
 *  visual viewports for an active hold to stay valid (R5-ATTACK-3). */
const VIEWPORT_MIN_VISIBLE_PX = 4

type Point = { x: number; y: number }
type RectBox = { left: number; top: number; right: number; bottom: number }
type CancelRectEntry = { rect: RectBox; at: number }
type DisplacedRefusal = { actId: string; rect: RectBox | null; point: Point | null; at: number }

type PointerLike = {
  target?: EventTarget | null
  button?: number
  pointerType?: string
  pointerId?: number
  isPrimary?: boolean
  isTrusted?: boolean
  clientX?: number
  clientY?: number
}

function readEventPoint(ev: { clientX?: number; clientY?: number }): Point | null {
  if (typeof ev.clientX === 'number' && typeof ev.clientY === 'number'
      && (ev.clientX !== 0 || ev.clientY !== 0)) {
    return { x: ev.clientX, y: ev.clientY }
  }
  return null
}

function readRectBox(el: HTMLElement | null): RectBox | null {
  if (!el || typeof el.getBoundingClientRect !== 'function') return null
  const rect = el.getBoundingClientRect()
  if (rect.right > rect.left || rect.bottom > rect.top) {
    return { left: rect.left, top: rect.top, right: rect.right, bottom: rect.bottom }
  }
  return null
}

function isPointInRect(pt: Point | null, rect: RectBox | null, padPx = 0): boolean {
  if (!pt || !rect) return false
  return (rect.right > rect.left || rect.bottom > rect.top)
    && pt.x >= rect.left - padPx && pt.x <= rect.right + padPx
    && pt.y >= rect.top - padPx && pt.y <= rect.bottom + padPx
}

function sameRect(a: RectBox | null, b: RectBox | null): boolean {
  if (!a || !b) return false
  return Math.abs(a.left - b.left) <= 0.5
    && Math.abs(a.top - b.top) <= 0.5
    && Math.abs(a.right - b.right) <= 0.5
    && Math.abs(a.bottom - b.bottom) <= 0.5
}

function rectsOverlap(a: RectBox | null, b: RectBox | null, padPx = 0): boolean {
  if (!a || !b) return false
  return a.left <= b.right + padPx && a.right >= b.left - padPx
    && a.top <= b.bottom + padPx && a.bottom >= b.top - padPx
}

function isPointerWithinControl(el: HTMLElement | null, ev: PointerLike): boolean {
  const rect = readRectBox(el)
  const pt = readEventPoint(ev)
  if (rect !== null && pt !== null) {
    const pad = ev.pointerType === 'touch' ? TOUCH_FUZZ_PX : 0
    return isPointInRect(pt, rect, pad)
  }
  return true
}

function isRectInViewport(rect: RectBox): boolean {
  if (typeof window === 'undefined') return true
  const layoutW = window.innerWidth || document.documentElement?.clientWidth || 0
  const layoutH = window.innerHeight || document.documentElement?.clientHeight || 0
  const vv = window.visualViewport
  const vvLeft = vv && typeof vv.offsetLeft === 'number' ? vv.offsetLeft : 0
  const vvTop = vv && typeof vv.offsetTop === 'number' ? vv.offsetTop : 0
  const vvW = vv && typeof vv.width === 'number' && vv.width > 0 ? vv.width : 0
  const vvH = vv && typeof vv.height === 'number' && vv.height > 0 ? vv.height : 0
  const minX = vvW > 0 ? Math.max(0, vvLeft) : 0
  const minY = vvH > 0 ? Math.max(0, vvTop) : 0
  const maxX = layoutW > 0 && vvW > 0
    ? Math.min(layoutW, vvLeft + vvW)
    : (vvW > 0 ? vvLeft + vvW : layoutW)
  const maxY = layoutH > 0 && vvH > 0
    ? Math.min(layoutH, vvTop + vvH)
    : (vvH > 0 ? vvTop + vvH : layoutH)
  if (maxX <= minX || maxY <= minY) return true
  const visW = Math.min(rect.right, maxX) - Math.max(rect.left, minX)
  const visH = Math.min(rect.bottom, maxY) - Math.max(rect.top, minY)
  return visW >= VIEWPORT_MIN_VISIBLE_PX && visH >= VIEWPORT_MIN_VISIBLE_PX
}

function isInteractiveSiblingTarget(
  target: EventTarget | null,
  confirmEl: HTMLElement | null,
): boolean {
  if (!(target instanceof Element)) return false
  if (confirmEl && confirmEl.contains(target)) return false
  const interactive = target.closest(
    'button, select, input, textarea, a[href], [role="button"], [tabindex]:not([tabindex="-1"])',
  )
  if (!interactive) return false
  return !confirmEl || !confirmEl.contains(interactive)
}

function isTouchNearConfirm(el: HTMLElement | null, ev: PointerLike): boolean {
  if (ev.pointerType !== 'touch') return false
  const rect = readRectBox(el)
  const pt = readEventPoint(ev)
  return rect !== null && pt !== null && isPointInRect(pt, rect, TOUCH_FUZZ_PX)
}

function isConfirmPointerActLive(
  act: { at: number; endedAt: number | null } | null,
  now: number,
): boolean {
  if (!act) return false
  if (act.endedAt === null) return true
  return now - act.endedAt <= COMPAT_CLICK_WINDOW_MS
}

function isWithinRadius(a: Point | null, b: Point | null, radiusPx: number): boolean {
  if (!a || !b) return false
  return Math.hypot(a.x - b.x, a.y - b.y) <= radiusPx
}

function isSyntheticDefaultPointer(ev: PointerLike): boolean {
  // jsdom's bare `fireEvent.pointerDown(el)` builds a synthetic PointerEvent
  // with W3C PointerEventInit defaults (`isPrimary: false, pointerType: '',
  // pointerId: 0, isTrusted: false`). Every real browser pointer (`isTrusted`),
  // typed pointer (`touch`/`pen`/`mouse`), or identified pointer (`pointerId !== 0`)
  // returns false here and is strictly gated on `isPrimary`.
  return ev.isTrusted === false && !ev.pointerType && (!ev.pointerId || ev.pointerId === 0)
}

function isSecondaryPointer(ev: PointerLike): boolean {
  return ev.isPrimary === false && !isSyntheticDefaultPointer(ev)
}

function isNonPrimaryPointer(ev: PointerLike): boolean {
  if (typeof ev.button === 'number' && ev.button !== 0) return true
  return isSecondaryPointer(ev)
}

function matchesTrackedPointer(
  trackedId: number | null,
  ev: PointerLike,
  isCancelOrLeave: boolean,
): boolean {
  if (trackedId !== null && typeof ev.pointerId === 'number' && ev.pointerId !== trackedId) {
    return false
  }
  return isCancelOrLeave ? !isSecondaryPointer(ev) : !isNonPrimaryPointer(ev)
}

function focusControl(el: HTMLElement | null, preventScroll = false) {
  if (!el) return
  if (preventScroll) {
    try {
      el.focus({ preventScroll: true })
      return
    } catch {
      // fall back to plain focus where FocusOptions are unsupported
    }
  }
  el.focus()
}

function revealStatusBanner(el: HTMLElement | null) {
  if (!el || typeof el.scrollIntoView !== 'function') return
  const rect = typeof el.getBoundingClientRect === 'function' ? el.getBoundingClientRect() : null
  const viewHeight = typeof window !== 'undefined'
    ? (window.innerHeight || document.documentElement?.clientHeight || 0)
    : 0
  const hasBox = rect !== null
    && (rect.height > 0 || rect.width > 0 || rect.top !== 0 || rect.bottom !== 0)
  if (hasBox && viewHeight > 0 && rect.top >= 0 && rect.bottom <= viewHeight) return
  const reduced = typeof window !== 'undefined'
    && typeof window.matchMedia === 'function'
    && window.matchMedia('(prefers-reduced-motion: reduce)').matches
  el.scrollIntoView({ block: 'nearest', behavior: reduced ? 'auto' : 'smooth' })
}

/** THE SENTENCES THIS PANEL'S CEREMONY SHOWS A SEAT, declared here with
 *  the panel's other labels (routine, the builder's). The confirm step's
 *  shape is the sketch the founder was shown on issue 961; its words are a
 *  routine confirmation: "Confirm: " and the act's label without "Hold to",
 *  and "Cancel". The weight notes say what each act does, beside the hold
 *  (`aria-describedby`), as main's hold buttons carry theirs. */
const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`
const CANCEL = 'Cancel'
const WEIGHT = {
  answer: 'Records this class on her page and seals it in your name.',
  pass: 'Passes her request to the backup and seals the pass in your name. The reason stays with the request, read only by the two shield seats.',
  close: 'Ends the flood episode. Each marked request goes back to its own clock.',
  bulk: 'Gives every marked request with no answer yet, except those you passed on, the class not a record request, sealed once in your name.',
}

/** WHICH REQUEST OR FLOOD AN ACT LANDS ON, in the accessibility tree (issue
 *  1090). A seat moving by control hears its name and its description, never
 *  the request above it, so with two requests every choice, hold and confirm
 *  step read alike, and one person's request could carry another's answer.
 *  Each control is NAMED by what its row already shows as its identity
 *  (`name`: a request's reference, a flood's line), then its own label, and
 *  DESCRIBED by the request's reference line (`description`; a flood has
 *  none), then the weight-note it already named. `act` is the hold's own id;
 *  its confirm step and Confirm are named over Confirm's own text. Ids only,
 *  keyed by the request or the flood: no new words, and never her words, the
 *  tripwire line or the flood line. */
type Named = { act: string; name: string; description?: string }
const requestIds = (id: string) => ({ ref: `request-ref-${id}`, line: `request-line-${id}` })
const StatusBannerRef = createContext<RefObject<HTMLParagraphElement | null> | null>(null)

/** THE CEREMONY, SHARED BY THIS PANEL'S FOUR ACTS: the `Holds.tsx` shape,
 *  one local component so a second dialect is impossible on this surface,
 *  with the second route of issue 961 beside the hold. The hold behaves as
 *  before; Enter (never a repeated key) or a click that is not the end of a
 *  completed hold opens the confirm step, and commits nothing. Focus moves
 *  to the step itself, never onto Confirm, so a second Enter commits
 *  nothing. Cancel or Escape dismisses the step in place: it closes,
 *  commits nothing and returns focus to the hold control. Focus leaving the
 *  step any other way (Tab, Shift+Tab, a click elsewhere) closes it and
 *  commits nothing, and focus stays where she put it: nothing moves it (a
 *  change of context she did not ask for). A control that is not
 *  ready opens nothing. ONE in-flight state disarms both routes: while the
 *  act is being sent, by the hold or by Confirm, neither route sends it
 *  again. The step names what it will record (`records`, the panel's own
 *  label for the chosen class), above Confirm. */
function HoldToSign(
  {
    ready,
    sending = false,
    blocked = false,
    draftKey,
    label,
    small,
    weight,
    records,
    named,
    onActiveChange,
    onDismiss,
    siblingDismissSeq = 0,
    onRefusedAt,
    siblingRefused = null,
    onClearSiblingRefused,
    onCommit,
  }: {
    ready: boolean
    sending?: boolean
    blocked?: boolean
    draftKey?: string
    label: string
    small: string
    weight: string
    records?: string
    named: Named
    onActiveChange?: (active: boolean) => void
    onDismiss?: () => void
    siblingDismissSeq?: number
    onRefusedAt?: (info: DisplacedRefusal | null) => void
    siblingRefused?: DisplacedRefusal | null
    onClearSiblingRefused?: () => void
    onCommit: () => Promise<boolean | void> | void
  },
) {
  const weightId = useId()
  const statusBannerRef = useContext(StatusBannerRef)
  const [holding, setHolding] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [localSending, setLocalSending] = useState(false)
  const busy = sending || localSending
  const mountedRef = useRef(true)
  const holdingRef = useRef(false)
  const confirmingRef = useRef(false)
  const inFlight = useRef(false)
  const readyRef = useRef(ready)
  readyRef.current = ready
  const sendingRef = useRef(busy)
  sendingRef.current = busy
  const blockedRef = useRef(blocked)
  blockedRef.current = blocked
  const draftKeyRef = useRef(draftKey)
  draftKeyRef.current = draftKey
  const actIdRef = useRef(named.act)
  actIdRef.current = named.act
  const siblingRefusedRef = useRef(siblingRefused)
  siblingRefusedRef.current = siblingRefused
  const onActiveChangeRef = useRef(onActiveChange)
  onActiveChangeRef.current = onActiveChange
  const onDismissRef = useRef(onDismiss)
  onDismissRef.current = onDismiss
  const onRefusedAtRef = useRef(onRefusedAt)
  onRefusedAtRef.current = onRefusedAt
  const onClearSiblingRefusedRef = useRef(onClearSiblingRefused)
  onClearSiblingRefusedRef.current = onClearSiblingRefused
  const onCommitRef = useRef(onCommit)
  onCommitRef.current = onCommit
  const lastActiveRef = useRef(false)
  const lastDraft = useRef(draftKey)
  const holdDraftKeyRef = useRef<string | undefined>(undefined)
  const confirmDraftKeyRef = useRef<string | undefined>(undefined)
  const lastSiblingDismissSeq = useRef(siblingDismissSeq)
  const prevBusyRef = useRef(busy)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const holdSource = useRef<'pointer' | 'key' | null>(null)
  const holdStartedAt = useRef(0)
  const holdStartRectRef = useRef<RectBox | null>(null)
  const holdStartPointRef = useRef<Point | null>(null)
  const holdCurrentPointRef = useRef<Point | null>(null)
  const holdPointerTypeRef = useRef('')
  const activePointerId = useRef<number | null>(null)
  const blockedPointerActive = useRef(false)
  const blockedPointerId = useRef<number | null>(null)
  const absorbedDisplacedActiveRef = useRef(false)
  const absorbedDisplacedPointerIdRef = useRef<number | null>(null)
  const completedPointerPendingRelease = useRef(false)
  const suppressSingleClickUntil = useRef(0)
  const cancelDrainUntil = useRef(0)
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const confirmBtnRef = useRef<HTMLButtonElement | null>(null)
  const cancelBtnRef = useRef<HTMLButtonElement | null>(null)
  const returnFocus = useRef(false)
  const lastModalityWasKeyboardRef = useRef(false)
  const lastHoldPointerPointRef = useRef<Point | null>(null)
  const lastPointerPointRef = useRef<Point | null>(null)
  const openTapPointRef = useRef<Point | null>(null)
  const confirmReadyAtRef = useRef(0)
  const cancelLastRectRef = useRef<RectBox | null>(null)
  const confirmLastRectRef = useRef<RectBox | null>(null)
  const cancelPrevRectsRef = useRef<CancelRectEntry[]>([])
  const lastShiftBurstAtRef = useRef<number | null>(null)
  const burstHadResizeRef = useRef(false)
  const burstHadScrollRef = useRef(false)
  const reflowArmedAtRef = useRef(0)
  const reflowHadCancelRectsRef = useRef(false)
  const reflowStaleAimRef = useRef(false)
  const reflowAimPointRef = useRef<Point | null>(null)
  const reflowAimFromPreResizeRef = useRef(false)
  const lastBlockedPointRef = useRef<Point | null>(null)
  const confirmPointerDownInProgressRef = useRef(false)
  const confirmPointerActRef = useRef<{
    at: number
    endedAt: number | null
    point: Point | null
    blocked: boolean
    pointerId: number | null
  } | null>(null)
  const noteConfirmPointerDownRef = useRef<(
    ev: PointerLike & { preventDefault: () => void },
    fromMouse: boolean,
  ) => void>(() => {})

  const clearReflowStaleAim = useCallback((refreshRects = true) => {
    reflowStaleAimRef.current = false
    reflowAimPointRef.current = null
    reflowAimFromPreResizeRef.current = false
    lastBlockedPointRef.current = null
    cancelPrevRectsRef.current = []
    lastShiftBurstAtRef.current = null
    burstHadResizeRef.current = false
    burstHadScrollRef.current = false
    reflowArmedAtRef.current = 0
    reflowHadCancelRectsRef.current = false
    if (refreshRects) {
      cancelLastRectRef.current = readRectBox(cancelBtnRef.current)
      confirmLastRectRef.current = readRectBox(confirmBtnRef.current)
    }
  }, [])

  const pruneExpiredCancelRects = useCallback((now: number, refreshRects = true) => {
    if (cancelPrevRectsRef.current.length > 0) {
      cancelPrevRectsRef.current = cancelPrevRectsRef.current.filter(
        (entry) => now - entry.at <= CANCEL_RECT_TTL_MS,
      )
    }
    if (!reflowStaleAimRef.current) return
    if (reflowHadCancelRectsRef.current) {
      if (cancelPrevRectsRef.current.length === 0) {
        clearReflowStaleAim(refreshRects)
      }
    } else if (reflowArmedAtRef.current > 0
        && now - reflowArmedAtRef.current > CANCEL_RECT_TTL_MS) {
      clearReflowStaleAim(refreshRects)
    }
  }, [clearReflowStaleAim])

  const resetConfirmGuards = useCallback(() => {
    confirmDraftKeyRef.current = undefined
    openTapPointRef.current = null
    confirmReadyAtRef.current = 0
    cancelLastRectRef.current = null
    confirmLastRectRef.current = null
    clearReflowStaleAim(false)
    confirmPointerDownInProgressRef.current = false
    confirmPointerActRef.current = null
  }, [clearReflowStaleAim])

  const emitActive = useCallback((next: boolean) => {
    if (lastActiveRef.current === next) return
    lastActiveRef.current = next
    onActiveChangeRef.current?.(next)
  }, [])

  const clearTimer = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    holdSource.current = null
    holdStartedAt.current = 0
    holdDraftKeyRef.current = undefined
    holdStartRectRef.current = null
    holdStartPointRef.current = null
    holdCurrentPointRef.current = null
    holdPointerTypeRef.current = ''
    lastHoldPointerPointRef.current = null
    activePointerId.current = null
    holdingRef.current = false
    if (mountedRef.current) setHolding(false)
  }, [])

  const stop = useCallback(() => {
    clearTimer()
    emitActive(confirmingRef.current || inFlight.current)
  }, [clearTimer, emitActive])

  const cancelHold = useCallback((forceDrain = false, keepPendingOnInFlight = false) => {
    const wasHolding = timer.current !== null
    const savedPointerId = activePointerId.current
    clearTimer()
    if (wasHolding || forceDrain) {
      completedPointerPendingRelease.current = false
      suppressSingleClickUntil.current = 0
      cancelDrainUntil.current = Date.now() + COMPAT_CLICK_WINDOW_MS
    } else if (completedPointerPendingRelease.current) {
      if (keepPendingOnInFlight && (inFlight.current || sendingRef.current)) {
        activePointerId.current = savedPointerId
      } else {
        completedPointerPendingRelease.current = false
        suppressSingleClickUntil.current = 0
      }
    }
    emitActive(confirmingRef.current || inFlight.current)
  }, [clearTimer, emitActive])

  /** `dismissed`: Cancel or Escape, which return focus to the hold
   *  control; focus that left the step stays where she put it. */
  const close = useCallback((dismissed: boolean) => {
    confirmingRef.current = false
    resetConfirmGuards()
    if (mountedRef.current) setConfirming(false)
    emitActive(holdingRef.current || inFlight.current)
    if (dismissed) {
      onDismissRef.current?.()
      if (control.current && !control.current.disabled && readyRef.current && !sendingRef.current) {
        returnFocus.current = false
        focusControl(control.current)
      } else {
        returnFocus.current = true
      }
    } else {
      returnFocus.current = false
    }
  }, [emitActive, resetConfirmGuards])

  const handleActivePointerHoldEnd = useCallback((ev: PointerLike, isCancel: boolean): boolean => {
    if (timer.current === null || holdSource.current !== 'pointer') return false
    if (!matchesTrackedPointer(activePointerId.current, ev, isCancel)) return false
    const inNode = ev.target instanceof Node && control.current?.contains(ev.target) === true
    const onButton = inNode && isPointerWithinControl(control.current, ev)
    const elapsed = Date.now() - holdStartedAt.current
    const savedDownPoint = lastHoldPointerPointRef.current
    clearTimer()
    if (isCancel || !onButton || elapsed >= EARLY_RELEASE_MIN_MS) {
      lastHoldPointerPointRef.current = null
      completedPointerPendingRelease.current = false
      suppressSingleClickUntil.current = 0
      cancelDrainUntil.current = Date.now() + COMPAT_CLICK_WINDOW_MS
    } else {
      lastHoldPointerPointRef.current = readEventPoint(ev) || savedDownPoint
    }
    emitActive(confirmingRef.current || inFlight.current)
    return true
  }, [clearTimer, emitActive])

  const handleCompletedPointerEnd = useCallback((ev: PointerLike, isCancel: boolean) => {
    if (!completedPointerPendingRelease.current) return
    if (!matchesTrackedPointer(activePointerId.current, ev, isCancel)) return
    completedPointerPendingRelease.current = false
    activePointerId.current = null
    const disabledNow = !readyRef.current || inFlight.current || sendingRef.current
      || control.current?.disabled === true
    if (disabledNow || isCancel) {
      // Order A: pointer released while disabled (no browser compat click follows)
      // or cancelled — clear suppression immediately so the next tap works on first try.
      suppressSingleClickUntil.current = 0
      return
    }
    // Order B: refusal/response re-enabled the control before release. Suppress
    // ONLY this completing contact's immediate follow-up compat click (<= 450ms).
    if (ev.target instanceof Node && control.current?.contains(ev.target)) {
      suppressSingleClickUntil.current = Date.now() + COMPAT_CLICK_WINDOW_MS
    } else {
      suppressSingleClickUntil.current = 0
    }
  }, [])

  const handleBlockedPointerEnd = useCallback((ev: PointerLike, isCancel: boolean) => {
    if (!blockedPointerActive.current) return
    if (!matchesTrackedPointer(blockedPointerId.current, ev, isCancel)) return
    blockedPointerActive.current = false
    blockedPointerId.current = null
    if (isCancel) {
      // Cancelled touch emits no compat click: clear the blocked-pointer drain.
      cancelDrainUntil.current = 0
    } else {
      // Keep the drain armed across real touch order
      // pointerdown -> pointerup -> blur -> click so a trailing compat click
      // cannot open this control after blur unblocks it; an explicit sibling
      // Cancel/Escape clears this drain via `siblingDismissSeq`, and a fresh
      // pointerdown on the enabled button clears it immediately in `start()`.
      cancelDrainUntil.current = Date.now() + COMPAT_CLICK_WINDOW_MS
    }
  }, [])

  useLayoutEffect(() => {
    if (lastSiblingDismissSeq.current === siblingDismissSeq) return
    lastSiblingDismissSeq.current = siblingDismissSeq
    if (!blockedPointerActive.current) {
      cancelDrainUntil.current = 0
    }
  }, [siblingDismissSeq])

  useEffect(() => {
    mountedRef.current = true
    return () => {
      mountedRef.current = false
      if (timer.current !== null) clearTimeout(timer.current)
      timer.current = null
      holdSource.current = null
      holdStartedAt.current = 0
      activePointerId.current = null
      blockedPointerActive.current = false
      blockedPointerId.current = null
      absorbedDisplacedActiveRef.current = false
      absorbedDisplacedPointerIdRef.current = null
      holdingRef.current = false
      confirmingRef.current = false
      completedPointerPendingRelease.current = false
      suppressSingleClickUntil.current = 0
      cancelDrainUntil.current = 0
      lastHoldPointerPointRef.current = null
      resetConfirmGuards()
      emitActive(false)
    }
  }, [emitActive, resetConfirmGuards])

  const hasActiveHoldLostContact = useCallback((): boolean => {
    if (holdSource.current === null) return false
    const rect = readRectBox(control.current)
    if (rect === null) return false
    if (!isRectInViewport(rect)) return true
    if (holdSource.current === 'pointer') {
      const pt = holdCurrentPointRef.current
      if (pt !== null) {
        const pad = holdPointerTypeRef.current === 'touch' ? TOUCH_FUZZ_PX : 0
        if (!isPointInRect(pt, rect, pad)) return true
      }
    }
    return false
  }, [])

  useEffect(() => {
    if (typeof window === 'undefined') return
    const onWinKeyDownModality = (ev: KeyboardEvent) => {
      if (ev.key === 'Tab' || ev.key === 'Enter' || ev.key === ' '
          || ev.key.startsWith('Arrow')) {
        lastModalityWasKeyboardRef.current = true
      }
    }
    const onWinMouseOrTouchModality = () => {
      lastModalityWasKeyboardRef.current = false
    }
    const notePassiveMouseMove = (pt: Point | null) => {
      if (!pt) return
      lastPointerPointRef.current = pt
      const displaced = siblingRefusedRef.current
      if (displaced && !absorbedDisplacedActiveRef.current) {
        const outsideRect = !isPointInRect(pt, displaced.rect, TOUCH_FUZZ_PX)
        const outsidePoint = !isWithinRadius(pt, displaced.point, SAME_POINT_RADIUS_PX)
        if (outsideRect && outsidePoint) {
          onClearSiblingRefusedRef.current?.()
        }
      }
    }
    const onWinPointerMoveCapture = (ev: PointerEvent) => {
      if (timer.current !== null && holdSource.current === 'pointer'
          && matchesTrackedPointer(activePointerId.current, ev, true)) {
        if (!isPointerWithinControl(control.current, ev)) {
          cancelHold(true)
        } else {
          const movedPt = readEventPoint(ev)
          if (movedPt) holdCurrentPointRef.current = movedPt
        }
      }
      if (isSecondaryPointer(ev) || ev.pointerType === 'touch') return
      notePassiveMouseMove(readEventPoint(ev))
    }
    const onWinMouseMovePassive = (ev: MouseEvent) => {
      notePassiveMouseMove(readEventPoint(ev))
    }
    const onWinPointerDownPassive = (ev: PointerEvent) => {
      lastModalityWasKeyboardRef.current = false
      if (isSecondaryPointer(ev)) return
      const pt = readEventPoint(ev)
      if (ev.pointerType === 'touch') {
        lastPointerPointRef.current = null
      } else if (pt) {
        lastPointerPointRef.current = pt
      }
      if (confirmingRef.current && reflowStaleAimRef.current && pt
          && ev.target instanceof Node && stepRef.current?.contains(ev.target)
          && !confirmBtnRef.current?.contains(ev.target)
          && !cancelBtnRef.current?.contains(ev.target)
          && !isInteractiveSiblingTarget(ev.target, confirmBtnRef.current)
          && !isPointInRect(pt, readRectBox(confirmBtnRef.current), SAME_POINT_RADIUS_PX)) {
        const now = Date.now()
        pruneExpiredCancelRects(now, true)
        if (reflowStaleAimRef.current && now >= confirmReadyAtRef.current
            && !cancelPrevRectsRef.current.some((e) => isPointInRect(pt, e.rect, SAME_POINT_RADIUS_PX))
            && !isWithinRadius(pt, reflowAimPointRef.current, SAME_POINT_RADIUS_PX)
            && !isWithinRadius(pt, lastBlockedPointRef.current, SAME_POINT_RADIUS_PX)) {
          clearReflowStaleAim(true)
        }
      }
      const displaced = siblingRefusedRef.current
      if (displaced && !absorbedDisplacedActiveRef.current && pt
          && !isPointInRect(pt, displaced.rect, TOUCH_FUZZ_PX)
          && !isWithinRadius(pt, displaced.point, SAME_POINT_RADIUS_PX)) {
        onClearSiblingRefusedRef.current?.()
      }
    }
    const handleAbsorbedDisplacedEnd = (ev: PointerEvent, isCancel: boolean) => {
      if (!absorbedDisplacedActiveRef.current) return
      if (!matchesTrackedPointer(absorbedDisplacedPointerIdRef.current, ev, isCancel)) return
      absorbedDisplacedActiveRef.current = false
      absorbedDisplacedPointerIdRef.current = null
      if (!isCancel) {
        cancelDrainUntil.current = Date.now() + COMPAT_CLICK_WINDOW_MS
      }
      if (siblingRefusedRef.current) onClearSiblingRefusedRef.current?.()
    }
    const onWinPointerUp = (ev: PointerEvent) => {
      const act = confirmPointerActRef.current
      const matchesConfirm = act !== null
        ? matchesTrackedPointer(act.pointerId, ev, false)
        : !isNonPrimaryPointer(ev)
      const onConfirm = (ev.target instanceof Node && confirmBtnRef.current?.contains(ev.target) === true)
        || isTouchNearConfirm(confirmBtnRef.current, ev)
      if (matchesConfirm) {
        confirmPointerDownInProgressRef.current = false
        if (!onConfirm) {
          confirmPointerActRef.current = null
        } else if (act && act.endedAt === null) {
          act.endedAt = Date.now()
        }
      }
      handleAbsorbedDisplacedEnd(ev, false)
      if (handleActivePointerHoldEnd(ev, false)) return
      handleCompletedPointerEnd(ev, false)
      handleBlockedPointerEnd(ev, false)
    }
    const onWinPointerCancel = (ev: PointerEvent) => {
      const act = confirmPointerActRef.current
      const matchesConfirm = act !== null
        ? matchesTrackedPointer(act.pointerId, ev, true)
        : !isSecondaryPointer(ev)
      if (matchesConfirm) {
        confirmPointerDownInProgressRef.current = false
        confirmPointerActRef.current = null
      }
      handleAbsorbedDisplacedEnd(ev, true)
      if (handleActivePointerHoldEnd(ev, true)) return
      handleCompletedPointerEnd(ev, true)
      handleBlockedPointerEnd(ev, true)
    }
    const onWinMouseUp = (ev: MouseEvent) => {
      if (typeof ev.button === 'number' && ev.button !== 0) return
      const act = confirmPointerActRef.current
      if (act && act.pointerId === null) {
        confirmPointerDownInProgressRef.current = false
        if (!(ev.target instanceof Node && confirmBtnRef.current?.contains(ev.target))) {
          confirmPointerActRef.current = null
        } else if (act.endedAt === null) {
          act.endedAt = Date.now()
        }
      } else if (!act) {
        confirmPointerDownInProgressRef.current = false
      }
    }
    const onWinContextMenu = () => {
      confirmPointerDownInProgressRef.current = false
      confirmPointerActRef.current = null
      if (absorbedDisplacedActiveRef.current) {
        absorbedDisplacedActiveRef.current = false
        absorbedDisplacedPointerIdRef.current = null
        if (siblingRefusedRef.current) onClearSiblingRefusedRef.current?.()
      }
    }
    const onWinScrollOrResize = () => {
      if (timer.current !== null && hasActiveHoldLostContact()) {
        cancelHold(true)
      }
    }
    const clearWindowInterruption = () => {
      confirmPointerDownInProgressRef.current = false
      confirmPointerActRef.current = null
      lastHoldPointerPointRef.current = null
      lastPointerPointRef.current = null
      absorbedDisplacedActiveRef.current = false
      absorbedDisplacedPointerIdRef.current = null
      if (siblingRefusedRef.current) onClearSiblingRefusedRef.current?.()
      if (timer.current !== null) cancelHold(true)
      completedPointerPendingRelease.current = false
      activePointerId.current = null
      suppressSingleClickUntil.current = 0
      blockedPointerActive.current = false
      blockedPointerId.current = null
    }
    const onWinBlur = () => {
      clearWindowInterruption()
    }
    const onVisibilityChange = () => {
      if (typeof document !== 'undefined' && document.hidden) {
        clearWindowInterruption()
      }
    }
    window.addEventListener('keydown', onWinKeyDownModality, { capture: true, passive: true })
    window.addEventListener('mousedown', onWinMouseOrTouchModality, { capture: true, passive: true })
    window.addEventListener('touchstart', onWinMouseOrTouchModality, { capture: true, passive: true })
    window.addEventListener('pointermove', onWinPointerMoveCapture, { capture: true, passive: true })
    window.addEventListener('mousemove', onWinMouseMovePassive, { passive: true })
    window.addEventListener('pointerdown', onWinPointerDownPassive, { capture: true, passive: true })
    window.addEventListener('pointerup', onWinPointerUp, { capture: true })
    window.addEventListener('pointercancel', onWinPointerCancel, { capture: true })
    window.addEventListener('mouseup', onWinMouseUp)
    window.addEventListener('contextmenu', onWinContextMenu, { capture: true })
    window.addEventListener('scroll', onWinScrollOrResize, { capture: true, passive: true })
    window.addEventListener('resize', onWinScrollOrResize, { passive: true })
    const vv = window.visualViewport
    vv?.addEventListener('scroll', onWinScrollOrResize, { passive: true })
    vv?.addEventListener('resize', onWinScrollOrResize, { passive: true })
    window.addEventListener('blur', onWinBlur)
    if (typeof document !== 'undefined') {
      document.addEventListener('visibilitychange', onVisibilityChange)
    }
    return () => {
      window.removeEventListener('keydown', onWinKeyDownModality, { capture: true })
      window.removeEventListener('mousedown', onWinMouseOrTouchModality, { capture: true })
      window.removeEventListener('touchstart', onWinMouseOrTouchModality, { capture: true })
      window.removeEventListener('pointermove', onWinPointerMoveCapture, { capture: true })
      window.removeEventListener('mousemove', onWinMouseMovePassive)
      window.removeEventListener('pointerdown', onWinPointerDownPassive, { capture: true })
      window.removeEventListener('pointerup', onWinPointerUp, { capture: true })
      window.removeEventListener('pointercancel', onWinPointerCancel, { capture: true })
      window.removeEventListener('mouseup', onWinMouseUp)
      window.removeEventListener('contextmenu', onWinContextMenu, { capture: true })
      window.removeEventListener('scroll', onWinScrollOrResize, { capture: true })
      window.removeEventListener('resize', onWinScrollOrResize)
      vv?.removeEventListener('scroll', onWinScrollOrResize)
      vv?.removeEventListener('resize', onWinScrollOrResize)
      window.removeEventListener('blur', onWinBlur)
      if (typeof document !== 'undefined') {
        document.removeEventListener('visibilitychange', onVisibilityChange)
      }
    }
  }, [handleActivePointerHoldEnd, handleCompletedPointerEnd, handleBlockedPointerEnd, hasActiveHoldLostContact, cancelHold, pruneExpiredCancelRects, clearReflowStaleAim])

  useEffect(() => {
    if (!ready) {
      cancelHold(false, true)
      if (!inFlight.current && !sendingRef.current && confirmingRef.current) {
        close(false)
      }
    }
  }, [ready, cancelHold, close])

  useEffect(() => {
    if (busy) {
      const savedPointerId = activePointerId.current
      stop()
      if (completedPointerPendingRelease.current) {
        activePointerId.current = savedPointerId
      }
    }
    if (prevBusyRef.current && !busy && completedPointerPendingRelease.current) {
      // Never carry a latched pre-refusal click suppression across re-enable,
      // while preserving any Order B suppression already armed by a pointerup
      // that fired between DOM commit and this passive effect flush.
      suppressSingleClickUntil.current = 0
    }
    prevBusyRef.current = busy
  }, [busy, stop])

  useLayoutEffect(() => {
    if (lastDraft.current !== draftKey) {
      lastDraft.current = draftKey
      cancelHold(false, true)
      if (!inFlight.current && !sendingRef.current && confirmingRef.current) {
        close(false)
      }
      returnFocus.current = false
    }
  }, [draftKey, cancelHold, close])

  useEffect(() => {
    if (!confirming) return
    stepRef.current?.focus()
    cancelLastRectRef.current = readRectBox(cancelBtnRef.current)
    confirmLastRectRef.current = readRectBox(confirmBtnRef.current)
    cancelPrevRectsRef.current = []
    lastShiftBurstAtRef.current = null
    burstHadResizeRef.current = false
    burstHadScrollRef.current = false
    reflowArmedAtRef.current = 0
    reflowHadCancelRectsRef.current = false
    if (typeof window === 'undefined') return
    const pushPrevCancelRect = (prev: RectBox | null, fresh: RectBox | null, now: number) => {
      if (!prev) return
      if (fresh && sameRect(prev, fresh)) return
      const existing = cancelPrevRectsRef.current.find((e) => sameRect(e.rect, prev))
      if (existing) {
        existing.at = now
        reflowHadCancelRectsRef.current = true
        return
      }
      if (cancelPrevRectsRef.current.length >= MAX_PREV_CANCEL_RECTS) {
        cancelPrevRectsRef.current.shift()
      }
      cancelPrevRectsRef.current.push({ rect: prev, at: now })
      reflowHadCancelRectsRef.current = true
    }
    const onViewportShift = (isResize: boolean) => {
      const now = Date.now()
      pruneExpiredCancelRects(now, false)
      const freshCancel = readRectBox(cancelBtnRef.current)
      const freshConfirm = readRectBox(confirmBtnRef.current)
      const cancelUnchanged = freshCancel !== null && cancelLastRectRef.current !== null
        && sameRect(cancelLastRectRef.current, freshCancel)
      const confirmUnchanged = freshConfirm === null || confirmLastRectRef.current === null
        || sameRect(confirmLastRectRef.current, freshConfirm)
      const cancelFocused = cancelBtnRef.current !== null
        && document.activeElement === cancelBtnRef.current
      if (cancelUnchanged && confirmUnchanged) {
        // No-op resize or nested scroll (neither Cancel nor Confirm moved):
        // do not newly arm reflowStaleAimRef into an empty cancelPrevRectsRef.
        if (freshConfirm) confirmLastRectRef.current = freshConfirm
        return
      }
      confirmReadyAtRef.current = now + COMPAT_CLICK_WINDOW_MS
      if (cancelUnchanged) {
        // Confirm moved/grew while Cancel stayed put: enforce 450ms settle
        // without newly arming stale-aim against an empty cancelPrevRectsRef.
        if (freshConfirm) confirmLastRectRef.current = freshConfirm
        return
      }
      if (isResize || cancelFocused) {
        const wasStale = reflowStaleAimRef.current
        reflowStaleAimRef.current = true
        reflowArmedAtRef.current = now
        const prevCancel = cancelLastRectRef.current
        const cancelMoved = prevCancel !== null
          && (!freshCancel || !sameRect(prevCancel, freshCancel))
        if (cancelMoved) {
          const isNewBurst = lastShiftBurstAtRef.current === null
            || now - lastShiftBurstAtRef.current > COMPAT_CLICK_WINDOW_MS
          if (isNewBurst) {
            burstHadResizeRef.current = false
            burstHadScrollRef.current = false
          }
          if (isResize) {
            if (!burstHadResizeRef.current) {
              pushPrevCancelRect(prevCancel, freshCancel, now)
            }
            // Reflow-induced scroll during an active resize burst does not
            // push intermediate drag frames or evict the original pre-resize rect.
            burstHadResizeRef.current = true
            burstHadScrollRef.current = true
          } else {
            if (!burstHadScrollRef.current) {
              pushPrevCancelRect(prevCancel, freshCancel, now)
            }
            burstHadScrollRef.current = true
          }
          lastShiftBurstAtRef.current = now
        }
        if (freshCancel) cancelLastRectRef.current = freshCancel
        if (freshConfirm) confirmLastRectRef.current = freshConfirm
        // NEVER seed reflowAimPointRef from Cancel's center: if pointer origin
        // is unknown (null), keep it null so the first post-resize pointermove
        // anchors at the actual cursor coordinate (issue 563 Finding A).
        if (!wasStale) {
          reflowAimPointRef.current = lastPointerPointRef.current
          reflowAimFromPreResizeRef.current = lastPointerPointRef.current !== null
          lastBlockedPointRef.current = null
        } else if (lastPointerPointRef.current && !reflowAimPointRef.current) {
          reflowAimPointRef.current = lastPointerPointRef.current
        }
      } else {
        // Keep Cancel's latest pre-resize rect fresh across ordinary scrolls
        // even when stepRef (not Cancel) holds focus (R3-ATTACK-3 / issue 563).
        if (freshCancel) cancelLastRectRef.current = freshCancel
        if (freshConfirm) confirmLastRectRef.current = freshConfirm
      }
    }
    const onScroll = () => onViewportShift(false)
    const onResize = () => onViewportShift(true)
    const onWinTouchNearConfirm = (ev: PointerEvent) => {
      if (ev.target instanceof Node && confirmBtnRef.current?.contains(ev.target)) return
      if (isInteractiveSiblingTarget(ev.target, confirmBtnRef.current)) return
      if (isTouchNearConfirm(confirmBtnRef.current, ev)) {
        noteConfirmPointerDownRef.current(ev, false)
      }
    }
    const onWinPointerMove = (ev: PointerEvent) => {
      if (isSecondaryPointer(ev)) return
      const pt = readEventPoint(ev)
      if (!pt) return
      if (ev.pointerType !== 'touch') {
        lastPointerPointRef.current = pt
      }
      if (openTapPointRef.current
          && !isWithinRadius(pt, openTapPointRef.current, SAME_POINT_RADIUS_PX)) {
        openTapPointRef.current = null
      }
      if (reflowStaleAimRef.current && ev.pointerType !== 'touch') {
        pruneExpiredCancelRects(Date.now(), true)
        if (!reflowStaleAimRef.current) return
        if (reflowAimPointRef.current) {
          const movedEnough = !isWithinRadius(pt, reflowAimPointRef.current, REAIM_MOVE_PX)
          const outsideOldCancel = !cancelPrevRectsRef.current.some(
            (e) => isPointInRect(pt, e.rect, TOUCH_FUZZ_PX))
          if (movedEnough && outsideOldCancel) {
            clearReflowStaleAim(true)
          }
        } else {
          reflowAimPointRef.current = pt
        }
      }
    }
    window.addEventListener('pointerdown', onWinTouchNearConfirm, { capture: true })
    window.addEventListener('scroll', onScroll, { capture: true, passive: true })
    window.addEventListener('resize', onResize, { passive: true })
    window.addEventListener('pointermove', onWinPointerMove, { passive: true })
    const vv = window.visualViewport
    vv?.addEventListener('scroll', onScroll, { passive: true })
    vv?.addEventListener('resize', onResize, { passive: true })
    let ro: ResizeObserver | null = null
    if (typeof ResizeObserver === 'function' && stepRef.current) {
      let prevW: number | null = null
      let prevH: number | null = null
      ro = new ResizeObserver((entries) => {
        const entry = entries[entries.length - 1]
        if (!entry) return
        const { width, height } = entry.contentRect
        if (prevW === null || prevH === null) {
          prevW = width
          prevH = height
          return
        }
        if (Math.abs(width - prevW) > 1 || Math.abs(height - prevH) > 1) {
          prevW = width
          prevH = height
          onViewportShift(true)
        }
      })
      ro.observe(stepRef.current)
    }
    return () => {
      window.removeEventListener('pointerdown', onWinTouchNearConfirm, { capture: true })
      window.removeEventListener('scroll', onScroll, { capture: true })
      window.removeEventListener('resize', onResize)
      window.removeEventListener('pointermove', onWinPointerMove)
      vv?.removeEventListener('scroll', onScroll)
      vv?.removeEventListener('resize', onResize)
      ro?.disconnect()
    }
  }, [confirming, pruneExpiredCancelRects, clearReflowStaleAim])
  // Clear any deferred focus return when sending ends with the control still
  // disarmed (e.g. an accepted act emptied <select>), when the chosen input
  // changes, or when the operator has already moved focus elsewhere
  // (WCAG 3.2.2 On Input / Issue 961 focus contract, R3-B1, R3-B2).
  useEffect(() => {
    if (!busy && !ready) returnFocus.current = false
  }, [busy, ready])
  useEffect(() => {
    returnFocus.current = false
  }, [records])
  useEffect(() => {
    if (!returnFocus.current || confirming || busy || !ready) return
    returnFocus.current = false
    const at = document.activeElement
    if (at && at !== document.body && at !== control.current
        && at !== statusBannerRef?.current) return
    focusControl(control.current, true)
  }, [ready, confirming, busy, statusBannerRef])

  /** The one in-flight state: the act is sent once, by either route. */
  async function send(): Promise<boolean> {
    if (inFlight.current || sendingRef.current) return false
    inFlight.current = true
    if (mountedRef.current) setLocalSending(true)
    emitActive(true)
    try {
      return (await onCommitRef.current()) === true
    } finally {
      // Clear any pre-refusal single-click suppression synchronously before
      // re-enabling the control; Order B pointerup after DOM commit arms its
      // own <= 450ms compat window unaffected by passive effects.
      suppressSingleClickUntil.current = 0
      inFlight.current = false
      if (mountedRef.current) setLocalSending(false)
      emitActive(holdingRef.current || confirmingRef.current)
    }
  }

  const commit = () => {
    if (hasActiveHoldLostContact()) {
      cancelHold(true)
      return
    }
    const source = holdSource.current
    const pid = activePointerId.current
    const armedDraft = holdDraftKeyRef.current
    const commitRect = holdStartRectRef.current || readRectBox(control.current)
    const commitPoint = source === 'pointer'
      ? holdStartPointRef.current
      : lastPointerPointRef.current
    clearTimer()
    if (!readyRef.current || inFlight.current || sendingRef.current
        || armedDraft !== draftKeyRef.current) {
      emitActive(confirmingRef.current || inFlight.current)
      return
    }
    const at = document.activeElement
    const shouldRestore = !at || at === document.body || at === control.current
    if (source === 'pointer') {
      completedPointerPendingRelease.current = true
      activePointerId.current = pid
      suppressSingleClickUntil.current = Date.now() + COMPAT_CLICK_WINDOW_MS
    }
    void send().then((accepted) => {
      if (accepted) {
        onRefusedAtRef.current?.(null)
        returnFocus.current = false
        return
      }
      if (commitRect || commitPoint) {
        onRefusedAtRef.current?.({
          actId: actIdRef.current,
          rect: commitRect,
          point: commitPoint,
          at: Date.now(),
        })
      }
      if (!mountedRef.current || !shouldRestore) return
      const nowAt = document.activeElement
      if (!nowAt || nowAt === document.body || nowAt === control.current
          || nowAt === statusBannerRef?.current) {
        if (control.current && !control.current.disabled && readyRef.current && !sendingRef.current) {
          returnFocus.current = false
          focusControl(control.current, true)
        } else {
          returnFocus.current = true
        }
      }
    })
  }

  function isInDisplacedSiblingZone(pt: Point | null): boolean {
    const displaced = siblingRefusedRef.current
    if (!displaced || !pt || displaced.actId === actIdRef.current) return false
    if (Date.now() - displaced.at > DISPLACED_SIBLING_TTL_MS) {
      onClearSiblingRefusedRef.current?.()
      return false
    }
    const ownRect = readRectBox(control.current)
    if (ownRect !== null) {
      const overlapsRect = displaced.rect !== null
        && rectsOverlap(ownRect, displaced.rect, TOUCH_FUZZ_PX)
      const overlapsPoint = displaced.point !== null
        && isPointInRect(displaced.point, ownRect, SAME_POINT_RADIUS_PX)
      if ((displaced.rect !== null || displaced.point !== null)
          && !overlapsRect && !overlapsPoint) {
        onClearSiblingRefusedRef.current?.()
        return false
      }
    }
    return isPointInRect(pt, displaced.rect, TOUCH_FUZZ_PX)
      || isWithinRadius(pt, displaced.point, SAME_POINT_RADIUS_PX)
  }

  function isInPrevCancelRects(pt: Point | null): boolean {
    if (!pt || cancelPrevRectsRef.current.length === 0) return false
    return cancelPrevRectsRef.current.some((e) => isPointInRect(pt, e.rect, TOUCH_FUZZ_PX))
  }

  function isReflowBlockedAt(point: Point | null, now = Date.now()): boolean {
    if (!reflowStaleAimRef.current) return false
    pruneExpiredCancelRects(now, true)
    if (!reflowStaleAimRef.current) return false
    if (cancelPrevRectsRef.current.length > 0) {
      if (!point) return true
      if (isInPrevCancelRects(point)) return true
      if (isWithinRadius(point, lastBlockedPointRef.current, SAME_POINT_RADIUS_PX)) return true
      if (reflowAimFromPreResizeRef.current
          && isWithinRadius(point, reflowAimPointRef.current, REAIM_MOVE_PX)) {
        return true
      }
      return false
    }
    if (lastBlockedPointRef.current !== null && point !== null
        && !isWithinRadius(point, lastBlockedPointRef.current, SAME_POINT_RADIUS_PX)
        && !isWithinRadius(point, reflowAimPointRef.current, SAME_POINT_RADIUS_PX)) {
      return false
    }
    return true
  }

  function start(
    source: 'pointer' | 'key',
    pointerId: number | null = null,
    pointerType = '',
  ) {
    if (!readyRef.current || confirmingRef.current || inFlight.current
        || sendingRef.current || timer.current !== null) {
      return
    }
    completedPointerPendingRelease.current = false
    blockedPointerActive.current = false
    blockedPointerId.current = null
    suppressSingleClickUntil.current = 0
    cancelDrainUntil.current = 0
    // Never collapse the refusal banner on pointerdown/start(), openStep(), or
    // cancelled presses: shrinking the banner above the row shifts Answer and
    // Pass upward directly under the operator's aim (Hazard 3 / issue 563).
    holdSource.current = source
    holdDraftKeyRef.current = draftKeyRef.current
    holdStartRectRef.current = readRectBox(control.current)
    holdStartPointRef.current = source === 'pointer' ? lastHoldPointerPointRef.current : null
    holdCurrentPointRef.current = source === 'pointer' ? lastHoldPointerPointRef.current : null
    holdPointerTypeRef.current = source === 'pointer' ? pointerType : ''
    activePointerId.current = source === 'pointer' ? pointerId : null
    holdStartedAt.current = Date.now()
    holdingRef.current = true
    setHolding(true)
    emitActive(true)
    timer.current = setTimeout(commit, HOLD_MS)
  }

  function openStep(openPoint: Point | null = null) {
    if (!readyRef.current || confirmingRef.current || inFlight.current || sendingRef.current) return
    clearTimer()
    completedPointerPendingRelease.current = false
    blockedPointerActive.current = false
    blockedPointerId.current = null
    suppressSingleClickUntil.current = 0
    cancelDrainUntil.current = 0
    resetConfirmGuards()
    confirmDraftKeyRef.current = draftKeyRef.current
    openTapPointRef.current = openPoint
    confirmReadyAtRef.current = Date.now() + COMPAT_CLICK_WINDOW_MS
    confirmingRef.current = true
    setConfirming(true)
    emitActive(true)
  }

  function noteConfirmPointerDown(
    ev: PointerLike & { preventDefault: () => void },
    fromMouse: boolean,
  ) {
    if (fromMouse) {
      if (typeof ev.button === 'number' && ev.button !== 0) return
    } else if (isNonPrimaryPointer(ev)) {
      return
    }
    const now = Date.now()
    const existing = confirmPointerActRef.current
    if (fromMouse && existing && existing.pointerId !== null
        && isConfirmPointerActLive(existing, now)) {
      if (existing.blocked) ev.preventDefault()
      return
    }
    const point = readEventPoint(ev)
    const blocked = now < confirmReadyAtRef.current
      || isWithinRadius(point, openTapPointRef.current, SAME_POINT_RADIUS_PX)
      || isReflowBlockedAt(point, now)
    const pointerId = !fromMouse && typeof ev.pointerId === 'number' ? ev.pointerId : null
    confirmPointerDownInProgressRef.current = true
    confirmPointerActRef.current = { at: now, endedAt: null, point, blocked, pointerId }
    if (blocked) ev.preventDefault()
  }
  noteConfirmPointerDownRef.current = noteConfirmPointerDown

  async function confirm(clickPoint: Point | null = null) {
    if (!readyRef.current || inFlight.current || sendingRef.current) return
    if (confirmDraftKeyRef.current !== draftKeyRef.current) {
      if (confirmingRef.current) close(false)
      return
    }
    const commitRect = readRectBox(confirmBtnRef.current) || readRectBox(control.current)
    const refusedPoint = clickPoint || lastPointerPointRef.current
    let accepted = false
    try {
      accepted = await send()
    } finally {
      if (accepted) {
        onRefusedAtRef.current?.(null)
        if (confirmingRef.current) close(false)
        else returnFocus.current = false
      } else {
        if (commitRect || refusedPoint) {
          onRefusedAtRef.current?.({
            actId: actIdRef.current,
            rect: commitRect,
            point: refusedPoint,
            at: Date.now(),
          })
        }
        if (confirmingRef.current) {
          const at = document.activeElement
          const stillHere = !at || at === document.body
            || stepRef.current?.contains(at) === true
          close(stillHere)
        }
      }
    }
  }

  const confirmId = `${named.act}-confirm`
  return <div className="actrow"
    onPointerDownCapture={(ev) => {
      if (isNonPrimaryPointer(ev)) return
      if (blockedRef.current) {
        blockedPointerActive.current = true
        blockedPointerId.current = typeof ev.pointerId === 'number' ? ev.pointerId : null
        cancelDrainUntil.current = Date.now() + COMPAT_CLICK_WINDOW_MS
      }
    }}>
    <button type="button" ref={control} id={named.act}
      className={`fill signhold${holding ? ' holding' : ''}`}
      disabled={!ready || busy} aria-labelledby={`${named.name} ${named.act}`}
      aria-describedby={named.description ? `${named.description} ${weightId}` : weightId}
      onPointerDown={(ev) => {
        if (isNonPrimaryPointer(ev)) return
        const pt = readEventPoint(ev)
        if (isInDisplacedSiblingZone(pt)) {
          absorbedDisplacedActiveRef.current = true
          absorbedDisplacedPointerIdRef.current = typeof ev.pointerId === 'number'
            ? ev.pointerId : null
          cancelDrainUntil.current = Date.now() + COMPAT_CLICK_WINDOW_MS
          return
        }
        if (siblingRefusedRef.current) onClearSiblingRefusedRef.current?.()
        lastHoldPointerPointRef.current = pt
        start('pointer', typeof ev.pointerId === 'number' ? ev.pointerId : null, ev.pointerType || '')
      }}
      onPointerUp={(ev) => {
        if (handleActivePointerHoldEnd(ev, false)) return
        handleCompletedPointerEnd(ev, false)
        handleBlockedPointerEnd(ev, false)
      }}
      onPointerLeave={(ev) => {
        if (timer.current !== null) {
          if (holdSource.current !== 'pointer') return
          if (!matchesTrackedPointer(activePointerId.current, ev, true)) return
        } else if (completedPointerPendingRelease.current) {
          if (!matchesTrackedPointer(activePointerId.current, ev, true)) return
        } else {
          return
        }
        cancelHold(false, true)
      }}
      onPointerCancel={(ev) => {
        if (timer.current !== null) {
          if (holdSource.current !== 'pointer') return
          if (!matchesTrackedPointer(activePointerId.current, ev, true)) return
        } else if (completedPointerPendingRelease.current) {
          if (!matchesTrackedPointer(activePointerId.current, ev, true)) return
        } else {
          return
        }
        cancelHold(false)
      }}
      onContextMenu={() => { cancelHold(true) }}
      onClick={(ev) => {
        const now = Date.now()
        const openPoint = readEventPoint(ev) || lastHoldPointerPointRef.current
        lastHoldPointerPointRef.current = null
        completedPointerPendingRelease.current = false
        activePointerId.current = null
        if (isInDisplacedSiblingZone(openPoint)) {
          onClearSiblingRefusedRef.current?.()
          return
        }
        if (now < cancelDrainUntil.current) return
        if (now < suppressSingleClickUntil.current) {
          suppressSingleClickUntil.current = 0
          return
        }
        if (siblingRefusedRef.current) onClearSiblingRefusedRef.current?.()
        suppressSingleClickUntil.current = 0
        cancelDrainUntil.current = 0
        openStep(openPoint)
      }}
      onKeyDown={(ev) => {
        if (ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return
        if (ev.key === 'Enter') {
          ev.preventDefault()
          lastHoldPointerPointRef.current = null
          if (siblingRefusedRef.current) onClearSiblingRefusedRef.current?.()
          if (!ev.repeat) openStep(null)
        }
        if (ev.key === ' ') {
          ev.preventDefault()
          if (siblingRefusedRef.current) onClearSiblingRefusedRef.current?.()
          if (!ev.repeat) start('key')
        }
      }}
      onKeyUp={(ev) => {
        if (!isSpaceKey(ev)) return
        ev.preventDefault()
        if (timer.current !== null && holdSource.current === 'key') {
          cancelHold(true)
        }
      }}
      onBlur={() => { cancelHold(false, true) }}>
      {label}
      <small>{small}</small>
      <span className="holdring" data-safety-motion aria-hidden="true" />
    </button>
    <span className="wnote" id={weightId}>{weight}</span>
    {confirming && <div role="group" aria-labelledby={`${named.name} ${confirmId}`}
      aria-describedby={named.description} tabIndex={-1}
      ref={stepRef} className="confirmstep"
      onKeyDown={(ev) => {
        if (ev.key === 'Escape') { ev.preventDefault(); close(true) }
      }}
      onBlur={(ev) => {
        const next = ev.relatedTarget as Node | null
        if (!next) {
          // Disabling the Confirm button while the act is in flight fires a
          // synthetic blur with `relatedTarget === null`: keep the step open
          // so a 409 refusal still returns focus to the hold control, while
          // blurring an enabled control (e.g. Cancel) to non-focusable
          // background still closes the step.
          if (inFlight.current && ev.target instanceof HTMLButtonElement && ev.target.disabled) return
          close(false)
          return
        }
        if (!stepRef.current?.contains(next)) close(false)
      }}>
      <small>{small}</small>{' '}
      {records && <p className="wnote">{records}</p>}
      <button type="button" ref={confirmBtnRef} id={confirmId}
        aria-labelledby={`${named.name} ${confirmId}`}
        aria-describedby={named.description} disabled={!ready || busy}
        onPointerDown={(ev) => { noteConfirmPointerDown(ev, false) }}
        onMouseDown={(ev) => { noteConfirmPointerDown(ev, true) }}
        onContextMenu={() => {
          confirmPointerDownInProgressRef.current = false
          confirmPointerActRef.current = null
        }}
        onFocus={() => {
          const now = Date.now()
          const activePtr = isConfirmPointerActLive(confirmPointerActRef.current, now)
          if (lastModalityWasKeyboardRef.current
              && !confirmPointerDownInProgressRef.current && !activePtr) {
            confirmPointerActRef.current = null
            openTapPointRef.current = null
            clearReflowStaleAim(true)
          }
        }}
        onKeyDown={(ev) => {
          if (ev.key === 'Enter' || ev.key === ' ') {
            confirmPointerActRef.current = null
            confirmPointerDownInProgressRef.current = false
          }
        }}
        onClick={(ev) => {
          const now = Date.now()
          const rawPtr = confirmPointerActRef.current
          confirmPointerActRef.current = null
          confirmPointerDownInProgressRef.current = false
          const pendingPtr = isConfirmPointerActLive(rawPtr, now) ? rawPtr : null
          const clickPoint = readEventPoint(ev) || (pendingPtr ? pendingPtr.point : null)
          const isPointerClick = pendingPtr !== null || clickPoint !== null
          if (isPointerClick) {
            const inSettle = now < confirmReadyAtRef.current
            const atOpenPoint = isWithinRadius(
              clickPoint, openTapPointRef.current, SAME_POINT_RADIUS_PX)
            const reflowBlocked = isReflowBlockedAt(clickPoint, now)
            if (pendingPtr?.blocked || inSettle || atOpenPoint || reflowBlocked) {
              if (reflowBlocked) {
                if (clickPoint) {
                  lastBlockedPointRef.current = clickPoint
                  if (!reflowAimPointRef.current) reflowAimPointRef.current = clickPoint
                }
                if (cancelBtnRef.current && document.activeElement === confirmBtnRef.current) {
                  focusControl(cancelBtnRef.current, true)
                }
              }
              return
            }
            if (reflowStaleAimRef.current) {
              clearReflowStaleAim(true)
            }
          }
          void confirm(isPointerClick ? clickPoint : null)
        }}>
        {CONFIRM(label)}</button>{' '}
      <button type="button" ref={cancelBtnRef}
        onFocus={() => {
          if (!reflowStaleAimRef.current) {
            cancelLastRectRef.current = readRectBox(cancelBtnRef.current)
            confirmLastRectRef.current = readRectBox(confirmBtnRef.current)
          }
        }}
        onClick={() => { close(true) }}>{CANCEL}</button>
    </div>}
  </div>
}

const by = (seat: Seat) => seat.display_name || seat.handle

const CLASSES: [string, string][] = [
  ['proofing_needed', 'Proofing needed: she must confirm who she is'],
  ['answered_after_proof', 'Answered after proof'],
  ['not_proved', 'Not proved'],
  ['not_a_record_request', 'Not a record request'],
]
const REASONS: [string, string][] = [
  ['may_concern_me', 'It may concern me'],
  ['conflict_of_interest', 'Another conflict of interest'],
  ['cannot_answer_in_time', 'I cannot answer in time'],
]
// The refusal by its status alone, so no server sentence is rendered here.
const REFUSED: Record<number, string> = {
  403: 'Refused: this seat holds no shield role, or only the officer may pass a request.',
  404: 'Refused: no such request on this campus.',
  409: 'Refused: it already has that answer, it was passed on, only the officer may pass it, or no active backup can receive it.',
}
const STATES: Record<string, string> = {
  waiting: 'Waiting for a first answer', escalated: 'Escalated by its clock',
  passed: 'Passed to the backup', interim: 'Waiting for her proof',
  answered: 'Answered',
}

const text = (v: unknown): v is string => typeof v === 'string'
const isRequest = (r: unknown): r is Request => r !== null && typeof r === 'object'
  && text((r as Request).request_id) && text((r as Request).reference)
function valid(v: unknown): v is Listing {
  if (v === null || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  return Array.isArray(o.requests) && Array.isArray(o.floods) && text(o.reference_is)
    && o.requests.every(r => isRequest(r)
      && (r.folded === undefined || (Array.isArray(r.folded) && r.folded.every(isRequest))))
}

function AnswerAct({ r, act, onEdit, seat, url, sending, once, blocked, onActiveChange, onDismiss, siblingDismissSeq, onRefusedAt, siblingRefused, onClearSiblingRefused }:
  { r: Request; act: Act; onEdit: () => void; seat: Seat
    url: string; sending: boolean; once: (send: () => Promise<void>) => Promise<void>
    blocked: boolean; onActiveChange: (active: boolean) => void
    onDismiss: () => void; siblingDismissSeq: number
    onRefusedAt: (info: DisplacedRefusal | null) => void
    siblingRefused: DisplacedRefusal | null
    onClearSiblingRefused: () => void }) {
  const [choice, setChoice] = useDraft(`record-answer:${r.request_id}`)
  const answer = useAct(setChoice)
  const ids = requestIds(r.request_id)
  // the label's own word is its own element, so the choice box is never in
  // its own name (the box sits inside the label)
  return <>
    <label><span id={`answer-label-${r.request_id}`}>Answer</span>{' '}
      <select value={choice} disabled={sending}
        aria-labelledby={`${ids.ref} answer-label-${r.request_id}`}
        aria-describedby={ids.line}
        onChange={e => { onEdit(); setChoice(e.target.value) }}>
        <option value="">Choose an answer</option>
        {CLASSES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
      </select></label>{' '}
    <HoldToSign ready={!!choice && !sending && !blocked} sending={sending} blocked={blocked}
      draftKey={choice} label="Hold to record this answer" weight={WEIGHT.answer}
      records={CLASSES.find(([v]) => v === choice)?.[1]}
      small={`answered by ${by(seat)} · sealed`}
      named={{ act: `answer-${r.request_id}`, name: ids.ref, description: ids.line }}
      onActiveChange={onActiveChange} onDismiss={onDismiss}
      siblingDismissSeq={siblingDismissSeq}
      onRefusedAt={onRefusedAt} siblingRefused={siblingRefused}
      onClearSiblingRefused={onClearSiblingRefused}
      onCommit={async () => {
        let ok = false
        await once(async () => {
          ok = await act(
            url,
            { answer_class: choice }, `Answer recorded for ${r.reference}.`, answer)
        })
        return ok
      }} />
  </>
}

function PassAct({ r, act, onEdit, seat, url, sending, once, blocked, onActiveChange, onDismiss, siblingDismissSeq, onRefusedAt, siblingRefused, onClearSiblingRefused }:
  { r: Request; act: Act; onEdit: () => void; seat: Seat
    url: string; sending: boolean; once: (send: () => Promise<void>) => Promise<void>
    blocked: boolean; onActiveChange: (active: boolean) => void
    onDismiss: () => void; siblingDismissSeq: number
    onRefusedAt: (info: DisplacedRefusal | null) => void
    siblingRefused: DisplacedRefusal | null
    onClearSiblingRefused: () => void }) {
  const [reason, setReason] = useDraft(`record-pass:${r.request_id}`)
  const answer = useAct(setReason)
  // The console's one law for a reason: the control arms only through the
  // shared predicate (`reason.ts`), as the server refuses a reason of only
  // invisible characters. Here the reason is a closed choice, so the
  // predicate is true exactly when one is chosen.
  const ready = hasVisibleCharacter(reason) && !sending && !blocked
  const ids = requestIds(r.request_id)
  return <div>
    <label><span id={`pass-label-${r.request_id}`}>Reason to pass</span>{' '}
      <select value={reason} disabled={sending}
        aria-labelledby={`${ids.ref} pass-label-${r.request_id}`}
        aria-describedby={ids.line}
        onChange={e => { onEdit(); setReason(e.target.value) }}>
        <option value="">Choose a reason</option>
        {REASONS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
      </select></label>{' '}
    <HoldToSign ready={ready} sending={sending} blocked={blocked} draftKey={reason}
      label="Hold to pass to the backup" weight={WEIGHT.pass}
      small={`passed by ${by(seat)} · reason required · sealed`}
      named={{ act: `pass-${r.request_id}`, name: ids.ref, description: ids.line }}
      onActiveChange={onActiveChange} onDismiss={onDismiss}
      siblingDismissSeq={siblingDismissSeq}
      onRefusedAt={onRefusedAt} siblingRefused={siblingRefused}
      onClearSiblingRefused={onClearSiblingRefused}
      onCommit={async () => {
        let ok = false
        await once(async () => {
          ok = await act(
            url,
            { reason }, `Request ${r.reference} passed to the backup.`, answer)
        })
        return ok
      }} /></div>
}

function FloodActs({ f, act, seat, lastRefused, onRefused, onClearRefused }:
  { f: Flood; act: Act; seat: Seat
    lastRefused: DisplacedRefusal | null
    onRefused: (info: DisplacedRefusal | null) => void
    onClearRefused: () => void }) {
  const answer = useAct()
  const url = `/api/console/record-requests/floods/${f.flood_id}/end`
  const [sending, once] = useInFlight(url)
  const [closeActive, setCloseActive] = useState(false)
  const [bulkActive, setBulkActive] = useState(false)
  const [closeDismissSeq, setCloseDismissSeq] = useState(0)
  const [bulkDismissSeq, setBulkDismissSeq] = useState(0)
  return <div className="card esccard">
    <p id={`flood-line-${f.flood_id}`}>Flood {f.reference}: {f.marked} requests marked, {f.unanswered} with no answer yet.</p>
    <HoldToSign ready={!sending && !bulkActive} sending={sending} blocked={bulkActive}
      draftKey={f.flood_id} label="Hold to close the flood" weight={WEIGHT.close}
      small={`closed by ${by(seat)}`}
      named={{ act: `flood-close-${f.flood_id}`, name: `flood-line-${f.flood_id}` }}
      onActiveChange={setCloseActive}
      onDismiss={() => setCloseDismissSeq((n) => n + 1)}
      siblingDismissSeq={bulkDismissSeq}
      onRefusedAt={onRefused} siblingRefused={lastRefused}
      onClearSiblingRefused={onClearRefused}
      onCommit={async () => {
        let ok = false
        await once(async () => {
          ok = await act(
            url,
            { answer_all_not_a_record_request: false }, `Flood ${f.reference} closed`, answer)
        })
        return ok
      }} />{' '}
    <HoldToSign ready={!sending && !closeActive} sending={sending} blocked={closeActive}
      draftKey={f.flood_id} weight={WEIGHT.bulk}
      label="Hold to close the flood and answer every marked request with no answer yet: not a record request"
      small={`answered by ${by(seat)} · sealed`}
      named={{ act: `flood-bulk-${f.flood_id}`, name: `flood-line-${f.flood_id}` }}
      onActiveChange={setBulkActive}
      onDismiss={() => setBulkDismissSeq((n) => n + 1)}
      siblingDismissSeq={closeDismissSeq}
      onRefusedAt={onRefused} siblingRefused={lastRefused}
      onClearSiblingRefused={onClearRefused}
      onCommit={async () => {
        let ok = false
        await once(async () => {
          ok = await act(
            url,
            { answer_all_not_a_record_request: true }, `Flood ${f.reference} closed`, answer)
        })
        return ok
      }} />
  </div>
}

function Item({ r, act, onEdit, canPass, seat, lastRefused, onRefused, onClearRefused }:
  { r: Request; act: Act; onEdit: () => void; canPass: boolean; seat: Seat
    lastRefused: DisplacedRefusal | null
    onRefused: (info: DisplacedRefusal | null) => void
    onClearRefused: () => void }) {
  const members = Array.isArray(r.folded) ? r.folded : []
  const ids = requestIds(r.request_id)
  const answerUrl = `/api/console/record-requests/${r.request_id}/answer`
  const passUrl = `/api/console/record-requests/${r.request_id}/pass`
  const [answerInFlight, answerOnce] = useInFlight(answerUrl)
  const [passInFlight, passOnce] = useInFlight(passUrl)
  const [answerActive, setAnswerActive] = useState(false)
  const [passActive, setPassActive] = useState(false)
  const [answerDismissSeq, setAnswerDismissSeq] = useState(0)
  const [passDismissSeq, setPassDismissSeq] = useState(0)
  const answerEngaged = answerActive || answerInFlight
  const passEngaged = passActive || passInFlight
  return <article className="card esccard" aria-label={`Request ${r.reference}`}>
    <p id={ids.line}>Reference <span className="mono" id={ids.ref}>{r.reference}</span>
      {r.state !== undefined && <> · {STATES[r.state] || r.state}</>}
      {r.age_minutes !== undefined && <> · asked {r.age_minutes} minutes ago</>}</p>
    {r.tripwire && <p>Her words tripped the emergency wire. No report was filed from them.</p>}
    {r.flood && <p>Marked by flood {r.flood}.</p>}
    {r.words !== undefined && (r.words !== null
      ? <p className="mono askwords">{r.words}</p>
      : <p>Her words were removed{r.words_removed ? '' : ' (none were held)'}.</p>)}
    {r.final_class === null && <>
      <AnswerAct r={r} act={act} onEdit={() => { onClearRefused(); onEdit() }} seat={seat}
        url={answerUrl} sending={answerInFlight} once={answerOnce}
        blocked={passEngaged} onActiveChange={setAnswerActive}
        onDismiss={() => setAnswerDismissSeq((n) => n + 1)}
        siblingDismissSeq={passDismissSeq}
        onRefusedAt={onRefused} siblingRefused={lastRefused}
        onClearSiblingRefused={onClearRefused} />
      {canPass && (r.passed_by === null || r.passed_by === undefined) && (
        <PassAct r={r} act={act} onEdit={() => { onClearRefused(); onEdit() }} seat={seat}
          url={passUrl} sending={passInFlight} once={passOnce}
          blocked={answerEngaged} onActiveChange={setPassActive}
          onDismiss={() => setPassDismissSeq((n) => n + 1)}
          siblingDismissSeq={answerDismissSeq}
          onRefusedAt={onRefused} siblingRefused={lastRefused}
          onClearSiblingRefused={onClearRefused} />
      )}
    </>}
    {r.final_class !== null && <p>Answered: {r.final_class}{r.final_by && <> by <span className="mono">{r.final_by}</span></>}.</p>}
    {members.length > 0 && <>
      <p>Asked {typeof r.folded_count === 'number' ? r.folded_count : members.length} more times with the same words. Each is its own request, with its own reference and its own answer:</p>
      {members.map(m => <Item key={m.request_id} r={m} act={act} onEdit={onEdit} canPass={canPass} seat={seat}
        lastRefused={lastRefused} onRefused={onRefused} onClearRefused={onClearRefused} />)}
    </>}
  </article>
}

export function RecordRequests({ seat }: { seat: Seat | null }) {
  const [read, setRead] = useState<{
    seat: string
    gen: number
    acted: number
    data: Listing | 'hidden' | 'failed'
  } | null>(null)
  const store = useContext(Drafts)
  const [said, setSaid] = useRefusal('record-requests:said')
  const [acted, markActed] = useActed('record-requests')
  const actedRef = useRef(acted)
  actedRef.current = acted
  const [refusalSeq, setRefusalSeq] = useState(0)
  const [lastRefused, setLastRefused] = useState<DisplacedRefusal | null>(null)
  const saidRef = useRef(said)
  saidRef.current = said
  // After an act succeeds, the re-read may remove the control that had
  // focus: focus then goes to the status line, which says what happened,
  // never to the page. After a refusal, focus stays on the hold (falling back
  // to the status line if the hold cannot take focus), and an offscreen
  // refusal banner is brought into reach.
  const status = useRef<HTMLParagraphElement | null>(null)
  const landAfterActedRef = useRef<number | null>(null)
  const consoleRead = useConsoleRead()
  const seatHandle = seat ? seat.handle : null
  const seatSessionGenRef = useRef(0)
  const lastSeatForGenRef = useRef<string | null>(seatHandle)
  const lastStoreForGenRef = useRef<DraftStore | null>(store)
  if (lastSeatForGenRef.current !== seatHandle || lastStoreForGenRef.current !== store) {
    lastSeatForGenRef.current = seatHandle
    lastStoreForGenRef.current = store
    seatSessionGenRef.current += 1
    landAfterActedRef.current = null
  }
  const currentSeatSessionGen = seatSessionGenRef.current
  const prevSeat = useRef<string | null>(seatHandle)
  const prevStore = useRef<DraftStore | null>(store)
  useEffect(() => {
    const seatChanged = prevSeat.current !== seatHandle
    const storeChanged = prevStore.current !== store
    if (seatChanged || storeChanged) {
      prevSeat.current = seatHandle
      prevStore.current = store
      landAfterActedRef.current = null
      setRead(null)
      setLastRefused(null)
      if (!store && saidRef.current !== null) setSaid(null)
    }
    if (!seatHandle) return
    let live = true
    const forSeat = seatHandle
    const forGen = currentSeatSessionGen
    const forActed = acted
    consoleRead('/api/console/record-requests')
      .then(async r => {
        if (r.status === 401 || r.status === 403) {
          if (live) setRead({ seat: forSeat, gen: forGen, acted: forActed, data: 'hidden' })
          return
        }
        if (!r.ok) throw new Error(String(r.status))
        const body: unknown = await r.json()
        if (!valid(body)) throw new Error('incomplete')
        if (live) setRead({ seat: forSeat, gen: forGen, acted: forActed, data: body })
      })
      .catch(() => { if (live) setRead({ seat: forSeat, gen: forGen, acted: forActed, data: 'failed' }) })
    return () => { live = false }
  }, [seatHandle, store, currentSeatSessionGen, acted, consoleRead, setSaid])
  const settled = read !== null
    && read.seat === seatHandle
    && read.gen === currentSeatSessionGen
    && read.acted === acted
  useEffect(() => {
    const targetActed = landAfterActedRef.current
    if (targetActed === null || !settled || !read || read.acted < targetActed) return
    landAfterActedRef.current = null
    const at = document.activeElement
    if (!at || at === document.body) focusControl(status.current)
  }, [settled, read])
  useEffect(() => {
    if (refusalSeq === 0 || !saidRef.current) return
    const at = document.activeElement
    if (!at || at === document.body) focusControl(status.current, true)
    revealStatusBanner(status.current)
  }, [refusalSeq])

  const requestReloadWithFocus = useCallback(() => {
    if (seatSessionGenRef.current !== currentSeatSessionGen) return
    const pendingActed = landAfterActedRef.current !== null ? landAfterActedRef.current : 0
    const nextActed = (
      store ? store.acted('record-requests') : Math.max(actedRef.current, pendingActed)
    ) + 1
    landAfterActedRef.current = nextActed
    markActed()
  }, [currentSeatSessionGen, store, markActed])

  const noteRefused = useCallback((info: DisplacedRefusal | null) => {
    if (seatSessionGenRef.current !== currentSeatSessionGen) return
    setLastRefused(info)
  }, [currentSeatSessionGen])
  const clearLastRefused = useCallback(() => {
    if (seatSessionGenRef.current !== currentSeatSessionGen) return
    setLastRefused(null)
  }, [currentSeatSessionGen])
  const clearSaid = useCallback(() => {
    if (seatSessionGenRef.current !== currentSeatSessionGen) return
    setLastRefused(null)
    if (saidRef.current !== null) setSaid(null)
  }, [currentSeatSessionGen, setSaid])
  const act: Act = async (url, body, done, answer) => {
    const myGen = currentSeatSessionGen
    if (seatSessionGenRef.current !== myGen) return false
    let r: Response
    try {
      r = answer(await fetch(url, { method: 'POST',
        headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }))
    } catch {
      if (seatSessionGenRef.current !== myGen) return false
      setSaid('The act could not be sent.')
      setRefusalSeq((n) => n + 1)
      return false
    }
    if (seatSessionGenRef.current !== myGen) return false
    if (!r.ok) {
      setSaid(REFUSED[r.status] || `The act was refused (${r.status}).`, authEpochOf(r))
      setRefusalSeq((n) => n + 1)
      return false
    }
    if (url.endsWith('/end')) {
      const reply: unknown = await r.json().catch(() => null)
      if (seatSessionGenRef.current !== myGen) return false
      const n = reply && typeof reply === 'object' && 'answered' in reply
        ? Number(reply.answered) : 0
      setSaid(`${done}; ${n} requests answered.`)
    } else {
      setSaid(done)
    }
    setLastRefused(null)
    requestReloadWithFocus()
    return true
  }

  if (
    !seat
    || !seatHandle
    || read === null
    || read.seat !== seatHandle
    || read.gen !== currentSeatSessionGen
    || read.data === 'hidden'
  ) return null
  const data = read.data
  const canPass = data !== 'failed' && data.second_seat !== false
  return <StatusBannerRef.Provider value={status}>
    <section className="holds" aria-label="Record requests">
      <p><b>Record requests</b></p>
      {data === 'failed' && <p className="escrefused">Record requests could not be read.</p>}
      {data !== 'failed' && <>
        <p>Each reference is {data.reference_is}. A person who lost her link asks again, so two requests may be one person.</p>
        {data.second_seat === false && <p>No active backup seat can receive a pass.</p>}
        {data.floods.map(f => <FloodActs key={f.flood_id} f={f} act={act} seat={seat}
          lastRefused={lastRefused} onRefused={noteRefused} onClearRefused={clearLastRefused} />)}
        {data.requests.length === 0 && <p>No record requests.</p>}
        {data.requests.map(r => <Item key={r.request_id} r={r} act={act} onEdit={clearSaid} canPass={canPass} seat={seat}
          lastRefused={lastRefused} onRefused={noteRefused} onClearRefused={clearLastRefused} />)}
      </>}
      <p role="status" aria-live="polite" tabIndex={-1} ref={status}>{said || ''}</p>
    </section>
  </StatusBannerRef.Provider>
}
