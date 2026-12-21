import { useCallback, useContext, useEffect, useId, useLayoutEffect, useRef, useState } from 'react'

import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, Drafts, useAct, useActed, useConsoleRead, useDraft, useInFlight,
  useRefusal,
} from './session'

// Issue 3743 (Founder Ruling B3): Retention Policies (two-human dual control),
// Legal Holds, and Retention Clock Pauses Quiet Cockpit panel.
//
// Routine operator labels only, under Founder Ruling F5 (`PANEL-SITTING-1`)
// carrying the single `DRAFT, not locked` mark in the section header.
// Silently hides on 401/403 for non-authorized operational seats (exact pattern
// of `RecordRequests.tsx`), fails closed on 500 or malformed payloads (DON'T 6),
// suppresses calm empty copy and stale mutation controls while a follow-up GET
// is in flight (DON'T 2), and shares one hardened `HoldToSign` ceremony
// (`HOLD_MS = 900`, `.holdring` with `data-safety-motion`, capture-phase active
// hold window aborts, sync `draftKey` guard, accessible `.confirmstep` with
// 450ms dwell / 24px stale-aim / cancel-rect history guard, pointerId + mouse
// primary-button isolation, pointer-commit release watcher across >450ms
// settlement, and active-hold visibilitychange/pagehide/popstate/scroll/resize
// + blur cleanup).

export const HOLD_MS = 900

const DRAFT_MARK = 'DRAFT, not locked'
const CONFIRM_DWELL_MS = 450
const CONFIRM_SAME_SPOT_PX = 24
const TOUCH_HOLD_SLOP_PX = 12
const CANCEL_RECT_SLOP_PX = 12
const CANCEL_SHIFT_MIN_PX = 2
const CANCEL_RECT_TTL_MS = 3000
const POLICY_REF_RE = /^[!-~]{1,128}$/
const COMMITMENT_HEX_RE = /^[0-9a-fA-F]{64}$/
const MIN_RETENTION_SECONDS = 60
const MAX_RETENTION_SECONDS = 315_360_000
const MIN_TTL_SECONDS = 60
const MAX_TTL_SECONDS = 86400
const DEFAULT_TTL_SECONDS = 86400

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`
const CANCEL = 'Cancel'

const PAUSE_CAUSES: ReadonlyArray<[string, string]> = [
  ['hold', 'Legal or administrative hold'],
  ['discovery', 'Discovery / records review'],
  ['restore', 'Restore-reach / follow-up'],
  ['exit', 'Exit / handoff review'],
]

const HOLD_SCOPE_KINDS: ReadonlyArray<[string, string]> = [
  ['tenant', 'Whole campus (tenant)'],
  ['card', 'Specific card'],
  ['report', 'Specific report'],
  ['person', 'Specific reporter / person reference'],
]

const REFUSED: Record<number, string> = {
  401: 'Your operator session ended. Sign in again before acting.',
  403: 'This seat is not authorized for that retention action (or a second distinct operator is required).',
  404: 'That retention record is not readable from this seat.',
  409: 'That retention action conflicts with the current state. Refresh and review before acting again.',
  422: 'Check the entered values and provide a single-line visible reason before acting.',
}

const WEIGHT = {
  propose: 'Records a pending retention schedule proposal in your name. A second distinct authorized operator must co-sign before it takes effect.',
  coSign: 'Co-signs this proposal and immediately establishes or supersedes the campus retention schedule in both operators’ names.',
  refuse: 'Permanently refuses this pending proposal and seals your reason on the audit chain.',
  revoke: 'Withdraws this pending proposal without changing the active retention schedule.',
  placeHold: 'Places a legal hold that blocks automated content shredding for covered records until lifted.',
  liftHold: 'Lifts this legal hold and seals your reason. Protected shielded records remain preserved.',
  pauseClock: 'Manually pauses this report retention clock. Manual pauses are never auto-resumed by the worker.',
  resumeClock: 'Resumes manual pause(s) on this report retention clock and extends expiry by the paused span.',
}

export type Seat = { handle: string; display_name?: string }

export type RetentionPolicy = {
  policy_id: string
  data_class: string
  policy_ref: string
  retention_seconds: number
  established_by: string
  established_at: string
  superseded_at: string | null
  superseded_by: string | null
  co_signed_by: string | null
  proposal_id: string | null
}

export type RetentionPolicyProposal = {
  proposal_id: string
  data_class: string
  policy_ref: string
  retention_seconds: number
  action_commitment: string
  state: string
  proposed_by: string
  proposal_reason: string
  proposed_at: string
  ttl_seconds: number
  expires_at: string
  co_signed_by: string | null
  co_sign_reason: string | null
  co_signed_at: string | null
  decided_by: string | null
  decision_reason: string | null
  decided_at: string | null
  resulting_policy_id: string | null
}

export type LegalHoldScope =
  | { kind: 'tenant' }
  | { kind: 'card'; card_id: string }
  | { kind: 'report'; report_id: string }
  | { kind: 'person'; person_ref?: string; person_ref_redacted?: boolean }
  | { kind: 'unknown' }

export type LegalHoldItem = {
  hold_id: string
  scope: LegalHoldScope
  placed_by: string
  placed_at: string
  lifted_at: string | null
}

export type OpenRetentionPause = {
  pause_id: string
  cause: string
  paused_by: string | null
  paused_at: string
  is_worker_pause: boolean
}

export type RetentionClockItem = {
  clock_id: string
  card_id: string | null
  report_id: string | null
  subject_ref: string
  data_class: string
  policy_ref: string
  state: string
  expires_at: string
  shredded?: boolean
  open_pauses: OpenRetentionPause[]
}

export type RetentionListing = {
  active_policy: RetentionPolicy | null
  policy_history: RetentionPolicy[]
  pending_proposals: RetentionPolicyProposal[]
  legal_holds: LegalHoldItem[]
  clocks: RetentionClockItem[]
  can_manage_policy: boolean
  can_manage_holds: boolean
}

type ActFn = (
  url: string,
  body: unknown,
  done: string,
  answer: (r: Response) => Response,
) => Promise<boolean>

type Named = { act: string; name: string; description?: string }

type RectBox = { left: number; top: number; right: number; bottom: number }
type FormerCancelRect = { box: RectBox; at: number }

type ConfirmPointerAct = {
  pointerId: number | null
  pointerType: string
  blocked: boolean
  endedAt: number | null
  x: number
  y: number
}

const by = (seat: Seat) => seat.display_name || seat.handle

function isObject(v: unknown): v is Record<string, unknown> {
  return v !== null && typeof v === 'object' && !Array.isArray(v)
}

function isNonEmptyStr(v: unknown): v is string {
  return typeof v === 'string' && v.length > 0
}

function isNullableStr(v: unknown): v is string | null {
  return v === null || typeof v === 'string'
}

function isIsoDate(v: unknown): v is string {
  return typeof v === 'string' && v.length > 0 && !Number.isNaN(Date.parse(v))
}

function isNullableIsoDate(v: unknown): v is string | null {
  return v === null || isIsoDate(v)
}

function isBoundedInt(v: unknown, min: number, max: number): v is number {
  return typeof v === 'number' && Number.isInteger(v) && Number.isSafeInteger(v) && v >= min && v <= max
}

function isPolicy(v: unknown): v is RetentionPolicy {
  if (!isObject(v)) return false
  return isNonEmptyStr(v.policy_id)
    && isNonEmptyStr(v.data_class)
    && isNonEmptyStr(v.policy_ref)
    && isBoundedInt(v.retention_seconds, MIN_RETENTION_SECONDS, MAX_RETENTION_SECONDS)
    && isNonEmptyStr(v.established_by)
    && isIsoDate(v.established_at)
    && (v.superseded_at === undefined || isNullableIsoDate(v.superseded_at))
    && (v.superseded_by === undefined || isNullableStr(v.superseded_by))
    && (v.co_signed_by === undefined || isNullableStr(v.co_signed_by))
    && (v.proposal_id === undefined || isNullableStr(v.proposal_id))
}

function isProposal(v: unknown): v is RetentionPolicyProposal {
  if (!isObject(v)) return false
  return isNonEmptyStr(v.proposal_id)
    && isNonEmptyStr(v.data_class)
    && isNonEmptyStr(v.policy_ref)
    && isBoundedInt(v.retention_seconds, MIN_RETENTION_SECONDS, MAX_RETENTION_SECONDS)
    && typeof v.action_commitment === 'string'
    && COMMITMENT_HEX_RE.test(v.action_commitment)
    && isNonEmptyStr(v.state)
    && isNonEmptyStr(v.proposed_by)
    && typeof v.proposal_reason === 'string'
    && isIsoDate(v.proposed_at)
    && isBoundedInt(v.ttl_seconds, MIN_TTL_SECONDS, MAX_TTL_SECONDS)
    && isIsoDate(v.expires_at)
    && (v.co_signed_by === undefined || isNullableStr(v.co_signed_by))
    && (v.co_sign_reason === undefined || isNullableStr(v.co_sign_reason))
    && (v.co_signed_at === undefined || isNullableIsoDate(v.co_signed_at))
    && (v.decided_by === undefined || isNullableStr(v.decided_by))
    && (v.decision_reason === undefined || isNullableStr(v.decision_reason))
    && (v.decided_at === undefined || isNullableIsoDate(v.decided_at))
    && (v.resulting_policy_id === undefined || isNullableStr(v.resulting_policy_id))
}

function isValidHoldScope(v: unknown): v is LegalHoldScope {
  if (!isObject(v) || typeof v.kind !== 'string') return false
  if (v.kind === 'tenant' || v.kind === 'unknown') return true
  if (v.kind === 'card') return isNonEmptyStr(v.card_id)
  if (v.kind === 'report') return isNonEmptyStr(v.report_id)
  if (v.kind === 'person') {
    if (v.person_ref_redacted === true) {
      return v.person_ref === undefined
    }
    if (v.person_ref_redacted === false) {
      return isNonEmptyStr(v.person_ref)
    }
    return false
  }
  return false
}

function isLegalHold(v: unknown): v is LegalHoldItem {
  if (!isObject(v)) return false
  return isNonEmptyStr(v.hold_id)
    && isValidHoldScope(v.scope)
    && isNonEmptyStr(v.placed_by)
    && isIsoDate(v.placed_at)
    && isNullableIsoDate(v.lifted_at)
}

function isOpenPause(v: unknown): v is OpenRetentionPause {
  if (!isObject(v)) return false
  return isNonEmptyStr(v.pause_id)
    && isNonEmptyStr(v.cause)
    && isIsoDate(v.paused_at)
    && typeof v.is_worker_pause === 'boolean'
    && isNullableStr(v.paused_by)
}

function isClock(v: unknown): v is RetentionClockItem {
  if (!isObject(v)) return false
  return isNonEmptyStr(v.clock_id)
    && (v.card_id === null || isNonEmptyStr(v.card_id))
    && (v.report_id === null || isNonEmptyStr(v.report_id))
    && isNonEmptyStr(v.subject_ref)
    && isNonEmptyStr(v.data_class)
    && isNonEmptyStr(v.policy_ref)
    && isNonEmptyStr(v.state)
    && isIsoDate(v.expires_at)
    && (v.shredded === undefined || typeof v.shredded === 'boolean')
    && Array.isArray(v.open_pauses)
    && v.open_pauses.every(isOpenPause)
}

function validListing(v: unknown): v is RetentionListing {
  if (!isObject(v)) return false
  return (v.active_policy === null || isPolicy(v.active_policy))
    && Array.isArray(v.policy_history)
    && v.policy_history.every(isPolicy)
    && Array.isArray(v.pending_proposals)
    && v.pending_proposals.every(isProposal)
    && Array.isArray(v.legal_holds)
    && v.legal_holds.every(isLegalHold)
    && Array.isArray(v.clocks)
    && v.clocks.every(isClock)
    && typeof v.can_manage_policy === 'boolean'
    && typeof v.can_manage_holds === 'boolean'
}

function formatDuration(seconds: number): string {
  if (seconds % 86400 === 0) {
    const days = seconds / 86400
    return `${days} ${days === 1 ? 'day' : 'days'} (${seconds}s)`
  }
  if (seconds % 3600 === 0) {
    const hours = seconds / 3600
    return `${hours} ${hours === 1 ? 'hour' : 'hours'} (${seconds}s)`
  }
  return `${seconds}s`
}

function formatScope(scope: LegalHoldScope): string {
  if (scope.kind === 'tenant') return 'Campus-wide hold (tenant)'
  if (scope.kind === 'card') return `Card hold (${scope.card_id})`
  if (scope.kind === 'report') return `Report hold (${scope.report_id})`
  if (scope.kind === 'person') {
    if (scope.person_ref_redacted !== false || !scope.person_ref) {
      return 'Person hold (identifier redacted to shield seats)'
    }
    return `Person hold (${scope.person_ref})`
  }
  return 'Unrecognized hold scope (fail-closed)'
}

function parsePositiveInt(raw: string, min: number, max: number): number | null {
  if (!/^\d+$/.test(raw)) return null
  const n = Number(raw)
  if (!Number.isSafeInteger(n) || n < min || n > max) return null
  return n
}

function isSameSeat(a: string, b: string): boolean {
  return a.normalize('NFKC').toLowerCase() === b.normalize('NFKC').toLowerCase()
}

function isNodeContained(root: Node | null, target: unknown): boolean {
  return Boolean(root && target instanceof Node && root.contains(target))
}

function isSecondaryPointer(
  ev: { isPrimary?: boolean; button?: number; pointerId?: number; pointerType?: string },
  activeId: number | null,
  checkMousePrimaryButton = false,
): boolean {
  if (ev.isPrimary === false) return true
  if (activeId !== null && typeof ev.pointerId === 'number' && ev.pointerId !== activeId) {
    return true
  }
  if (checkMousePrimaryButton && ev.pointerType === 'mouse' && typeof ev.button === 'number' && ev.button !== 0) {
    return true
  }
  return false
}

function sameRect(a: RectBox, b: RectBox, tol = 0.5): boolean {
  return Math.abs(a.left - b.left) <= tol
    && Math.abs(a.top - b.top) <= tol
    && Math.abs(a.right - b.right) <= tol
    && Math.abs(a.bottom - b.bottom) <= tol
}

function cancelVacatedTerritory(prev: RectBox, next: RectBox): boolean {
  return next.left > prev.left + CANCEL_SHIFT_MIN_PX
    || next.right < prev.right - CANCEL_SHIFT_MIN_PX
    || next.top > prev.top + CANCEL_SHIFT_MIN_PX
    || next.bottom < prev.bottom - CANCEL_SHIFT_MIN_PX
}

function rectsOverlap(a: RectBox, b: RectBox): boolean {
  return a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top
}

function readRectBox(el: HTMLElement | null): RectBox | null {
  if (!el) return null
  const r = el.getBoundingClientRect()
  if (r.width <= 0 && r.height <= 0) return null
  return { left: r.left, top: r.top, right: r.right, bottom: r.bottom }
}

/** Shared hardened hold + accessible `.confirmstep` ceremony (`HOLD_MS = 900`). */
function HoldToSign({
  ready,
  sending,
  draftKey,
  label,
  small,
  weight,
  named,
  onCommit,
}: {
  ready: boolean
  sending: boolean
  draftKey?: string
  label: string
  small: string
  weight: string
  named?: Named
  onCommit: () => Promise<boolean>
}) {
  const weightId = useId()
  const [holding, setHolding] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [localSending, setLocalSending] = useState(false)
  const busy = sending || localSending

  const confirmingRef = useRef(false)
  const inFlight = useRef(false)
  const sendingRef = useRef(busy)
  sendingRef.current = busy
  const readyRef = useRef(ready)
  readyRef.current = ready
  const onCommitRef = useRef(onCommit)
  onCommitRef.current = onCommit

  // Synchronous render-phase draftKey tracking (P0-4)
  const draftKeyRef = useRef(draftKey)
  draftKeyRef.current = draftKey
  const armedDraftKeyRef = useRef<string | undefined>(undefined)
  const lastDraft = useRef(draftKey)

  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const holdSource = useRef<'pointer' | 'key' | null>(null)
  const activePointerId = useRef<number | null>(null)
  const activePointerType = useRef<string>('mouse')
  const activeHoldCleanupRef = useRef<(() => void) | null>(null)
  const held = useRef(false)
  const heldExpiresAtRef = useRef(0)
  const awaitingPointerReleaseRef = useRef(false)
  const commitWatcherArmedAtRef = useRef(0)
  const commitReleaseCleanupRef = useRef<(() => void) | null>(null)

  const confirmReadyAtRef = useRef(0)
  const openTapPointRef = useRef<{ x: number; y: number } | null>(null)
  const reflowStaleAimRef = useRef(false)
  const confirmPointerActRef = useRef<ConfirmPointerAct | null>(null)
  const cancelPrevRectsRef = useRef<FormerCancelRect[]>([])
  const cancelLastRectRef = useRef<RectBox | null>(null)
  const confirmLastRectRef = useRef<RectBox | null>(null)
  const lastResizeBurstAtRef = useRef(0)
  const cancelShiftReadyAtRef = useRef(0)
  const tabFocusPendingRef = useRef(false)
  const confirmKeyboardFocusedRef = useRef(false)
  const confirmKeyActivatedRef = useRef(false)
  const suppressClickUntilRef = useRef(0)

  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const confirmBtnRef = useRef<HTMLButtonElement | null>(null)
  const cancelBtnRef = useRef<HTMLButtonElement | null>(null)
  const returnFocus = useRef(false)

  const clearActiveHoldListeners = useCallback(() => {
    const cleanup = activeHoldCleanupRef.current
    activeHoldCleanupRef.current = null
    if (cleanup) cleanup()
  }, [])

  const clearCommitReleaseWatcher = useCallback(() => {
    awaitingPointerReleaseRef.current = false
    commitWatcherArmedAtRef.current = 0
    const cleanup = commitReleaseCleanupRef.current
    commitReleaseCleanupRef.current = null
    if (cleanup) cleanup()
  }, [])

  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    holdSource.current = null
    activePointerId.current = null
    clearActiveHoldListeners()
    setHolding(false)
  }, [clearActiveHoldListeners])

  const armCommitReleaseWatcher = useCallback((committedPointerId: number | null, fromAbort = false) => {
    clearCommitReleaseWatcher()
    awaitingPointerReleaseRef.current = true
    commitWatcherArmedAtRef.current = Date.now()
    held.current = true
    heldExpiresAtRef.current = 0

    const onCommitPointerUp = (ev: PointerEvent) => {
      if (isSecondaryPointer(ev, committedPointerId, true)) return
      clearCommitReleaseWatcher()
      suppressClickUntilRef.current = 0
      const btn = control.current
      const willFireTrailingClick = Boolean(
        btn
        && !btn.disabled
        && !inFlight.current
        && !sendingRef.current
        && isNodeContained(btn, ev.target),
      )
      if (willFireTrailingClick) {
        held.current = true
        heldExpiresAtRef.current = Date.now() + CONFIRM_DWELL_MS
      } else {
        held.current = false
        heldExpiresAtRef.current = 0
      }
    }

    const onCommitPointerCancel = (ev: PointerEvent) => {
      if (isSecondaryPointer(ev, committedPointerId)) return
      clearCommitReleaseWatcher()
      suppressClickUntilRef.current = 0
      held.current = false
      heldExpiresAtRef.current = 0
    }

    const onCommitAbort = () => {
      clearCommitReleaseWatcher()
      suppressClickUntilRef.current = 0
      held.current = false
      heldExpiresAtRef.current = 0
    }

    const onCommitVisibility = () => {
      if (document.hidden || document.visibilityState === 'hidden') {
        onCommitAbort()
      }
    }

    window.addEventListener('pointerup', onCommitPointerUp, { capture: true })
    window.addEventListener('pointercancel', onCommitPointerCancel, { capture: true })
    if (!fromAbort) window.addEventListener('blur', onCommitAbort)
    document.addEventListener('visibilitychange', onCommitVisibility)
    window.addEventListener('pagehide', onCommitAbort)
    if (!fromAbort) window.addEventListener('popstate', onCommitAbort)

    commitReleaseCleanupRef.current = () => {
      window.removeEventListener('pointerup', onCommitPointerUp, { capture: true })
      window.removeEventListener('pointercancel', onCommitPointerCancel, { capture: true })
      if (!fromAbort) window.removeEventListener('blur', onCommitAbort)
      document.removeEventListener('visibilitychange', onCommitVisibility)
      window.removeEventListener('pagehide', onCommitAbort)
      if (!fromAbort) window.removeEventListener('popstate', onCommitAbort)
    }
  }, [clearCommitReleaseWatcher])

  const cancelHold = useCallback(() => {
    clearCommitReleaseWatcher()
    held.current = false
    heldExpiresAtRef.current = 0
    stop()
  }, [clearCommitReleaseWatcher, stop])

  const abortHold = useCallback((watchRelease = false) => {
    const wasPointerHolding = timer.current !== null && holdSource.current === 'pointer'
    const pid = activePointerId.current
    clearCommitReleaseWatcher()
    held.current = false
    heldExpiresAtRef.current = 0
    stop()
    if (wasPointerHolding && watchRelease) {
      armCommitReleaseWatcher(pid, true)
      suppressClickUntilRef.current = Date.now() + CONFIRM_DWELL_MS
    }
  }, [clearCommitReleaseWatcher, stop, armCommitReleaseWatcher])

  const armActiveHoldListeners = useCallback((source: 'pointer' | 'key') => {
    clearActiveHoldListeners()
    const onHideCancel = () => {
      suppressClickUntilRef.current = 0
      cancelHold()
    }
    const onVisibility = () => {
      if (document.hidden || document.visibilityState === 'hidden') {
        onHideCancel()
      }
    }
    const onAbortWithRelease = () => {
      abortHold(true)
    }
    window.addEventListener('blur', onHideCancel)
    document.addEventListener('visibilitychange', onVisibility)
    window.addEventListener('pagehide', onHideCancel)
    window.addEventListener('popstate', onAbortWithRelease)
    window.addEventListener('scroll', onAbortWithRelease, { capture: true })
    window.addEventListener('resize', onAbortWithRelease)
    const vv = window.visualViewport
    if (vv) {
      vv.addEventListener('resize', onAbortWithRelease)
      vv.addEventListener('scroll', onAbortWithRelease)
    }

    let onWinPointerUp: ((ev: PointerEvent) => void) | null = null
    let onWinPointerCancel: ((ev: PointerEvent) => void) | null = null
    let onWinPointerMove: ((ev: PointerEvent) => void) | null = null
    if (source === 'pointer') {
      onWinPointerUp = (ev: PointerEvent) => {
        if (isSecondaryPointer(ev, activePointerId.current, true)) return
        if (holdSource.current === 'pointer') stop()
      }
      onWinPointerCancel = (ev: PointerEvent) => {
        if (isSecondaryPointer(ev, activePointerId.current)) return
        if (holdSource.current === 'pointer') cancelHold()
      }
      onWinPointerMove = (ev: PointerEvent) => {
        if (isSecondaryPointer(ev, activePointerId.current)) return
        if (holdSource.current !== 'pointer') return
        const rect = readRectBox(control.current)
        if (!rect) return
        const slop = activePointerType.current === 'touch' ? TOUCH_HOLD_SLOP_PX : 0
        if (
          ev.clientX < rect.left - slop
          || ev.clientX > rect.right + slop
          || ev.clientY < rect.top - slop
          || ev.clientY > rect.bottom + slop
        ) {
          cancelHold()
        }
      }
      window.addEventListener('pointerup', onWinPointerUp, { capture: true })
      window.addEventListener('pointercancel', onWinPointerCancel, { capture: true })
      window.addEventListener('pointermove', onWinPointerMove, { capture: true })
    }

    activeHoldCleanupRef.current = () => {
      window.removeEventListener('blur', onHideCancel)
      document.removeEventListener('visibilitychange', onVisibility)
      window.removeEventListener('pagehide', onHideCancel)
      window.removeEventListener('popstate', onAbortWithRelease)
      window.removeEventListener('scroll', onAbortWithRelease, { capture: true })
      window.removeEventListener('resize', onAbortWithRelease)
      if (vv) {
        vv.removeEventListener('resize', onAbortWithRelease)
        vv.removeEventListener('scroll', onAbortWithRelease)
      }
      if (onWinPointerUp) {
        window.removeEventListener('pointerup', onWinPointerUp, { capture: true })
      }
      if (onWinPointerCancel) {
        window.removeEventListener('pointercancel', onWinPointerCancel, { capture: true })
      }
      if (onWinPointerMove) {
        window.removeEventListener('pointermove', onWinPointerMove, { capture: true })
      }
    }
  }, [clearActiveHoldListeners, cancelHold, abortHold, stop])

  const close = useCallback((dismissed: boolean) => {
    confirmingRef.current = false
    confirmReadyAtRef.current = 0
    openTapPointRef.current = null
    reflowStaleAimRef.current = false
    confirmPointerActRef.current = null
    cancelPrevRectsRef.current = []
    cancelLastRectRef.current = null
    confirmLastRectRef.current = null
    lastResizeBurstAtRef.current = 0
    cancelShiftReadyAtRef.current = 0
    tabFocusPendingRef.current = false
    confirmKeyboardFocusedRef.current = false
    confirmKeyActivatedRef.current = false
    setConfirming(false)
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
  }, [])

  const recordCancelRect = useCallback(() => {
    const box = readRectBox(cancelBtnRef.current)
    const confirmBox = readRectBox(confirmBtnRef.current)
    if (!box) return
    const prev = cancelLastRectRef.current
    if (!prev) {
      cancelLastRectRef.current = box
      confirmLastRectRef.current = confirmBox
      return
    }
    // P0-R2-3: ignore sub-threshold (<=2px) / non-vacating height-only resizes
    if (!cancelVacatedTerritory(prev, box)) {
      if (confirmBox) confirmLastRectRef.current = confirmBox
      return
    }
    const prevConfirm = confirmLastRectRef.current
    const confirmStationaryAndSeparate = confirmBox !== null
      && prevConfirm !== null
      && sameRect(prevConfirm, confirmBox, CANCEL_SHIFT_MIN_PX)
      && !rectsOverlap(prev, confirmBox)
    const now = Date.now()
    const inBurst = lastResizeBurstAtRef.current > 0
      && now - lastResizeBurstAtRef.current <= CONFIRM_DWELL_MS
    const list = cancelPrevRectsRef.current
    if (!confirmStationaryAndSeparate) {
      if (inBurst && list.length > 0) {
        // Deduplicate continuous drag-resize bursts while preserving the latest vacated box
        list[list.length - 1] = { box: prev, at: now }
      } else {
        list.push({ box: prev, at: now })
        if (list.length > 16) list.shift()
      }
      cancelShiftReadyAtRef.current = now + CONFIRM_DWELL_MS
      lastResizeBurstAtRef.current = now
    }
    cancelLastRectRef.current = box
    if (confirmBox) confirmLastRectRef.current = confirmBox
  }, [])

  const inFormerCancelRect = useCallback((x: number, y: number): boolean => {
    const list = cancelPrevRectsRef.current
    if (list.length === 0) return false
    const now = Date.now()
    let write = 0
    for (let i = 0; i < list.length; i += 1) {
      if (now - list[i].at < CANCEL_RECT_TTL_MS) {
        list[write] = list[i]
        write += 1
      }
    }
    list.length = write
    if (list.length === 0) return false
    const currentCancel = readRectBox(cancelBtnRef.current)
    for (const { box } of list) {
      if (currentCancel && sameRect(box, currentCancel, CANCEL_SHIFT_MIN_PX)) continue
      if (
        x >= box.left - CANCEL_RECT_SLOP_PX
        && x <= box.right + CANCEL_RECT_SLOP_PX
        && y >= box.top - CANCEL_RECT_SLOP_PX
        && y <= box.bottom + CANCEL_RECT_SLOP_PX
      ) {
        return true
      }
    }
    return false
  }, [])

  // Deterministic unmount cleanup for active-hold timer, active-hold listeners,
  // and post-commit pointer-release watcher.
  useEffect(() => () => {
    cancelHold()
  }, [cancelHold])

  // P0-5: track Cancel rect history across resizes & capture-phase scrolls while confirming,
  // and dismiss confirming step on window blur / hidden tab / navigation.
  useEffect(() => {
    if (!confirming) return
    recordCancelRect()
    const onLayoutShift = () => { recordCancelRect() }
    const onConfirmAbort = () => {
      confirmPointerActRef.current = null
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onConfirmVisibility = () => {
      if (document.hidden || document.visibilityState === 'hidden') {
        onConfirmAbort()
      }
    }
    window.addEventListener('resize', onLayoutShift)
    window.addEventListener('scroll', onLayoutShift, { capture: true })
    window.addEventListener('blur', onConfirmAbort)
    document.addEventListener('visibilitychange', onConfirmVisibility)
    window.addEventListener('pagehide', onConfirmAbort)
    window.addEventListener('popstate', onConfirmAbort)
    return () => {
      window.removeEventListener('resize', onLayoutShift)
      window.removeEventListener('scroll', onLayoutShift, { capture: true })
      window.removeEventListener('blur', onConfirmAbort)
      document.removeEventListener('visibilitychange', onConfirmVisibility)
      window.removeEventListener('pagehide', onConfirmAbort)
      window.removeEventListener('popstate', onConfirmAbort)
    }
  }, [confirming, recordCancelRect, close])

  useEffect(() => {
    if (!ready) {
      stop()
      confirmPointerActRef.current = null
      if (!inFlight.current && !sendingRef.current) {
        if (!awaitingPointerReleaseRef.current) {
          held.current = false
          heldExpiresAtRef.current = 0
        }
        close(false)
      }
    }
  }, [ready, stop, close])

  useEffect(() => {
    if (busy) {
      stop()
      confirmPointerActRef.current = null
    }
  }, [busy, stop])

  // P0-4: synchronous layout-phase draftKey abort/close (never wipes pointer-commit release watcher)
  useLayoutEffect(() => {
    if (lastDraft.current !== draftKey) {
      lastDraft.current = draftKey
      stop()
      confirmPointerActRef.current = null
      if (!inFlight.current && !sendingRef.current) {
        if (!awaitingPointerReleaseRef.current) {
          held.current = false
          heldExpiresAtRef.current = 0
        }
        close(false)
      }
    }
  }, [draftKey, stop, close])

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
    if (inFlight.current || sendingRef.current) return false
    inFlight.current = true
    setLocalSending(true)
    try {
      return await onCommitRef.current()
    } finally {
      inFlight.current = false
      setLocalSending(false)
    }
  }

  const commit = () => {
    const source = holdSource.current
    const committedPointerId = activePointerId.current
    const armed = armedDraftKeyRef.current
    stop()
    if (confirmingRef.current) close(false)
    if (
      armed !== draftKeyRef.current
      || !readyRef.current
      || inFlight.current
      || sendingRef.current
      || document.hidden
      || document.visibilityState === 'hidden'
    ) {
      return
    }
    if (source === 'pointer') {
      armCommitReleaseWatcher(committedPointerId)
    }
    void send()
  }

  function start(source: 'pointer' | 'key', pointerId: number | null, pointerType = 'mouse') {
    if (!readyRef.current || inFlight.current || sendingRef.current || timer.current !== null) {
      return
    }
    if (document.hidden || document.visibilityState === 'hidden') return
    clearCommitReleaseWatcher()
    held.current = false
    heldExpiresAtRef.current = 0
    suppressClickUntilRef.current = 0
    holdSource.current = source
    activePointerId.current = pointerId
    activePointerType.current = pointerType
    armedDraftKeyRef.current = draftKeyRef.current
    armActiveHoldListeners(source)
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
  }

  function openStep(tapPoint: { x: number; y: number } | null) {
    // P0-4: opening confirmstep unconditionally aborts any active hold timer
    if (timer.current !== null) stop()
    if (!readyRef.current || confirmingRef.current || inFlight.current || sendingRef.current) {
      return
    }
    confirmingRef.current = true
    armedDraftKeyRef.current = draftKeyRef.current
    confirmPointerActRef.current = null
    cancelPrevRectsRef.current = []
    cancelLastRectRef.current = null
    confirmLastRectRef.current = null
    lastResizeBurstAtRef.current = 0
    cancelShiftReadyAtRef.current = 0
    tabFocusPendingRef.current = false
    confirmKeyboardFocusedRef.current = false
    confirmKeyActivatedRef.current = false
    if (tapPoint !== null) {
      openTapPointRef.current = tapPoint
      confirmReadyAtRef.current = Date.now() + CONFIRM_DWELL_MS
      reflowStaleAimRef.current = true
    } else {
      openTapPointRef.current = null
      confirmReadyAtRef.current = 0
      reflowStaleAimRef.current = false
    }
    setConfirming(true)
  }

  function isPointerConfirmBlocked(x: number, y: number): boolean {
    if (confirmReadyAtRef.current > 0 && Date.now() < confirmReadyAtRef.current) {
      return true
    }
    const pt = openTapPointRef.current
    if (pt !== null && reflowStaleAimRef.current) {
      if (Math.hypot(x - pt.x, y - pt.y) <= CONFIRM_SAME_SPOT_PX) {
        return true
      }
    }
    if (inFormerCancelRect(x, y)) return true
    return false
  }

  async function confirm() {
    if (
      armedDraftKeyRef.current !== draftKeyRef.current
      || !readyRef.current
      || inFlight.current
      || sendingRef.current
    ) {
      return
    }
    let accepted = false
    try {
      accepted = await send()
    } finally {
      if (accepted) {
        if (confirmingRef.current) close(false)
        else returnFocus.current = false
      } else if (confirmingRef.current) {
        const at = document.activeElement
        const stillHere = !at || at === document.body || isNodeContained(stepRef.current, at)
        close(stillHere)
      }
    }
  }

  const confirmId = named ? `${named.act}-confirm` : undefined
  const cancelId = named ? `${named.act}-cancel` : undefined
  const describedBy = named?.description ? `${named.description} ${weightId}` : weightId

  return (
    <div className="actrow">
      <button
        type="button"
        ref={control}
        id={named?.act}
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready || busy}
        aria-labelledby={named ? `${named.name} ${named.act}` : undefined}
        aria-describedby={describedBy}
        onPointerDown={(ev) => {
          if (ev.isPrimary === false) return
          if (ev.pointerType !== 'touch' && ev.button !== 0) return
          const pointerId = typeof ev.pointerId === 'number' ? ev.pointerId : null
          if (activePointerId.current !== null && pointerId !== null && activePointerId.current !== pointerId) return
          start('pointer', pointerId, ev.pointerType || 'mouse')
        }}
        onPointerUp={(ev) => {
          if (isSecondaryPointer(ev, activePointerId.current, true)) return
          if (holdSource.current === 'pointer') stop()
        }}
        onPointerLeave={(ev) => {
          if (isSecondaryPointer(ev, activePointerId.current)) return
          if (holdSource.current === 'pointer') cancelHold()
        }}
        onPointerCancel={(ev) => {
          if (isSecondaryPointer(ev, activePointerId.current)) return
          if (holdSource.current === 'pointer') cancelHold()
        }}
        onContextMenu={() => {
          confirmPointerActRef.current = null
          // P1-R2-2 & R2-F4: suppress trailing click after long-press context menu
          // and keep pointer-release watcher armed when aborting an active pointer hold.
          if (timer.current !== null && holdSource.current === 'pointer') {
            abortHold(true)
          } else {
            suppressClickUntilRef.current = Date.now() + CONFIRM_DWELL_MS
            cancelHold()
          }
        }}
        onClick={(ev) => {
          if (awaitingPointerReleaseRef.current) {
            const elapsed = Date.now() - commitWatcherArmedAtRef.current
            clearCommitReleaseWatcher()
            held.current = false
            heldExpiresAtRef.current = 0
            suppressClickUntilRef.current = 0
            if (elapsed <= CONFIRM_DWELL_MS) return
          }
          if (held.current) {
            const fresh = heldExpiresAtRef.current === 0 || Date.now() <= heldExpiresAtRef.current
            held.current = false
            heldExpiresAtRef.current = 0
            if (fresh) return
          }
          if (Date.now() < suppressClickUntilRef.current) {
            return
          }
          // P0-R2-2: never treat unknown-origin (0, 0) click as keyboard activation;
          // genuine Enter opens via onKeyDown -> openStep(null), while click arms dwell + stale-aim.
          openStep({ x: ev.clientX, y: ev.clientY })
        }}
        onKeyDown={(ev) => {
          if (
            ev.key === 'Enter'
            && !ev.ctrlKey && !ev.altKey && !ev.metaKey && !ev.shiftKey
          ) {
            ev.preventDefault()
            clearCommitReleaseWatcher()
            held.current = false
            heldExpiresAtRef.current = 0
            suppressClickUntilRef.current = 0
            if (!ev.repeat) openStep(null)
          }
          if (
            ev.key === ' '
            && !ev.repeat
            && !ev.ctrlKey && !ev.altKey && !ev.metaKey && !ev.shiftKey
          ) {
            ev.preventDefault()
            start('key', null)
          }
        }}
        onKeyUp={(ev) => {
          if (ev.key === ' ' && holdSource.current === 'key') stop()
        }}
        onBlur={() => {
          if (timer.current !== null) {
            abortHold(true)
          } else {
            stop()
          }
        }}
      >
        {label}
        <small>{small}</small>
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      <span className="wnote" id={weightId}>{weight}</span>
      {confirming && (
        <div
          role="group"
          aria-label={named ? undefined : CONFIRM(label)}
          aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
          aria-describedby={describedBy}
          tabIndex={-1}
          ref={stepRef}
          className="confirmstep"
          onPointerDown={() => {
            tabFocusPendingRef.current = false
          }}
          onMouseDown={() => {
            tabFocusPendingRef.current = false
          }}
          onPointerMove={(ev) => {
            const now = Date.now()
            if (now < confirmReadyAtRef.current) return
            const pt = openTapPointRef.current
            const clearedOpenTap = !pt
              || Math.hypot(ev.clientX - pt.x, ev.clientY - pt.y) > CONFIRM_SAME_SPOT_PX
            if (clearedOpenTap && !inFormerCancelRect(ev.clientX, ev.clientY)) {
              reflowStaleAimRef.current = false
              if (now >= cancelShiftReadyAtRef.current) {
                cancelPrevRectsRef.current = []
              }
            }
          }}
          onContextMenu={() => {
            confirmPointerActRef.current = null
          }}
          onKeyDown={(ev) => {
            // P1-R2-1: one-shot Tab focus flag only (never Arrow*, Enter, or Space)
            if (ev.key === 'Tab' && !ev.ctrlKey && !ev.altKey && !ev.metaKey) {
              tabFocusPendingRef.current = true
            }
            if (ev.key === 'Escape') {
              ev.preventDefault()
              if (!inFlight.current && !sendingRef.current) close(true)
            }
          }}
          onBlur={(ev) => {
            const next: unknown = ev.relatedTarget
            if (!next) {
              if (inFlight.current || sendingRef.current) return
              close(false)
              return
            }
            if (!isNodeContained(stepRef.current, next) && !inFlight.current && !sendingRef.current) {
              close(false)
            }
          }}
        >
          <small>{small}</small>{' '}
          <button
            type="button"
            className="fill"
            ref={confirmBtnRef}
            id={confirmId}
            aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
            aria-describedby={describedBy}
            disabled={!ready || busy}
            onPointerDown={(ev) => {
              if (ev.isPrimary === false) return
              if (ev.pointerType !== 'touch' && ev.button !== 0) return
              tabFocusPendingRef.current = false
              confirmKeyboardFocusedRef.current = false
              confirmKeyActivatedRef.current = false
              recordCancelRect()
              const blocked = isPointerConfirmBlocked(ev.clientX, ev.clientY)
              confirmPointerActRef.current = {
                pointerId: typeof ev.pointerId === 'number' ? ev.pointerId : null,
                pointerType: ev.pointerType || 'mouse',
                blocked,
                endedAt: null,
                x: ev.clientX,
                y: ev.clientY,
              }
            }}
            onPointerUp={(ev) => {
              const cur = confirmPointerActRef.current
              if (!cur) return
              if (cur.pointerId !== null && typeof ev.pointerId === 'number' && ev.pointerId !== cur.pointerId) {
                return
              }
              cur.endedAt = Date.now()
            }}
            onPointerCancel={() => {
              confirmPointerActRef.current = null
            }}
            onMouseDown={(ev) => {
              // Ignore compat mousedown while a tracked pointer act is live (>50ms WebKit gap)
              const cur = confirmPointerActRef.current
              if (cur && (cur.endedAt === null || Date.now() - cur.endedAt <= CONFIRM_DWELL_MS)) {
                return
              }
              if (ev.button !== 0) return
              tabFocusPendingRef.current = false
              confirmKeyboardFocusedRef.current = false
              confirmKeyActivatedRef.current = false
              recordCancelRect()
              const blocked = isPointerConfirmBlocked(ev.clientX, ev.clientY)
              confirmPointerActRef.current = {
                pointerId: null,
                pointerType: 'mouse',
                blocked,
                endedAt: null,
                x: ev.clientX,
                y: ev.clientY,
              }
            }}
            onKeyDown={(ev) => {
              if (
                (ev.key === 'Enter' || ev.key === ' ')
                && !ev.repeat
                && !ev.ctrlKey && !ev.altKey && !ev.metaKey && !ev.shiftKey
              ) {
                confirmKeyActivatedRef.current = true
              } else {
                confirmKeyActivatedRef.current = false
              }
            }}
            onFocus={() => {
              // P1-R2-1: consume one-shot Tab focus flag; hesitant touch / Arrow* never clears guards
              const fromTab = tabFocusPendingRef.current
              tabFocusPendingRef.current = false
              const cur = confirmPointerActRef.current
              const pointerLive = cur !== null
                && (cur.endedAt === null || Date.now() - cur.endedAt <= CONFIRM_DWELL_MS)
              if (fromTab && !pointerLive) {
                openTapPointRef.current = null
                reflowStaleAimRef.current = false
                confirmReadyAtRef.current = 0
                cancelPrevRectsRef.current = []
                confirmKeyboardFocusedRef.current = true
              }
            }}
            onBlur={() => {
              confirmKeyboardFocusedRef.current = false
              confirmKeyActivatedRef.current = false
            }}
            onContextMenu={() => {
              confirmPointerActRef.current = null
            }}
            onClick={(ev) => {
              const cur = confirmPointerActRef.current
              const pointerLive = cur !== null
                && (cur.endedAt === null || Date.now() - cur.endedAt <= CONFIRM_DWELL_MS)
              const wasKeyAct = confirmKeyActivatedRef.current
              confirmKeyActivatedRef.current = false
              if (pointerLive && cur) {
                confirmPointerActRef.current = null
                // NEVER clear reflowStaleAimRef or openTapPointRef in the blocked branch!
                if (cur.blocked || isPointerConfirmBlocked(ev.clientX, ev.clientY)) {
                  return
                }
              } else {
                confirmPointerActRef.current = null
                const zeroOrigin = ev.clientX === 0 && ev.clientY === 0
                const keyboardActivated = wasKeyAct || (zeroOrigin && confirmKeyboardFocusedRef.current)
                if (!keyboardActivated) {
                  // P0-R2-2: unknown-origin (0, 0) clicks must stay blocked while
                  // dwell or reflowStaleAimRef is active.
                  if (zeroOrigin) {
                    if (
                      (confirmReadyAtRef.current > 0 && Date.now() < confirmReadyAtRef.current)
                      || reflowStaleAimRef.current
                      || inFormerCancelRect(0, 0)
                    ) {
                      return
                    }
                  } else if (isPointerConfirmBlocked(ev.clientX, ev.clientY)) {
                    return
                  }
                }
              }
              void confirm()
            }}
          >
            {CONFIRM(label)}
          </button>{' '}
          <button
            type="button"
            className="quiet"
            ref={cancelBtnRef}
            id={cancelId}
            aria-labelledby={named && cancelId ? `${named.name} ${cancelId}` : undefined}
            disabled={busy}
            onFocus={() => {
              tabFocusPendingRef.current = false
            }}
            onClick={() => {
              if (!inFlight.current && !sendingRef.current) close(true)
            }}
          >
            {CANCEL}
          </button>
        </div>
      )}
    </div>
  )
}

function ProposePolicyAct({
  seat,
  act,
  onEdit,
}: {
  seat: Seat
  act: ActFn
  onEdit: () => void
}) {
  const baseId = useId()
  const [policyRef, setPolicyRef] = useDraft('retention:propose:policyRef')
  const [durationRaw, setDurationRaw] = useDraft('retention:propose:duration')
  const [ttlRaw, setTtlRaw] = useDraft('retention:propose:ttl')
  const [reason, setReason] = useDraft('retention:propose:reason')
  const answer = useAct(setPolicyRef, setDurationRaw, setTtlRaw, setReason)
  const url = '/api/console/retention/policies/proposals'
  const [sending, once] = useInFlight(url)

  const parsedDuration = parsePositiveInt(
    durationRaw,
    MIN_RETENTION_SECONDS,
    MAX_RETENTION_SECONDS,
  )
  const parsedTtl = ttlRaw === ''
    ? DEFAULT_TTL_SECONDS
    : parsePositiveInt(ttlRaw, MIN_TTL_SECONDS, MAX_TTL_SECONDS)
  const refValid = POLICY_REF_RE.test(policyRef)
  const ready = hasVisibleCharacter(reason) && refValid && parsedDuration !== null && parsedTtl !== null && !sending

  return (
    <div className="escact">
      <div className="esc">
        <label className="reasonlabel" htmlFor={`${baseId}-ref`}>
          Policy reference
        </label>
        <input
          id={`${baseId}-ref`}
          className="reasonin"
          type="text"
          value={policyRef}
          disabled={sending}
          placeholder="e.g. meridian-90d-v2"
          onChange={(e) => { onEdit(); setPolicyRef(e.target.value) }}
        />
        <label className="reasonlabel" htmlFor={`${baseId}-dur`}>
          Retention duration (seconds, 60..315360000)
        </label>
        <input
          id={`${baseId}-dur`}
          className="reasonin"
          type="text"
          inputMode="numeric"
          value={durationRaw}
          disabled={sending}
          placeholder="e.g. 2592000 for 30 days"
          onChange={(e) => { onEdit(); setDurationRaw(e.target.value) }}
        />
        <label className="reasonlabel" htmlFor={`${baseId}-ttl`}>
          Proposal window TTL (seconds, 60..86400; blank = 86400)
        </label>
        <input
          id={`${baseId}-ttl`}
          className="reasonin"
          type="text"
          inputMode="numeric"
          value={ttlRaw}
          disabled={sending}
          placeholder="86400"
          onChange={(e) => { onEdit(); setTtlRaw(e.target.value) }}
        />
        <label className="reasonlabel" htmlFor={`${baseId}-reason`}>
          Why this schedule is proposed (required)
        </label>
        <input
          id={`${baseId}-reason`}
          className="reasonin"
          type="text"
          value={reason}
          disabled={sending}
          onChange={(e) => { onEdit(); setReason(e.target.value) }}
        />
      </div>
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={JSON.stringify([policyRef, durationRaw, ttlRaw, reason])}
        label="Hold to propose schedule"
        small={`proposed by ${by(seat)} · second human required · sealed`}
        weight={WEIGHT.propose}
        onCommit={async () => {
          if (parsedDuration === null || parsedTtl === null) return false
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              {
                policy_ref: policyRef,
                retention_seconds: parsedDuration,
                ttl_seconds: parsedTtl,
                data_class: 'report_content',
                reason,
              },
              `Proposed retention schedule ${policyRef}; awaiting second-human co-signature.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function CoSignProposalAct({
  proposal,
  seat,
  act,
  onEdit,
  nameId,
  metaId,
}: {
  proposal: RetentionPolicyProposal
  seat: Seat
  act: ActFn
  onEdit: () => void
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:cosign:${proposal.proposal_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/policies/proposals/${proposal.proposal_id}/co-sign`
  const [sending, once] = useInFlight(url)
  const ready = hasVisibleCharacter(reason) && !sending

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={inputId}>
        Why you co-sign this proposal (required)
      </label>
      <input
        id={inputId}
        className="reasonin"
        type="text"
        value={reason}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setReason(e.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={JSON.stringify([
          proposal.proposal_id,
          proposal.action_commitment,
          proposal.policy_ref,
          proposal.retention_seconds,
          reason,
        ])}
        label="Hold to co-sign proposal"
        small={`co-signed by ${by(seat)} · establishes schedule · sealed`}
        weight={WEIGHT.coSign}
        named={{ act: `cosign-${proposal.proposal_id}`, name: nameId, description: metaId }}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { expected_commitment: proposal.action_commitment, reason },
              `Co-signed and established retention schedule ${proposal.policy_ref}.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function RefuseProposalAct({
  proposal,
  seat,
  act,
  onEdit,
  nameId,
  metaId,
}: {
  proposal: RetentionPolicyProposal
  seat: Seat
  act: ActFn
  onEdit: () => void
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:refuse:${proposal.proposal_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/policies/proposals/${proposal.proposal_id}/refuse`
  const [sending, once] = useInFlight(url)
  const ready = hasVisibleCharacter(reason) && !sending

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={inputId}>
        Why you refuse this proposal (required)
      </label>
      <input
        id={inputId}
        className="reasonin"
        type="text"
        value={reason}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setReason(e.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={JSON.stringify([proposal.proposal_id, proposal.policy_ref, reason])}
        label="Hold to refuse proposal"
        small={`refused by ${by(seat)} · terminal · sealed`}
        weight={WEIGHT.refuse}
        named={{ act: `refuse-${proposal.proposal_id}`, name: nameId, description: metaId }}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { reason },
              `Refused retention schedule proposal ${proposal.policy_ref}.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function RevokeProposalAct({
  proposal,
  seat,
  act,
  onEdit,
  nameId,
  metaId,
}: {
  proposal: RetentionPolicyProposal
  seat: Seat
  act: ActFn
  onEdit: () => void
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:revoke:${proposal.proposal_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/policies/proposals/${proposal.proposal_id}/revoke`
  const [sending, once] = useInFlight(url)
  const ready = hasVisibleCharacter(reason) && !sending

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={inputId}>
        Why you revoke this proposal (required)
      </label>
      <input
        id={inputId}
        className="reasonin"
        type="text"
        value={reason}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setReason(e.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={JSON.stringify([proposal.proposal_id, proposal.policy_ref, reason])}
        label="Hold to revoke proposal"
        small={`revoked by ${by(seat)} · withdrawn · sealed`}
        weight={WEIGHT.revoke}
        named={{ act: `revoke-${proposal.proposal_id}`, name: nameId, description: metaId }}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { reason },
              `Revoked retention schedule proposal ${proposal.policy_ref}.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function PlaceLegalHoldAct({
  seat,
  act,
  onEdit,
}: {
  seat: Seat
  act: ActFn
  onEdit: () => void
}) {
  const baseId = useId()
  const [scopeKind, setScopeKind] = useDraft('retention:hold:kind')
  const [targetVal, setTargetVal] = useDraft('retention:hold:target')
  const [reason, setReason] = useDraft('retention:hold:reason')
  const answer = useAct(setScopeKind, setTargetVal, setReason)
  const url = '/api/console/retention/legal-holds'
  const [sending, once] = useInFlight(url)

  const kind = scopeKind || 'tenant'
  const needsTarget = kind !== 'tenant'
  const targetReady = !needsTarget || hasVisibleCharacter(targetVal)
  const ready = hasVisibleCharacter(reason) && targetReady && !sending

  function buildScope(): Record<string, string> {
    if (kind === 'card') return { kind: 'card', card_id: targetVal.trim() }
    if (kind === 'report') return { kind: 'report', report_id: targetVal.trim() }
    if (kind === 'person') return { kind: 'person', person_ref: targetVal.trim() }
    return { kind: 'tenant' }
  }

  return (
    <div className="escact">
      <div className="esc">
        <label className="reasonlabel" htmlFor={`${baseId}-kind`}>
          Hold scope kind
        </label>
        <select
          id={`${baseId}-kind`}
          className="reasonin"
          value={kind}
          disabled={sending}
          onChange={(e) => { onEdit(); setScopeKind(e.target.value) }}
        >
          {HOLD_SCOPE_KINDS.map(([v, l]) => (
            <option key={v} value={v}>{l}</option>
          ))}
        </select>
        {needsTarget && (
          <>
            <label className="reasonlabel" htmlFor={`${baseId}-target`}>
              {kind === 'card'
                ? 'Target card UUID'
                : kind === 'report'
                  ? 'Target report UUID'
                  : 'Target person reference'}
            </label>
            <input
              id={`${baseId}-target`}
              className="reasonin"
              type="text"
              value={targetVal}
              disabled={sending}
              onChange={(e) => { onEdit(); setTargetVal(e.target.value) }}
            />
          </>
        )}
        <label className="reasonlabel" htmlFor={`${baseId}-reason`}>
          Why this legal hold is placed (required)
        </label>
        <input
          id={`${baseId}-reason`}
          className="reasonin"
          type="text"
          value={reason}
          disabled={sending}
          onChange={(e) => { onEdit(); setReason(e.target.value) }}
        />
      </div>
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={JSON.stringify([kind, targetVal, reason])}
        label="Hold to place legal hold"
        small={`placed by ${by(seat)} · blocks shredding · sealed`}
        weight={WEIGHT.placeHold}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { scope: buildScope(), reason },
              'Legal hold placed.',
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function LiftLegalHoldAct({
  hold,
  seat,
  act,
  onEdit,
  nameId,
  metaId,
}: {
  hold: LegalHoldItem
  seat: Seat
  act: ActFn
  onEdit: () => void
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:lift:${hold.hold_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/legal-holds/${hold.hold_id}/lift`
  const [sending, once] = useInFlight(url)
  const ready = hasVisibleCharacter(reason) && !sending

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={inputId}>
        Why this legal hold is lifted (required)
      </label>
      <input
        id={inputId}
        className="reasonin"
        type="text"
        value={reason}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setReason(e.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={JSON.stringify([hold.hold_id, reason])}
        label="Hold to lift legal hold"
        small={`lifted by ${by(seat)} · sealed`}
        weight={WEIGHT.liftHold}
        named={{ act: `lift-${hold.hold_id}`, name: nameId, description: metaId }}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { reason },
              `Lifted legal hold ${hold.hold_id}.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function PauseClockAct({
  clock,
  seat,
  act,
  onEdit,
  nameId,
  metaId,
}: {
  clock: RetentionClockItem
  seat: Seat
  act: ActFn
  onEdit: () => void
  nameId: string
  metaId: string
}) {
  const baseId = useId()
  const [cause, setCause] = useDraft(`retention:pause:cause:${clock.clock_id}`)
  const [reason, setReason] = useDraft(`retention:pause:reason:${clock.clock_id}`)
  const answer = useAct(setCause, setReason)
  const url = `/api/console/retention/clocks/${clock.clock_id}/pause`
  const [sending, once] = useInFlight(url)
  const selectedCause = cause || 'hold'
  const ready = hasVisibleCharacter(reason) && !sending

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={`${baseId}-cause`}>
        Pause cause
      </label>
      <select
        id={`${baseId}-cause`}
        className="reasonin"
        value={selectedCause}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setCause(e.target.value) }}
      >
        {PAUSE_CAUSES.map(([v, l]) => (
          <option key={v} value={v}>{l}</option>
        ))}
      </select>
      <label className="reasonlabel" htmlFor={`${baseId}-reason`}>
        Why this clock is paused (required)
      </label>
      <input
        id={`${baseId}-reason`}
        className="reasonin"
        type="text"
        value={reason}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setReason(e.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={JSON.stringify([clock.clock_id, selectedCause, reason])}
        label="Hold to pause clock"
        small={`paused by ${by(seat)} · manual hold · sealed`}
        weight={WEIGHT.pauseClock}
        named={{ act: `pause-${clock.clock_id}`, name: nameId, description: metaId }}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { cause: selectedCause, reason },
              `Paused retention clock ${clock.clock_id}.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

function ResumeClockAct({
  clock,
  pause,
  seat,
  act,
  onEdit,
  nameId,
  metaId,
}: {
  clock: RetentionClockItem
  pause: OpenRetentionPause
  seat: Seat
  act: ActFn
  onEdit: () => void
  nameId: string
  metaId: string
}) {
  const inputId = useId()
  const [reason, setReason] = useDraft(`retention:resume:${pause.pause_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/retention/clocks/${clock.clock_id}/resume`
  const [sending, once] = useInFlight(url)
  const ready = hasVisibleCharacter(reason) && !sending

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={inputId}>
        Why this clock is resumed (required)
      </label>
      <input
        id={inputId}
        className="reasonin"
        type="text"
        value={reason}
        disabled={sending}
        aria-describedby={metaId}
        onChange={(e) => { onEdit(); setReason(e.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={JSON.stringify([clock.clock_id, pause.pause_id, reason])}
        label="Hold to resume clock"
        small={`resumed by ${by(seat)} · extends expiry · sealed`}
        weight={WEIGHT.resumeClock}
        named={{ act: `resume-${pause.pause_id}`, name: nameId, description: metaId }}
        onCommit={async () => {
          let ok = false
          await once(async () => {
            ok = await act(
              url,
              { reason, pause_id: pause.pause_id },
              `Resumed retention clock ${clock.clock_id}.`,
              answer,
            )
          })
          return ok
        }}
      />
    </div>
  )
}

type ReadSnapshot = {
  seat: string
  acted: number
  state: RetentionListing | 'hidden' | 'failed'
}

export function Retention({ seat }: { seat: Seat | null }) {
  const seatHandle = seat ? seat.handle : null
  const drafts = useContext(Drafts)
  const [read, setRead] = useState<ReadSnapshot | null>(null)
  const [saidState, setSaid] = useRefusal('retention:said')
  const [actedState, markActed] = useActed('retention')
  const [lastSeat, setLastSeat] = useState<string | null>(seatHandle)
  const statusRef = useRef<HTMLParagraphElement | null>(null)
  const refreshBtnRef = useRef<HTMLButtonElement | null>(null)
  const landAfterSuccess = useRef(false)
  const landOnRefreshRef = useRef(false)
  const presentedSaidRef = useRef<string | null>(null)
  const unmountedRef = useRef(false)
  const consoleRead = useConsoleRead()

  // Synchronous render-phase seat reset: zero 1-frame cross-seat leak of read, said, or acted
  if (lastSeat !== seatHandle) {
    setLastSeat(seatHandle)
    if (read !== null) setRead(null)
    if (!drafts && saidState !== null) setSaid(null)
  } else if (read !== null && read.seat !== seatHandle) {
    setRead(null)
  }
  const said = drafts
    ? drafts.refusal('retention:said')
    : (lastSeat === seatHandle ? saidState : null)
  const acted = drafts ? drafts.acted('retention') : actedState
  const currentRead = read !== null && read.seat === seatHandle ? read.state : null
  // F1 / P0-6: synchronously true while initial read is in flight or after markActed() until the follow-up GET settles
  const reReadPending = read === null || read.seat !== seatHandle || read.acted !== acted

  useEffect(() => {
    unmountedRef.current = false
    return () => {
      unmountedRef.current = true
    }
  }, [])

  useEffect(() => {
    if (!drafts || !seatHandle || !said) {
      presentedSaidRef.current = null
      return
    }
    const healthySettled = !reReadPending
      && currentRead !== null
      && currentRead !== 'failed'
      && currentRead !== 'hidden'
    if (healthySettled) {
      presentedSaidRef.current = said
    }
  }, [drafts, seatHandle, said, reReadPending, currentRead])

  useEffect(() => {
    if (!drafts || !seatHandle) return
    return () => {
      const presented = presentedSaidRef.current
      presentedSaidRef.current = null
      if (presented !== null && drafts.refusal('retention:said') === presented) {
        drafts.setRefusal('retention:said', null)
      }
    }
  }, [drafts, seatHandle])

  useEffect(() => {
    if (!seatHandle) return
    let live = true
    consoleRead('/api/console/retention')
      .then(async (r) => {
        if (r.status === 401 || r.status === 403) {
          if (live) setRead({ seat: seatHandle, acted, state: 'hidden' })
          return
        }
        if (!r.ok) throw new Error(String(r.status))
        const body: unknown = await r.json()
        if (!validListing(body)) throw new Error('incomplete')
        if (live) setRead({ seat: seatHandle, acted, state: body })
      })
      .catch(() => {
        if (live) setRead({ seat: seatHandle, acted, state: 'failed' })
      })
    return () => {
      live = false
    }
  }, [seatHandle, acted, consoleRead])

  useEffect(() => {
    if (reReadPending) return
    const at = document.activeElement
    const lost = !at || at === document.body
    if (landAfterSuccess.current) {
      landAfterSuccess.current = false
      if (lost) {
        if (statusRef.current) statusRef.current.focus()
        else refreshBtnRef.current?.focus()
      }
      return
    }
    if (landOnRefreshRef.current) {
      landOnRefreshRef.current = false
      if (lost) refreshBtnRef.current?.focus()
    }
  }, [currentRead, reReadPending, said])

  const clearSaid = useCallback(() => {
    presentedSaidRef.current = null
    setSaid(null)
  }, [setSaid])

  const act: ActFn = async (url, body, done, answer) => {
    presentedSaidRef.current = null
    setSaid(null)
    let r: Response
    try {
      r = answer(await fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      }))
    } catch {
      // P1-6: persist refusal into SeatMemoryScope even if unmounted while in flight
      setSaid('The retention act could not be sent.')
      return false
    }
    if (!r.ok) {
      // P1-6 & R3 P1-R2-3: persist refusal BEFORE unmount check, refresh on
      // 403/404/409, and land focus on statusRef once re-read settles.
      setSaid(
        REFUSED[r.status] || `The retention act was refused (${r.status}).`,
        authEpochOf(r),
      )
      if (r.status === 403 || r.status === 404 || r.status === 409) {
        if (!unmountedRef.current) landAfterSuccess.current = true
        markActed()
      }
      return false
    }
    // Notify SeatMemoryScope BEFORE checking unmount so remounting re-fetches!
    markActed()
    setSaid(done)
    if (unmountedRef.current) return true
    landAfterSuccess.current = true
    return true
  }

  // F2: silently hide for unauthorized seats with no active notice, but never
  // erase an active confirmed 200 OK confirmation or 409 refusal on a failed/403 re-read.
  if (!seat || (!said && (currentRead === null || currentRead === 'hidden'))) return null

  return (
    <section className="holds" aria-label="Retention and legal holds">
      <div className="escwhat">
        <p className="esckick">
          Retention &amp; legal holds{' '}
          <span className="draft-mark">{DRAFT_MARK}</span>
        </p>
        <div className="actrow">
          <button
            type="button"
            className="quiet"
            ref={refreshBtnRef}
            aria-disabled={reReadPending || undefined}
            onClick={() => {
              if (reReadPending) return
              landOnRefreshRef.current = true
              clearSaid()
              markActed()
            }}
          >
            Refresh
          </button>
        </div>
      </div>
      {said && (
        <p className="exportnote" role="status" tabIndex={-1} ref={statusRef}>
          {said}
        </p>
      )}
      {reReadPending ? (
        <p className="exportnote" role="status">
          Refreshing institutional retention schedules, legal holds, and clocks…
        </p>
      ) : currentRead === 'failed' || currentRead === 'hidden' || currentRead === null ? (
        <p className="escrefused" role="status">
          Institutional retention schedules, legal holds, and clocks could not be read from the server. Refresh before acting.
        </p>
      ) : (
        <>
          <div className="card esccard">
            <p className="escwho">Active retention schedule</p>
            {currentRead.active_policy ? (
              <p className="escmeta">
                Policy <span className="mono">{currentRead.active_policy.policy_ref}</span>
                {' · '}
                {formatDuration(currentRead.active_policy.retention_seconds)}
                {' · established by '}
                <span className="mono">{currentRead.active_policy.established_by}</span>
                {currentRead.active_policy.co_signed_by && (
                  <>
                    {' · co-signed by '}
                    <span className="mono">{currentRead.active_policy.co_signed_by}</span>
                  </>
                )}
              </p>
            ) : (
              <p className="esccalm">
                No active retention schedule established yet. Intake and the worker invent no duration until two authorized seats approve one.
              </p>
            )}
            {currentRead.policy_history.length > 0 && (
              <div className="esc">
                <p className="escmeta">Superseded schedules:</p>
                {currentRead.policy_history.map((pol) => (
                  <p key={pol.policy_id} className="escmeta">
                    <span className="mono">{pol.policy_ref}</span>
                    {' · '}
                    {formatDuration(pol.retention_seconds)}
                    {' · established by '}
                    <span className="mono">{pol.established_by}</span>
                    {pol.superseded_by && (
                      <>
                        {' · superseded by '}
                        <span className="mono">{pol.superseded_by}</span>
                      </>
                    )}
                  </p>
                ))}
              </div>
            )}
            {currentRead.can_manage_policy && (
              <ProposePolicyAct seat={seat} act={act} onEdit={clearSaid} />
            )}
          </div>

          <div className="card esccard">
            <p className="escwho">
              Pending schedule proposals (two-person approval required)
            </p>
            {currentRead.pending_proposals.length === 0 ? (
              <p className="esccalm">No pending retention schedule proposals.</p>
            ) : (
              currentRead.pending_proposals.map((p) => {
                const nameId = `proposal-ref-${p.proposal_id}`
                const metaId = `proposal-meta-${p.proposal_id}`
                const ownProposal = isSameSeat(p.proposed_by, seat.handle)
                return (
                  <article
                    key={p.proposal_id}
                    className="card esccard"
                    aria-labelledby={nameId}
                  >
                    <p className="escwho" id={nameId}>
                      Proposal <span className="mono">{p.policy_ref}</span>
                      {' · '}
                      {formatDuration(p.retention_seconds)}
                    </p>
                    <p className="escmeta" id={metaId}>
                      Proposed by <span className="mono">{p.proposed_by}</span>
                      {' · expires '}
                      <span className="mono">{p.expires_at}</span>
                      {' · reason: '}
                      {p.proposal_reason}
                    </p>
                    {ownProposal && (
                      <p className="escmeta">
                        Proposed by your seat — a second distinct authorized operator must co-sign or refuse.
                      </p>
                    )}
                    {currentRead.can_manage_policy && !ownProposal && (
                      <>
                        <CoSignProposalAct
                          proposal={p}
                          seat={seat}
                          act={act}
                          onEdit={clearSaid}
                          nameId={nameId}
                          metaId={metaId}
                        />
                        <RefuseProposalAct
                          proposal={p}
                          seat={seat}
                          act={act}
                          onEdit={clearSaid}
                          nameId={nameId}
                          metaId={metaId}
                        />
                      </>
                    )}
                    {currentRead.can_manage_policy && (
                      <RevokeProposalAct
                        proposal={p}
                        seat={seat}
                        act={act}
                        onEdit={clearSaid}
                        nameId={nameId}
                        metaId={metaId}
                      />
                    )}
                  </article>
                )
              })
            )}
          </div>

          <div className="card esccard">
            <p className="escwho">Active legal holds</p>
            {currentRead.can_manage_holds && (
              <PlaceLegalHoldAct seat={seat} act={act} onEdit={clearSaid} />
            )}
            {currentRead.legal_holds.length === 0 ? (
              <p className="esccalm">No active legal holds visible to this seat.</p>
            ) : (
              currentRead.legal_holds.map((h) => {
                const nameId = `hold-ref-${h.hold_id}`
                const metaId = `hold-meta-${h.hold_id}`
                return (
                  <article
                    key={h.hold_id}
                    className="card esccard"
                    aria-labelledby={nameId}
                  >
                    <p className="escwho" id={nameId}>
                      {formatScope(h.scope)}
                    </p>
                    <p className="escmeta" id={metaId}>
                      Hold <span className="mono">{h.hold_id}</span>
                      {' · placed by '}
                      <span className="mono">{h.placed_by}</span>
                      {' · at '}
                      <span className="mono">{h.placed_at}</span>
                    </p>
                    {currentRead.can_manage_holds && h.lifted_at === null && (
                      <LiftLegalHoldAct
                        hold={h}
                        seat={seat}
                        act={act}
                        onEdit={clearSaid}
                        nameId={nameId}
                        metaId={metaId}
                      />
                    )}
                  </article>
                )
              })
            )}
          </div>

          <div className="card esccard">
            <p className="escwho">Retention clocks &amp; manual pauses</p>
            {currentRead.clocks.length === 0 ? (
              <p className="esccalm">No report retention clocks visible to this seat.</p>
            ) : (
              currentRead.clocks.map((c) => {
                const nameId = `clock-ref-${c.clock_id}`
                const metaId = `clock-meta-${c.clock_id}`
                return (
                  <article
                    key={c.clock_id}
                    className="card esccard"
                    aria-labelledby={nameId}
                  >
                    <p className="escwho" id={nameId}>
                      Clock <span className="mono">{c.subject_ref}</span>
                      {' · '}
                      {c.state}
                      {c.shredded ? ' · content shredded' : ''}
                    </p>
                    <p className="escmeta" id={metaId}>
                      Policy <span className="mono">{c.policy_ref}</span>
                      {' · expires '}
                      <span className="mono">{c.expires_at}</span>
                    </p>
                    {c.open_pauses.map((pause) => (
                      <div key={pause.pause_id} className="esc">
                        <p className="escmeta">
                          {pause.is_worker_pause
                            ? 'Worker-managed pause (read-only)'
                            : 'Manual pause'}
                          {' · cause: '}
                          <span className="mono">{pause.cause}</span>
                          {pause.paused_by && (
                            <>
                              {' · by '}
                              <span className="mono">{pause.paused_by}</span>
                            </>
                          )}
                        </p>
                        {currentRead.can_manage_holds && !pause.is_worker_pause && !c.shredded && (
                          <ResumeClockAct
                            clock={c}
                            pause={pause}
                            seat={seat}
                            act={act}
                            onEdit={clearSaid}
                            nameId={nameId}
                            metaId={metaId}
                          />
                        )}
                      </div>
                    ))}
                    {currentRead.can_manage_holds && !c.shredded && (
                      <PauseClockAct
                        clock={c}
                        seat={seat}
                        act={act}
                        onEdit={clearSaid}
                        nameId={nameId}
                        metaId={metaId}
                      />
                    )}
                  </article>
                )
              })
            )}
          </div>
        </>
      )}
    </section>
  )
}
