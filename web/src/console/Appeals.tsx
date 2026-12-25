import { useCallback, useContext, useEffect, useId, useRef, useState } from 'react'

import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, Drafts, tagAuthError, useAct, useActed, useConsoleRead, useDraft,
  useInFlight, useRefusal, type DraftStore,
} from './session'
import { hasGenuinelyVisibleGlyph, visibleOrFallback } from './visibleText'

// Issue 652 (Founder Ruling F3 Phase 3B PR-1): the operator console's open
// appeals panel. Lists every unanswered appeal on this campus from
// `GET /api/console/appeals`, shows what each contests and who holds it
// (never who asked), and offers only the act `this_seat` permits:
//   * `POST /api/console/appeals/{appeal_id}/answer` when this seat holds it
//   * `POST /api/console/appeals/{appeal_id}/take-over` when another seat or
//     nobody holds it and this seat may take it over
//   * no act at all (only the server's own sentence) when this seat is
//     contested or is a shield seat.
//
// Routine operator labels only, under Founder Ruling F5 (`PANEL-SITTING-1`)
// carrying the single `DRAFT, not locked` mark. Every committing act uses the
// house hold ceremony (`HOLD_MS = 900`, ink ring with `data-safety-motion`),
// the issue 961 accessible confirm step (`Enter` or short click -> Confirm/Cancel),
// `useDraft` emptied by `useAct`, `useInFlight` single-flight disarming across
// both hold and confirm paths, and issue 1090 row disambiguation.

export type AppealConcerns = {
  report_id?: string
  description?: string
  emergency?: { card_id: string; report_id: string }
  uncovered_claim?: {
    description?: string
    where?: string | null
    when?: string | null
  }
}

export type AppealThisSeat = {
  may_answer: boolean
  may_take_over: boolean
  code: string | null
  message: string | null
}

export type OpenAppeal = {
  appeal_id: string
  card_id: string | null
  state: string
  held_by: string | null
  concerns: AppealConcerns
  opened_at: string
  overlay: string
  emergency: boolean
  content_withheld?: boolean
  card_accessible?: boolean
  this_seat: AppealThisSeat
}

export type Seat = { handle: string; display_name?: string }

type Listing = { appeals: OpenAppeal[] }

/** THE HOLD'S DURATION (§7.5): equal to `--dur-hold-sign` and every sibling's
 *  `HOLD_MS`; `test_console_design.py` holds them all equal to the token. */
export const HOLD_MS = 900

/** Bounded trailing-click suppression, cancel drain, and post-outcome-switch
 *  pointer settling window (matching `--dur-hold-drain: 450ms`; tracked via
 *  `Date.now()` so zero extra `setTimeout` timers exist on this surface). */
const CANCEL_DRAIN_MS = 450

/** Pointer press duration threshold distinguishing an aborted mid-hold from a
 *  deliberate short click that opens the issue 961 confirm step. */
const ABORTED_HOLD_CLICK_MS = 250

const LIVE_OVERLAYS = new Set(['engaged', 'contact_attempted'])

const COVERAGE_OUTCOMES: ReadonlyArray<[string, string]> = [
  ['covered', 'Covered (notice reached them)'],
  ['should_have_been', 'Should have been covered'],
  ['correctly_not_covered', 'Correctly not covered'],
  ['record_expired', 'Record expired'],
]

const HANDLING_OUTCOMES: ReadonlyArray<[string, string]> = [
  ['handling_stands', 'Report handling was right'],
  ['handling_was_wrong', 'Report handling was wrong'],
]

const ALL_OUTCOMES: ReadonlyArray<[string, string]> = [
  ...COVERAGE_OUTCOMES,
  ...HANDLING_OUTCOMES,
]

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`
const CANCEL = 'Cancel'

const WEIGHT = {
  answer: 'Records this answer on her page and seals it in your name. Your typed reason stays on the sealed record and is never shown on her page.',
  takeOver: 'Makes this appeal yours and seals the hand-over in your name with your reason. Her response clock keeps running.',
}

const OUTCOME_CAVEAT: Partial<Record<string, string>> = {
  should_have_been: 'This answer sends no correction by itself. Reopening the card and issuing any correction is your next act from the card.',
  handling_was_wrong: 'Recording that handling was wrong requires the report to be reopened for correction first from the card.',
}

const cardHref = (cardId: string) => `/console?card=${encodeURIComponent(cardId)}`

type ActKind = 'answer' | 'take-over'

const SAID_KEY = 'appeals:said'

type AppealNotice =
  | { kind: 'acted'; message: string }
  | { kind: 'stale'; act: ActKind; message: string }

type NoticeMap = Record<string, AppealNotice>

function emptyNotices(): NoticeMap {
  return Object.create(null) as NoticeMap
}

function cloneNotices(map: NoticeMap): NoticeMap {
  const out = emptyNotices()
  for (const [id, entry] of Object.entries(map)) {
    out[id] = entry
  }
  return out
}

function parseNotices(raw: string | null): NoticeMap {
  if (!raw) return emptyNotices()
  try {
    const parsed: unknown = JSON.parse(raw)
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return emptyNotices()
    const out = emptyNotices()
    for (const [id, entry] of Object.entries(parsed as Record<string, unknown>)) {
      if (!entry || typeof entry !== 'object' || Array.isArray(entry)) continue
      const e = entry as Record<string, unknown>
      if (e.kind === 'acted' && typeof e.message === 'string') {
        out[id] = { kind: 'acted', message: e.message }
      } else if (
        e.kind === 'stale'
        && (e.act === 'answer' || e.act === 'take-over')
        && typeof e.message === 'string'
      ) {
        out[id] = { kind: 'stale', act: e.act, message: e.message }
      }
    }
    return out
  } catch {
    return emptyNotices()
  }
}

function serializeNotices(map: NoticeMap): string | null {
  return Object.keys(map).length === 0 ? null : JSON.stringify(map)
}

/** Suppresses a stale 403/409 top-status announcement while the exact same act
 *  form stays mounted and already renders that refusal in its own
 *  `<p className="refused" role="status">`, preventing duplicate live-region
 *  announcements; surfaces it once the row unmounts or switches ownership.
 *  Per-`appeal_id` entries ensure sequential refusals across sibling rows
 *  never collide in a single slot (issue 2830). */
function visibleNoticeMessages(notices: NoticeMap, appeals: OpenAppeal[]): string[] {
  const out: string[] = []
  for (const [appealId, notice] of Object.entries(notices)) {
    if (notice.kind === 'acted') {
      out.push(notice.message)
      continue
    }
    const row = appeals.find((a) => a.appeal_id === appealId)
    if (!row) {
      out.push(notice.message)
      continue
    }
    const sameFormMounted = notice.act === 'answer'
      ? Boolean(row.this_seat?.may_answer)
      : (!row.this_seat?.may_answer && Boolean(row.this_seat?.may_take_over))
    if (!sameFormMounted) out.push(notice.message)
  }
  return out
}

type Named = { act: string; name: string; description: string }

const appealIds = (id: string) => ({
  who: `appeal-who-${id}`,
  meta: `appeal-meta-${id}`,
})

const by = (seat: Seat) => seat.display_name || seat.handle

function age(iso: string, now: () => number): string {
  const opened = new Date(iso).getTime()
  if (Number.isNaN(opened)) return ''
  const mins = Math.max(0, Math.floor((now() - opened) / 60000))
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  return `${Math.floor(hours / 24)}d`
}

/** One act's POST: surfaces the server's own string `detail` or structured
 *  `detail.message` (403 NotThisSeat, 409 already_yours, 503 CardBusy) verbatim
 *  and falls back on non-string/list details, passing every response through
 *  `useAct`. */
async function post(
  url: string,
  body: unknown,
  fallback: string,
  answer: (r: Response) => Response,
  onStatus?: (status: number) => void,
): Promise<void> {
  let r: Response
  try {
    r = answer(await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }))
  } catch (err) {
    const raw = err instanceof Error ? err.message : ''
    throw new Error(visibleOrFallback(raw, fallback))
  }
  if (!r.ok) {
    onStatus?.(r.status)
    const parsed = await r.json().catch(() => null)
    try {
      const detail = typeof parsed?.detail === 'string'
        ? parsed.detail
        : parsed?.detail !== null
          && typeof parsed?.detail === 'object'
          && !Array.isArray(parsed.detail)
          && typeof (parsed.detail as { message?: unknown }).message === 'string'
          ? (parsed.detail as { message: string }).message
          : null
      throw new Error(detail || `${fallback} (${r.status})`)
    } catch (err) {
      const next = new Error(visibleOrFallback((err as Error).message, `${fallback} (${r.status})`))
      tagAuthError(next, r)
      throw next
    }
  }
}

function parseCheckedCards(raw: string): string[] {
  return raw
    .split(/[\s,]+/)
    .map((part) => part.trim())
    .filter((part) => part.length > 0)
}

function safeId(v: unknown): v is string {
  if (typeof v !== 'string') return false
  const trimmed = v.trim()
  return trimmed.length > 0 && trimmed !== '.' && trimmed !== '..'
}

function isConcerns(v: unknown): v is AppealConcerns {
  if (!v || typeof v !== 'object' || Array.isArray(v)) return false
  const c = v as Record<string, unknown>
  if (c.report_id !== undefined && !safeId(c.report_id)) return false
  if (c.description !== undefined && typeof c.description !== 'string') return false
  if (c.emergency !== undefined) {
    if (!c.emergency || typeof c.emergency !== 'object' || Array.isArray(c.emergency)) return false
    const e = c.emergency as Record<string, unknown>
    if (!safeId(e.card_id) || !safeId(e.report_id)) return false
  }
  if (c.uncovered_claim !== undefined) {
    if (!c.uncovered_claim || typeof c.uncovered_claim !== 'object' || Array.isArray(c.uncovered_claim)) {
      return false
    }
    const u = c.uncovered_claim as Record<string, unknown>
    if (u.description !== undefined && typeof u.description !== 'string') return false
    if (u.where !== undefined && u.where !== null && typeof u.where !== 'string') return false
    if (u.when !== undefined && u.when !== null && typeof u.when !== 'string') return false
  }
  return true
}

function isThisSeat(v: unknown): v is AppealThisSeat {
  if (!v || typeof v !== 'object' || Array.isArray(v)) return false
  const s = v as Record<string, unknown>
  return typeof s.may_answer === 'boolean'
    && typeof s.may_take_over === 'boolean'
    && (typeof s.code === 'string' || s.code === null)
    && (typeof s.message === 'string' || s.message === null)
}

function isAppeal(v: unknown): v is OpenAppeal {
  if (!v || typeof v !== 'object' || Array.isArray(v)) return false
  const a = v as Record<string, unknown>
  return safeId(a.appeal_id)
    && (a.card_id === null || safeId(a.card_id))
    && typeof a.state === 'string'
    && (typeof a.held_by === 'string' || a.held_by === null)
    && isConcerns(a.concerns)
    && typeof a.opened_at === 'string'
    && typeof a.overlay === 'string'
    && typeof a.emergency === 'boolean'
    && (a.content_withheld === undefined || typeof a.content_withheld === 'boolean')
    && (a.card_accessible === undefined || typeof a.card_accessible === 'boolean')
    && isThisSeat(a.this_seat)
}

function valid(v: unknown): v is Listing {
  if (!v || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  return Array.isArray(o.appeals) && o.appeals.every(isAppeal)
}

/** Shared hold + issue 961 accessible confirm-step ceremony. One `sending` flag
 *  from `useInFlight` disarms both the hold and confirm paths together. */
const SAME_POINT_RADIUS_PX = 24
const REFLOW_MOVE_PX = 8
const PARKED_MOUSE_MOVE_PX = 4
const TOUCH_FUZZ_PX = 12
const DISPLACED_GUARD_TTL_MS = 3000
const WHEEL_SCROLL_WINDOW_MS = 150
const CANCEL_RECT_TTL_MS = 3000
const CANCEL_RECT_CAP = 8

type ScreenPoint = { x: number; y: number }
type ViewportRect = { left: number; top: number; right: number; bottom: number }
type VisualViewportSnap = { offsetLeft: number; offsetTop: number; scale: number }
type TimedRect = { rect: ViewportRect; at: number }
type CancelDisplacedNonTouch = { rects: ViewportRect[]; anchor: ScreenPoint | null }
type DisplacedFieldGuard = {
  rects: ViewportRect[]
  priorHoldRect: ViewportRect | null
  scrollY: number
  refused: boolean
  refusedAt: number | null
  outsideAnchor: ScreenPoint | null
}
type ConfirmPointerAct = {
  pointerId: number | null
  pointerType: string
  blocked: boolean
  endedAt: number | null
}

function hasPointCoords(ev: { clientX?: number; clientY?: number }): boolean {
  const x = typeof ev.clientX === 'number' ? ev.clientX : 0
  const y = typeof ev.clientY === 'number' ? ev.clientY : 0
  return x !== 0 || y !== 0
}

function isNearPoint(a: ScreenPoint, b: ScreenPoint, radius: number): boolean {
  return Math.hypot(a.x - b.x, a.y - b.y) <= radius
}

function readRect(el: HTMLElement | null): ViewportRect | null {
  if (!el) return null
  const r = el.getBoundingClientRect()
  if (r.width <= 0 && r.height <= 0) return null
  return { left: r.left, top: r.top, right: r.right, bottom: r.bottom }
}

function isPointInRect(pt: ScreenPoint, r: ViewportRect, pad = 0): boolean {
  return pt.x >= r.left - pad
    && pt.x <= r.right + pad
    && pt.y >= r.top - pad
    && pt.y <= r.bottom + pad
}

function sameRect(a: ViewportRect, b: ViewportRect): boolean {
  return Math.abs(a.left - b.left) <= 0.5
    && Math.abs(a.top - b.top) <= 0.5
    && Math.abs(a.right - b.right) <= 0.5
    && Math.abs(a.bottom - b.bottom) <= 0.5
}

function rectsOverlap(a: ViewportRect, b: ViewportRect, pad = 0): boolean {
  return a.left - pad <= b.right
    && a.right + pad >= b.left
    && a.top - pad <= b.bottom
    && a.bottom + pad >= b.top
}

function validVisualViewport(): VisualViewport | null {
  const vv = window.visualViewport
  if (!vv) return null
  if (
    !Number.isFinite(vv.width) || !(vv.width > 0)
    || !Number.isFinite(vv.height) || !(vv.height > 0)
    || !Number.isFinite(vv.offsetLeft)
    || !Number.isFinite(vv.offsetTop)
  ) {
    return null
  }
  return vv
}

function getVisibleViewport(): ViewportRect {
  const layoutW = window.innerWidth || 1
  const layoutH = window.innerHeight || 1
  const vv = validVisualViewport()
  if (!vv) {
    return { left: 0, top: 0, right: layoutW, bottom: layoutH }
  }
  return {
    left: Math.max(0, vv.offsetLeft),
    top: Math.max(0, vv.offsetTop),
    right: Math.min(layoutW, vv.offsetLeft + vv.width),
    bottom: Math.min(layoutH, vv.offsetTop + vv.height),
  }
}

function isRectReadableInViewport(r: ViewportRect, vp: ViewportRect, minRatio: number): boolean {
  const vpW = vp.right - vp.left
  const vpH = vp.bottom - vp.top
  if (vpW <= 0 || vpH <= 0) return false
  const rectW = r.right - r.left
  const rectH = r.bottom - r.top
  if (rectW <= 0 || rectH <= 0) return false
  const overlapX = Math.max(0, Math.min(r.right, vp.right) - Math.max(r.left, vp.left))
  const overlapY = Math.max(0, Math.min(r.bottom, vp.bottom) - Math.max(r.top, vp.top))
  const minW = Math.min(rectW * minRatio, vpW * 0.5)
  const minH = Math.min(rectH * minRatio, vpH * 0.5)
  return overlapX >= minW && overlapY >= minH
}

function readVisibleLabelRect(btn: HTMLElement | null): ViewportRect | null {
  if (!btn || typeof document.createTreeWalker !== 'function' || typeof document.createRange !== 'function') {
    return null
  }
  const range = document.createRange()
  if (typeof range.getBoundingClientRect !== 'function') return null
  const walker = document.createTreeWalker(btn, NodeFilter.SHOW_TEXT)
  let left = Infinity
  let top = Infinity
  let right = -Infinity
  let bottom = -Infinity
  let found = false
  let node = walker.nextNode()
  while (node) {
    const text = node.nodeValue
    if (text && /\S/.test(text)) {
      const parent = node.parentElement
      const hidden = parent !== null && (
        parent.closest('[aria-hidden="true"]') !== null
        || parent.closest('.holdring') !== null
      )
      if (!hidden) {
        range.selectNodeContents(node)
        const tr = range.getBoundingClientRect()
        if (
          Number.isFinite(tr.left) && Number.isFinite(tr.top)
          && Number.isFinite(tr.right) && Number.isFinite(tr.bottom)
          && tr.width > 0 && tr.height > 0
        ) {
          left = Math.min(left, tr.left)
          top = Math.min(top, tr.top)
          right = Math.max(right, tr.right)
          bottom = Math.max(bottom, tr.bottom)
          found = true
        }
      }
    }
    node = walker.nextNode()
  }
  return found ? { left, top, right, bottom } : null
}

function isButtonReadableInViewport(btn: HTMLElement | null, r: ViewportRect): boolean {
  const vp = getVisibleViewport()
  const labelRect = readVisibleLabelRect(btn)
  if (labelRect) {
    return isRectReadableInViewport(labelRect, vp, 0.85)
  }
  return isRectReadableInViewport(r, vp, 0.75)
}

function readVisualViewportSnap(): VisualViewportSnap | null {
  const vv = validVisualViewport()
  if (!vv) return null
  return {
    offsetLeft: vv.offsetLeft,
    offsetTop: vv.offsetTop,
    scale: Number.isFinite(vv.scale) && vv.scale > 0 ? vv.scale : 1,
  }
}

function isHoldContactIntact(
  btn: HTMLElement | null,
  pt: ScreenPoint | null,
  pointerType: string,
  vvAtContact: VisualViewportSnap | null = null,
): boolean {
  const r = readRect(btn)
  if (!r) return true
  if (!isButtonReadableInViewport(btn, r)) return false
  if (!pt) return true
  let checkPt = pt
  const vv = validVisualViewport()
  if (vvAtContact && vv) {
    const curScale = Number.isFinite(vv.scale) && vv.scale > 0 ? vv.scale : 1
    const oldScale = Number.isFinite(vvAtContact.scale) && vvAtContact.scale > 0 ? vvAtContact.scale : 1
    checkPt = {
      x: vv.offsetLeft + ((pt.x - vvAtContact.offsetLeft) * oldScale) / curScale,
      y: vv.offsetTop + ((pt.y - vvAtContact.offsetTop) * oldScale) / curScale,
    }
  }
  const pad = pointerType === 'touch' ? TOUCH_FUZZ_PX : 0
  return isPointInRect(checkPt, r, pad)
}

function snapshotPriorFieldRects(btn: HTMLElement | null): ViewportRect[] {
  const act = btn?.closest('.escact')
  if (!act) return []
  const rects: ViewportRect[] = []
  for (const el of act.querySelectorAll<HTMLElement>('input.reasonin, textarea.reasonin, select.reasonin, select')) {
    const r = readRect(el)
    if (r) rects.push(r)
  }
  return rects
}

function focusWithoutDisplacing(el: HTMLElement | null) {
  if (!el) return
  const r = readRect(el)
  if (!r) {
    el.focus({ preventScroll: true })
    return
  }
  const vp = getVisibleViewport()
  const fullyVisible = r.top >= vp.top - 1
    && r.bottom <= vp.bottom + 1
    && r.left >= vp.left - 1
    && r.right <= vp.right + 1
  if (fullyVisible) {
    el.focus({ preventScroll: true })
  } else {
    el.focus()
  }
}

function isConfirmPointerActLive(act: ConfirmPointerAct | null, now: number): boolean {
  if (!act) return false
  if (act.endedAt === null) return true
  return now - act.endedAt <= CANCEL_DRAIN_MS
}

function isInsideElement(el: HTMLElement | null, ev: Event, pad = 0): boolean {
  if (!el || !(ev.target instanceof Node) || !el.contains(ev.target)) return false
  if ('clientX' in ev && 'clientY' in ev) {
    const ptEv = ev as PointerEvent | MouseEvent
    if (hasPointCoords(ptEv)) {
      const r = readRect(el)
      if (r) {
        return isPointInRect({ x: ptEv.clientX, y: ptEv.clientY }, r, pad)
      }
    }
  }
  return true
}

function isSecondaryPointer(ev: {
  isPrimary?: boolean
  isTrusted?: boolean
  pointerType?: string
  pointerId?: number
  nativeEvent?: { isTrusted?: boolean }
}): boolean {
  const trusted = ev.isTrusted === true || ev.nativeEvent?.isTrusted === true
  const isSyntheticDefaultPointer =
    !trusted && !ev.pointerType && (!ev.pointerId || ev.pointerId === 0)
  return ev.isPrimary === false && !isSyntheticDefaultPointer
}

/** WHERE THE MOUSE LAST WAS, noted once for every hold button of this panel.
 *  Each button had its own window listeners for this, so one mouse move ran as
 *  many handlers as there were rows. A button still knows only what happened
 *  since it was drawn, because the confirm step refuses or takes a click by
 *  it: `before` is the place noted when it was drawn, and `own` is a mouse
 *  move that counts for this button alone, because it was drawn after the
 *  touch that made that move an echo for the others. Until its effect has run
 *  a drawn button has no note (null) and knows nothing. */
type ParkedMouse = { before: ScreenPoint | null; own: ScreenPoint | null }
let mouseAt: ScreenPoint | null = null
let touchedAt = 0
let holdsDrawn = 0
const untouchedHolds = new Set<ParkedMouse>()

function parkedPoint(hold: ParkedMouse | null): ScreenPoint | null {
  if (hold === null) return null
  return mouseAt === hold.before ? hold.own : mouseAt
}

function isTouchEcho(hold: ParkedMouse | null): boolean {
  return hold !== null && !untouchedHolds.has(hold) && Date.now() - touchedAt <= CANCEL_DRAIN_MS
}

function notePointer(ev: PointerEvent) {
  if (isSecondaryPointer(ev)) return
  if (ev.pointerType === 'touch') {
    touchedAt = Date.now()
    untouchedHolds.clear()
  } else if (hasPointCoords(ev)) {
    mouseAt = { x: ev.clientX, y: ev.clientY }
  }
}

function noteMouseMove(ev: MouseEvent) {
  if (!hasPointCoords(ev)) return
  const at: ScreenPoint = { x: ev.clientX, y: ev.clientY }
  if (Date.now() - touchedAt > CANCEL_DRAIN_MS) {
    mouseAt = at
    return
  }
  for (const hold of untouchedHolds) {
    hold.before = mouseAt
    hold.own = at
  }
}

function HoldToSign({
  ready,
  sending,
  draftKey,
  settleSignal = 0,
  displacedGuards,
  guardKey,
  label,
  small,
  weight,
  records,
  extraDescribedBy,
  named,
  onCommit,
}: {
  ready: boolean
  sending: boolean
  draftKey?: string
  settleSignal?: number
  displacedGuards?: Map<string, DisplacedFieldGuard>
  guardKey?: string
  label: string
  small: string
  weight: string
  records?: string
  extraDescribedBy?: string
  named: Named
  onCommit: () => Promise<void>
}) {
  const weightId = useId()
  const [holding, setHolding] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const activeHoldCleanupRef = useRef<(() => void) | null>(null)
  const completedClickUntil = useRef(0)
  const completedPointerPendingRelease = useRef(false)
  const completedPointerId = useRef<number | null>(null)
  const leftWhileCompletedRef = useRef(false)
  const completedCleanupRef = useRef<(() => void) | null>(null)
  const activePointerId = useRef<number | null>(null)
  const activeHoldPointRef = useRef<ScreenPoint | null>(null)
  const activeHoldPointerTypeRef = useRef('')
  const activeHoldVvRef = useRef<VisualViewportSnap | null>(null)
  const cancelDrainUntil = useRef(0)
  const cancelClickUntil = useRef(0)
  const settleUntil = useRef(0)
  const holdStartedAt = useRef(0)
  const pointerHold = useRef(false)
  const inFlightRef = useRef(false)
  const readyRef = useRef(ready)
  const sendingRef = useRef(sending)
  const onCommitRef = useRef(onCommit)
  const draftKeyRef = useRef(draftKey)
  const settleSignalRef = useRef(settleSignal)
  const startedDraftKeyRef = useRef(draftKey)
  const startedSettleSignalRef = useRef(settleSignal)
  const stepDraftKeyRef = useRef(draftKey)
  const stepSettleSignalRef = useRef(settleSignal)
  const staleConfirmRef = useRef(false)
  const returnFocusRef = useRef(false)
  const lastDraft = useRef(draftKey)
  const lastSettleSignal = useRef(settleSignal)
  const lastEffectSettle = useRef(settleSignal)
  const lastHoldTapPointRef = useRef<ScreenPoint | null>(null)
  const parkedMouse = useRef<ParkedMouse | null>(null)
  const parkedMouseAtOpenRef = useRef<ScreenPoint | null>(null)
  const parkedMouseMovedRef = useRef(true)
  const openTapPointRef = useRef<ScreenPoint | null>(null)
  const lastMousePointRef = useRef<ScreenPoint | null>(null)
  const reflowAnchorPointRef = useRef<ScreenPoint | null>(null)
  const cancelLastRectRef = useRef<ViewportRect | null>(null)
  const lastReflowBurstAtRef = useRef<number | null>(null)
  const lastReflowSourceRef = useRef<'resize' | 'scroll' | null>(null)
  const cancelPrevRectsRef = useRef<TimedRect[]>([])
  const cancelDisplacedNonTouchRef = useRef<CancelDisplacedNonTouch | null>(null)
  const reflowStaleAimRef = useRef(false)
  const confirmReadyAtRef = useRef(0)
  const confirmPointerActRef = useRef<ConfirmPointerAct | null>(null)
  readyRef.current = ready
  sendingRef.current = sending
  onCommitRef.current = onCommit
  draftKeyRef.current = draftKey
  settleSignalRef.current = settleSignal
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const confirmBtnRef = useRef<HTMLButtonElement | null>(null)
  const cancelBtnRef = useRef<HTMLButtonElement | null>(null)

  if (lastSettleSignal.current !== settleSignal) {
    lastSettleSignal.current = settleSignal
    if (settleSignal > 0) {
      settleUntil.current = Date.now() + CANCEL_DRAIN_MS
    }
  }

  const clearCompletedPointerWatcher = useCallback(() => {
    completedCleanupRef.current?.()
    completedCleanupRef.current = null
    completedPointerPendingRelease.current = false
    completedPointerId.current = null
    leftWhileCompletedRef.current = false
  }, [])

  const armCompletedPointerWatcher = useCallback((pointerId: number | null) => {
    clearCompletedPointerWatcher()
    completedPointerPendingRelease.current = true
    completedPointerId.current = pointerId
    leftWhileCompletedRef.current = false
    const onPointerEnd = (ev: PointerEvent) => {
      if (
        completedPointerId.current !== null
        && typeof ev.pointerId === 'number'
        && ev.pointerId !== completedPointerId.current
      ) {
        return
      }
      clearCompletedPointerWatcher()
      if (ev.type === 'pointercancel') {
        completedClickUntil.current = 0
        return
      }
      const btn = control.current
      const isDisabled = !btn || btn.disabled || sendingRef.current || inFlightRef.current
      if (isDisabled) {
        // Order A: pointer lifted while button was disabled -> browser emits no click,
        // so clear trailing-click suppression immediately for bare assistive clicks.
        completedClickUntil.current = 0
        return
      }
      // Order B: refusal re-enabled the button before finger lifted -> arm bounded
      // trailing-click suppression at actual release time so compat click is drained.
      const pad = ev.pointerType === 'touch' ? TOUCH_FUZZ_PX : 0
      if (isInsideElement(btn, ev, pad)) {
        completedClickUntil.current = Date.now() + CANCEL_DRAIN_MS
      } else {
        completedClickUntil.current = 0
      }
    }
    const onWindowBlur = () => {
      clearCompletedPointerWatcher()
      completedClickUntil.current = 0
    }
    const onVisibilityChange = () => {
      if (document.hidden) {
        clearCompletedPointerWatcher()
        completedClickUntil.current = 0
      }
    }
    window.addEventListener('pointerup', onPointerEnd, true)
    window.addEventListener('pointercancel', onPointerEnd, true)
    window.addEventListener('blur', onWindowBlur)
    document.addEventListener('visibilitychange', onVisibilityChange)
    completedCleanupRef.current = () => {
      window.removeEventListener('pointerup', onPointerEnd, true)
      window.removeEventListener('pointercancel', onPointerEnd, true)
      window.removeEventListener('blur', onWindowBlur)
      document.removeEventListener('visibilitychange', onVisibilityChange)
    }
  }, [clearCompletedPointerWatcher])

  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    activeHoldCleanupRef.current?.()
    activeHoldCleanupRef.current = null
    pointerHold.current = false
    activePointerId.current = null
    activeHoldPointRef.current = null
    activeHoldPointerTypeRef.current = ''
    activeHoldVvRef.current = null
    holdStartedAt.current = 0
    setHolding(false)
  }, [])

  const abortHold = useCallback((clearCompletedClick: boolean, alwaysDrain: boolean) => {
    const wasHolding = timer.current !== null
    const wasPointer = pointerHold.current
    const startedAt = holdStartedAt.current
    stop()
    if (wasHolding) {
      const now = Date.now()
      const abortedMidHold = alwaysDrain
        || (wasPointer && startedAt > 0 && now - startedAt >= ABORTED_HOLD_CLICK_MS)
      if (abortedMidHold) {
        lastHoldTapPointRef.current = null
        cancelDrainUntil.current = now + CANCEL_DRAIN_MS
        cancelClickUntil.current = now + CANCEL_DRAIN_MS
      }
    } else if (clearCompletedClick) {
      lastHoldTapPointRef.current = null
      clearCompletedPointerWatcher()
      completedClickUntil.current = 0
    } else if (alwaysDrain) {
      lastHoldTapPointRef.current = null
    }
  }, [stop, clearCompletedPointerWatcher])

  const cancelLeave = useCallback(() => {
    if (timer.current === null && completedPointerPendingRelease.current) {
      // Keep the window capture pointerup/pointercancel watcher alive across
      // leave/re-enter during Order B while recording that leave happened so a
      // leave-without-pointerup click still falls through cleanly (PROBE-2D).
      leftWhileCompletedRef.current = true
      return
    }
    abortHold(false, true)
  }, [abortHold])
  const cancelInterrupt = useCallback(() => abortHold(false, true), [abortHold])
  const cancelBlur = useCallback(() => {
    const canClearCompleted = !sendingRef.current
      && !inFlightRef.current
      && !completedPointerPendingRelease.current
    abortHold(canClearCompleted, true)
  }, [abortHold])
  const releasePointer = useCallback(() => abortHold(false, false), [abortHold])
  const ignorePointerEvent = useCallback((ev: { pointerId?: number }) => {
    if (timer.current !== null) {
      if (!pointerHold.current) return true
      return typeof ev.pointerId === 'number'
        && activePointerId.current !== null
        && ev.pointerId !== activePointerId.current
    }
    if (completedPointerPendingRelease.current) {
      return typeof ev.pointerId === 'number'
        && completedPointerId.current !== null
        && ev.pointerId !== completedPointerId.current
    }
    return false
  }, [])

  const focusControlOrRefusal = useCallback(() => {
    const at = document.activeElement
    if (at && at !== document.body && at !== stepRef.current) return
    if (control.current && !control.current.disabled) {
      focusWithoutDisplacing(control.current)
      return
    }
    const refusal = control.current?.closest('.escact')?.querySelector<HTMLElement>('p.refused[tabindex="-1"]')
    focusWithoutDisplacing(refusal || null)
  }, [])

  useEffect(() => () => {
    stop()
    clearCompletedPointerWatcher()
  }, [stop, clearCompletedPointerWatcher])
  useEffect(() => {
    if (!ready) {
      abortHold(false, true)
      if (!sending && !inFlightRef.current) {
        staleConfirmRef.current = false
        setConfirming(false)
      }
    }
  }, [ready, sending, abortHold])
  useEffect(() => {
    if (sending) {
      stop()
    } else if (!inFlightRef.current && staleConfirmRef.current) {
      staleConfirmRef.current = false
      setConfirming(false)
    }
  }, [sending, stop])
  useEffect(() => {
    if (lastDraft.current !== draftKey) {
      lastDraft.current = draftKey
      abortHold(false, true)
      if (!sendingRef.current && !inFlightRef.current) {
        staleConfirmRef.current = false
        setConfirming(false)
      } else {
        staleConfirmRef.current = true
      }
    }
  }, [draftKey, abortHold])
  useEffect(() => {
    if (lastEffectSettle.current !== settleSignal) {
      lastEffectSettle.current = settleSignal
      if (settleSignal > 0) {
        abortHold(false, true)
        if (!sendingRef.current && !inFlightRef.current) {
          staleConfirmRef.current = false
          setConfirming(false)
        } else {
          staleConfirmRef.current = true
        }
      }
    }
  }, [settleSignal, abortHold])
  const clearConfirmPointerState = useCallback(() => {
    confirmPointerActRef.current = null
  }, [])

  const matchesConfirmPointer = useCallback((ev: {
    pointerId?: number
    isPrimary?: boolean
    isTrusted?: boolean
    pointerType?: string
    nativeEvent?: { isTrusted?: boolean }
  }) => {
    if (isSecondaryPointer(ev)) return false
    const act = confirmPointerActRef.current
    if (act && act.pointerId !== null && typeof ev.pointerId === 'number') {
      return ev.pointerId === act.pointerId
    }
    return true
  }, [])

  useEffect(() => {
    if (sending || !ready) clearConfirmPointerState()
  }, [sending, ready, clearConfirmPointerState])

  useEffect(() => {
    const hold: ParkedMouse = { before: mouseAt, own: null }
    parkedMouse.current = hold
    untouchedHolds.add(hold)
    if (holdsDrawn++ === 0) {
      window.addEventListener('pointermove', notePointer, { passive: true })
      window.addEventListener('pointerdown', notePointer, { capture: true, passive: true })
      window.addEventListener('mousemove', noteMouseMove, { passive: true })
    }
    return () => {
      untouchedHolds.delete(hold)
      if (--holdsDrawn > 0) return
      window.removeEventListener('pointermove', notePointer)
      window.removeEventListener('pointerdown', notePointer, { capture: true })
      window.removeEventListener('mousemove', noteMouseMove)
    }
  }, [])

  useEffect(() => {
    if (!displacedGuards || !guardKey) return
    let lastWheel: {
      at: number
      deltaX: number
      deltaY: number
      scrollX: number
      scrollY: number
      holdRect: ViewportRect | null
    } | null = null
    const isExpired = (guard: DisplacedFieldGuard) =>
      guard.refusedAt !== null && Date.now() - guard.refusedAt > DISPLACED_GUARD_TTL_MS
    const onDisplacedMove = (ev: PointerEvent) => {
      const guard = displacedGuards.get(guardKey)
      if (!guard || !guard.refused || guard.rects.length === 0) return
      if (isExpired(guard)) {
        displacedGuards.delete(guardKey)
        return
      }
      if (isSecondaryPointer(ev) || ev.pointerType === 'touch' || !hasPointCoords(ev)) return
      const pt: ScreenPoint = { x: ev.clientX, y: ev.clientY }
      const insideAny = guard.rects.some((r) => isPointInRect(pt, r, TOUCH_FUZZ_PX))
      if (insideAny) {
        guard.outsideAnchor = null
        return
      }
      if (!guard.outsideAnchor) {
        guard.outsideAnchor = pt
      } else if (!isNearPoint(pt, guard.outsideAnchor, REFLOW_MOVE_PX)) {
        displacedGuards.delete(guardKey)
      }
    }
    const onDisplacedPointerDown = (ev: PointerEvent) => {
      if (ev.button !== 0 || isSecondaryPointer(ev)) return
      const guard = displacedGuards.get(guardKey)
      if (!guard || !guard.refused || guard.rects.length === 0) return
      if (isExpired(guard)) {
        displacedGuards.delete(guardKey)
        return
      }
      if (!hasPointCoords(ev)) return
      const pt: ScreenPoint = { x: ev.clientX, y: ev.clientY }
      if (!guard.rects.some((r) => isPointInRect(pt, r, TOUCH_FUZZ_PX))) {
        displacedGuards.delete(guardKey)
      }
    }
    const onDisplacedScroll = () => {
      const guard = displacedGuards.get(guardKey)
      if (!guard || !guard.refused || guard.rects.length === 0) return
      if (isExpired(guard)) {
        displacedGuards.delete(guardKey)
        return
      }
      const holdRect = readRect(control.current)
      if (lastWheel !== null && Date.now() - lastWheel.at <= WHEEL_SCROLL_WINDOW_MS) {
        const curX = typeof window.scrollX === 'number' ? window.scrollX : 0
        const curY = typeof window.scrollY === 'number' ? window.scrollY : 0
        const dyWin = curY - lastWheel.scrollY
        const dyBtn = holdRect !== null && lastWheel.holdRect !== null
          ? lastWheel.holdRect.top - holdRect.top
          : 0
        const verticalMatch = lastWheel.deltaY !== 0 && (
          (Math.abs(dyWin) > 0.5 && dyWin * lastWheel.deltaY > 0)
          || (Math.abs(dyBtn) > 0.5 && dyBtn * lastWheel.deltaY > 0)
        )
        const dxWin = curX - lastWheel.scrollX
        const dxBtn = holdRect !== null && lastWheel.holdRect !== null
          ? lastWheel.holdRect.left - holdRect.left
          : 0
        const horizontalMatch = lastWheel.deltaX !== 0 && (
          (Math.abs(dxWin) > 0.5 && dxWin * lastWheel.deltaX > 0)
          || (Math.abs(dxBtn) > 0.5 && dxBtn * lastWheel.deltaX > 0)
        )
        if (verticalMatch || horizontalMatch) {
          lastWheel = null
          displacedGuards.delete(guardKey)
          return
        }
      }
      if (holdRect && !guard.rects.some((r) => rectsOverlap(holdRect, r, TOUCH_FUZZ_PX))) {
        displacedGuards.delete(guardKey)
      }
    }
    const onDisplacedResize = () => {
      const guard = displacedGuards.get(guardKey)
      if (!guard || !guard.refused || guard.rects.length === 0) return
      if (isExpired(guard)) {
        displacedGuards.delete(guardKey)
        return
      }
      const holdRect = readRect(control.current)
      if (holdRect && !guard.rects.some((r) => rectsOverlap(holdRect, r, TOUCH_FUZZ_PX))) {
        displacedGuards.delete(guardKey)
      }
    }
    const onDisplacedWheel = (ev: WheelEvent) => {
      if (ev.ctrlKey || (ev.deltaX === 0 && ev.deltaY === 0)) return
      const guard = displacedGuards.get(guardKey)
      if (!guard || !guard.refused) return
      lastWheel = {
        at: Date.now(),
        deltaX: ev.deltaX,
        deltaY: ev.deltaY,
        scrollX: typeof window.scrollX === 'number' ? window.scrollX : 0,
        scrollY: typeof window.scrollY === 'number' ? window.scrollY : 0,
        holdRect: readRect(control.current),
      }
    }
    const onDisplacedBlur = () => {
      lastWheel = null
      const guard = displacedGuards.get(guardKey)
      if (guard && guard.refused) displacedGuards.delete(guardKey)
    }
    const onDisplacedVisibility = () => {
      if (!document.hidden) return
      lastWheel = null
      const guard = displacedGuards.get(guardKey)
      if (guard && guard.refused) displacedGuards.delete(guardKey)
    }
    window.addEventListener('pointermove', onDisplacedMove, { passive: true })
    window.addEventListener('pointerdown', onDisplacedPointerDown, { capture: true, passive: true })
    window.addEventListener('scroll', onDisplacedScroll, { capture: true, passive: true })
    window.addEventListener('resize', onDisplacedResize, { passive: true })
    window.addEventListener('wheel', onDisplacedWheel, { capture: true, passive: true })
    window.addEventListener('blur', onDisplacedBlur)
    document.addEventListener('visibilitychange', onDisplacedVisibility)
    return () => {
      lastWheel = null
      window.removeEventListener('pointermove', onDisplacedMove)
      window.removeEventListener('pointerdown', onDisplacedPointerDown, { capture: true })
      window.removeEventListener('scroll', onDisplacedScroll, { capture: true })
      window.removeEventListener('resize', onDisplacedResize)
      window.removeEventListener('wheel', onDisplacedWheel, { capture: true })
      window.removeEventListener('blur', onDisplacedBlur)
      document.removeEventListener('visibilitychange', onDisplacedVisibility)
    }
  }, [displacedGuards, guardKey])

  const pruneCancelPrevRects = useCallback((now: number) => {
    if (cancelPrevRectsRef.current.length === 0) return
    const kept = cancelPrevRectsRef.current.filter((entry) => now - entry.at <= CANCEL_RECT_TTL_MS)
    cancelPrevRectsRef.current = kept
    if (kept.length === 0) {
      reflowStaleAimRef.current = false
      reflowAnchorPointRef.current = null
      lastReflowBurstAtRef.current = null
      lastReflowSourceRef.current = null
    }
  }, [])

  useEffect(() => {
    if (!confirming) return
    stepRef.current?.focus()
    cancelLastRectRef.current = readRect(cancelBtnRef.current)
    lastReflowBurstAtRef.current = null
    lastReflowSourceRef.current = null
    let scrolledSinceResize = false
    const armSettle = () => {
      confirmReadyAtRef.current = Math.max(confirmReadyAtRef.current, Date.now() + CANCEL_DRAIN_MS)
    }
    const armReflow = (source: 'resize' | 'scroll' = 'resize') => {
      armSettle()
      const now = Date.now()
      pruneCancelPrevRects(now)
      const freshCancel = readRect(cancelBtnRef.current)
      const prevCancel = cancelLastRectRef.current
      if (freshCancel !== null) {
        if (prevCancel === null || sameRect(prevCancel, freshCancel)) {
          cancelLastRectRef.current = freshCancel
          return
        }
      }
      reflowStaleAimRef.current = true
      reflowAnchorPointRef.current = lastMousePointRef.current
      if (prevCancel && (!freshCancel || !sameRect(prevCancel, freshCancel))) {
        const list = cancelPrevRectsRef.current
        const sameSourceBurst = lastReflowSourceRef.current === source
          && lastReflowBurstAtRef.current !== null
          && now - lastReflowBurstAtRef.current <= CANCEL_DRAIN_MS
          && !scrolledSinceResize
        if (sameSourceBurst && list.length > 0) {
          list[0].at = now
          list[list.length - 1].at = now
        } else {
          scrolledSinceResize = false
          const existingIdx = list.findIndex((e) => sameRect(e.rect, prevCancel))
          if (existingIdx >= 0) {
            list[existingIdx].at = now
          } else {
            if (list.length >= CANCEL_RECT_CAP) list.splice(1, 1)
            list.push({ rect: prevCancel, at: now })
          }
          if (list.length > 0) list[0].at = now
        }
        if (cancelBtnRef.current && document.activeElement === cancelBtnRef.current) {
          const curPinned = cancelDisplacedNonTouchRef.current
          const anchor = lastMousePointRef.current || parkedPoint(parkedMouse.current)
          if (!curPinned) {
            cancelDisplacedNonTouchRef.current = { rects: [prevCancel], anchor }
          } else {
            if (!sameSourceBurst && !curPinned.rects.some((r) => sameRect(r, prevCancel))) {
              if (curPinned.rects.length >= CANCEL_RECT_CAP) curPinned.rects.splice(1, 1)
              curPinned.rects.push(prevCancel)
            }
            if (!curPinned.anchor && anchor) curPinned.anchor = anchor
          }
        }
        lastReflowSourceRef.current = source
        lastReflowBurstAtRef.current = now
      }
      if (freshCancel) cancelLastRectRef.current = freshCancel
    }
    const onResize = () => armReflow('resize')
    const onScroll = () => {
      armSettle()
      if (cancelBtnRef.current && document.activeElement === cancelBtnRef.current) {
        armReflow('scroll')
      } else {
        if (lastReflowBurstAtRef.current !== null) {
          scrolledSinceResize = true
        }
        const freshCancel = readRect(cancelBtnRef.current)
        if (freshCancel) cancelLastRectRef.current = freshCancel
      }
    }
    const noteNonTouchMove = (pt: ScreenPoint) => {
      lastMousePointRef.current = pt
      if (
        !parkedMouseMovedRef.current
        && parkedMouseAtOpenRef.current
        && !isNearPoint(pt, parkedMouseAtOpenRef.current, PARKED_MOUSE_MOVE_PX)
      ) {
        parkedMouseMovedRef.current = true
        parkedMouseAtOpenRef.current = null
      }
      const pinned = cancelDisplacedNonTouchRef.current
      if (pinned) {
        const insidePinned = pinned.rects.some((r) => isPointInRect(pt, r, TOUCH_FUZZ_PX))
        if (!pinned.anchor) {
          pinned.anchor = pt
        } else if (!insidePinned && !isNearPoint(pt, pinned.anchor, TOUCH_FUZZ_PX)) {
          cancelDisplacedNonTouchRef.current = null
        }
      }
    }
    const onPointerMove = (ev: PointerEvent) => {
      if (isSecondaryPointer(ev) || !hasPointCoords(ev)) return
      pruneCancelPrevRects(Date.now())
      const pt: ScreenPoint = { x: ev.clientX, y: ev.clientY }
      const isNonTouch = ev.pointerType !== 'touch'
      if (isNonTouch) {
        noteNonTouchMove(pt)
      }
      const inFormerCancel = cancelPrevRectsRef.current.some((e) => isPointInRect(pt, e.rect, TOUCH_FUZZ_PX))
      if (
        openTapPointRef.current
        && !isNearPoint(pt, openTapPointRef.current, SAME_POINT_RADIUS_PX)
        && !inFormerCancel
      ) {
        openTapPointRef.current = null
      }
      if (reflowStaleAimRef.current && isNonTouch) {
        if (!reflowAnchorPointRef.current) {
          reflowAnchorPointRef.current = pt
        } else if (
          !isNearPoint(pt, reflowAnchorPointRef.current, REFLOW_MOVE_PX)
          && !inFormerCancel
        ) {
          reflowStaleAimRef.current = false
          reflowAnchorPointRef.current = null
          cancelPrevRectsRef.current = []
          cancelDisplacedNonTouchRef.current = null
          lastReflowBurstAtRef.current = null
          lastReflowSourceRef.current = null
        }
      }
    }
    const onMouseMove = (ev: MouseEvent) => {
      if (isTouchEcho(parkedMouse.current) || !hasPointCoords(ev)) return
      noteNonTouchMove({ x: ev.clientX, y: ev.clientY })
    }
    const onWindowPointerDown = (ev: PointerEvent) => {
      if (ev.button !== 0 || ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey || isSecondaryPointer(ev)) return
      if (!hasPointCoords(ev)) return
      const btn = confirmBtnRef.current
      if (!btn || btn.disabled) return
      const targetEl = ev.target instanceof Element
        ? ev.target
        : (ev.target instanceof Node ? ev.target.parentElement : null)
      if (targetEl && targetEl.closest('button, a, input, select, textarea, [role="button"]') !== null) {
        return
      }
      const r = readRect(btn)
      if (!r) return
      const pt: ScreenPoint = { x: ev.clientX, y: ev.clientY }
      if (!isPointInRect(pt, r, TOUCH_FUZZ_PX)) {
        const now = Date.now()
        pruneCancelPrevRects(now)
        if (
          now >= confirmReadyAtRef.current
          && !isPointInRect(pt, r, SAME_POINT_RADIUS_PX)
          && (cancelPrevRectsRef.current.length > 0 || reflowStaleAimRef.current)
          && !cancelPrevRectsRef.current.some((e) => isPointInRect(pt, e.rect, SAME_POINT_RADIUS_PX))
        ) {
          cancelPrevRectsRef.current = []
          reflowStaleAimRef.current = false
          reflowAnchorPointRef.current = null
          lastReflowBurstAtRef.current = null
          lastReflowSourceRef.current = null
        }
        return
      }
      if (ev.pointerType !== 'touch') return
      const blocked = shouldBlockConfirmPointer(ev, 'touch', false)
      if (blocked) {
        ev.preventDefault()
        consumeBlockedConfirmPointer()
        confirmPointerActRef.current = {
          pointerId: typeof ev.pointerId === 'number' ? ev.pointerId : null,
          pointerType: 'touch',
          blocked: true,
          endedAt: null,
        }
      }
    }
    const onWindowPointerUp = (ev: PointerEvent) => {
      const act = confirmPointerActRef.current
      if (!act || act.endedAt !== null) return
      if (!matchesConfirmPointer(ev)) return
      if (act.blocked) {
        act.endedAt = Date.now()
        return
      }
      const pad = ev.pointerType === 'touch' ? TOUCH_FUZZ_PX : 0
      if (!isInsideElement(confirmBtnRef.current, ev, pad)) {
        clearConfirmPointerState()
      } else {
        act.endedAt = Date.now()
      }
    }
    const onWindowPointerCancel = (ev: PointerEvent) => {
      const act = confirmPointerActRef.current
      if (!act) return
      if (!matchesConfirmPointer(ev)) return
      clearConfirmPointerState()
    }
    const onWindowMouseUp = (ev: MouseEvent) => {
      if (ev.button !== 0) return
      const act = confirmPointerActRef.current
      if (!act || act.pointerId !== null || act.endedAt !== null) return
      if (act.blocked) {
        act.endedAt = Date.now()
        return
      }
      if (!isInsideElement(confirmBtnRef.current, ev)) {
        clearConfirmPointerState()
      } else {
        act.endedAt = Date.now()
      }
    }
    const onWindowBlur = () => {
      clearConfirmPointerState()
    }
    const onVisibilityChange = () => {
      if (document.hidden) clearConfirmPointerState()
    }
    window.addEventListener('scroll', onScroll, { capture: true, passive: true })
    window.addEventListener('resize', onResize, { passive: true })
    window.addEventListener('pointermove', onPointerMove, { passive: true })
    window.addEventListener('mousemove', onMouseMove, { passive: true })
    window.addEventListener('pointerdown', onWindowPointerDown, true)
    window.addEventListener('pointerup', onWindowPointerUp, true)
    window.addEventListener('pointercancel', onWindowPointerCancel, true)
    window.addEventListener('mouseup', onWindowMouseUp, true)
    window.addEventListener('blur', onWindowBlur)
    document.addEventListener('visibilitychange', onVisibilityChange)
    const vv = window.visualViewport
    vv?.addEventListener?.('scroll', onScroll, { passive: true })
    vv?.addEventListener?.('resize', onResize, { passive: true })
    let lastSize: { w: number; h: number } | null = null
    const stepEl = stepRef.current
    const ro = typeof ResizeObserver !== 'undefined' && stepEl
      ? new ResizeObserver((entries) => {
          const rect = entries[0]?.contentRect
          if (!rect) return
          const w = Math.round(rect.width)
          const h = Math.round(rect.height)
          if (lastSize === null) {
            lastSize = { w, h }
            return
          }
          if (lastSize.w !== w || lastSize.h !== h) {
            lastSize = { w, h }
            armReflow('resize')
          }
        })
      : null
    if (ro && stepEl) ro.observe(stepEl)
    return () => {
      window.removeEventListener('scroll', onScroll, { capture: true })
      window.removeEventListener('resize', onResize)
      window.removeEventListener('pointermove', onPointerMove)
      window.removeEventListener('mousemove', onMouseMove)
      window.removeEventListener('pointerdown', onWindowPointerDown, true)
      window.removeEventListener('pointerup', onWindowPointerUp, true)
      window.removeEventListener('pointercancel', onWindowPointerCancel, true)
      window.removeEventListener('mouseup', onWindowMouseUp, true)
      window.removeEventListener('blur', onWindowBlur)
      document.removeEventListener('visibilitychange', onVisibilityChange)
      vv?.removeEventListener?.('scroll', onScroll)
      vv?.removeEventListener?.('resize', onResize)
      ro?.disconnect()
    }
  }, [confirming, clearConfirmPointerState, matchesConfirmPointer, pruneCancelPrevRects])
  useEffect(() => {
    if (!returnFocusRef.current || confirming || sending) return
    returnFocusRef.current = false
    focusControlOrRefusal()
  }, [confirming, sending, focusControlOrRefusal])

  function snapshotDisplacedFields() {
    if (!displacedGuards || !guardKey) return
    const rects = snapshotPriorFieldRects(control.current)
    if (rects.length > 0) {
      displacedGuards.set(guardKey, {
        rects,
        priorHoldRect: readRect(control.current),
        scrollY: typeof window.scrollY === 'number' ? window.scrollY : 0,
        refused: false,
        refusedAt: null,
        outsideAnchor: null,
      })
    }
  }

  function isBlockedByDisplacedField(ev: { clientX?: number; clientY?: number }): boolean {
    if (!displacedGuards || !guardKey) return false
    const guard = displacedGuards.get(guardKey)
    if (!guard || !guard.refused || guard.rects.length === 0) return false
    if (guard.refusedAt !== null && Date.now() - guard.refusedAt > DISPLACED_GUARD_TTL_MS) {
      displacedGuards.delete(guardKey)
      return false
    }
    if (!hasPointCoords(ev)) return false
    const pt: ScreenPoint = {
      x: typeof ev.clientX === 'number' ? ev.clientX : 0,
      y: typeof ev.clientY === 'number' ? ev.clientY : 0,
    }
    const holdRect = readRect(control.current)
    const curScrollY = typeof window.scrollY === 'number' ? window.scrollY : 0
    const scrolled = Math.abs(curScrollY - guard.scrollY) > 0.5
    const holdMoved = holdRect !== null
      && guard.priorHoldRect !== null
      && Math.abs(holdRect.top - guard.priorHoldRect.top) > 0.5
    const overlaps = holdRect !== null
      && guard.rects.some((r) => rectsOverlap(holdRect, r, TOUCH_FUZZ_PX))
    if (holdRect !== null) {
      if (!overlaps || (guard.priorHoldRect !== null && !scrolled && !holdMoved)) {
        displacedGuards.delete(guardKey)
        return false
      }
    } else if (!scrolled) {
      return false
    }
    if (guard.rects.some((r) => isPointInRect(pt, r, TOUCH_FUZZ_PX))) return true
    displacedGuards.delete(guardKey)
    return false
  }

  const commit = async () => {
    const wasPointer = pointerHold.current
    const pointerId = activePointerId.current
    const holdPoint = activeHoldPointRef.current
    const holdPointerType = activeHoldPointerTypeRef.current
    const holdVv = activeHoldVvRef.current
    lastHoldTapPointRef.current = null
    stop()
    if (
      draftKeyRef.current !== startedDraftKeyRef.current
      || settleSignalRef.current !== startedSettleSignalRef.current
      || !isHoldContactIntact(control.current, wasPointer ? holdPoint : null, holdPointerType, wasPointer ? holdVv : null)
    ) {
      const now = Date.now()
      cancelDrainUntil.current = now + CANCEL_DRAIN_MS
      cancelClickUntil.current = now + CANCEL_DRAIN_MS
      return
    }
    if (!readyRef.current || sendingRef.current || inFlightRef.current) return
    setConfirming(false)
    snapshotDisplacedFields()
    const at = document.activeElement
    const act = control.current?.closest('.escact')
    const hadFocus = !at || at === document.body || at === control.current || Boolean(act && act.contains(at))
    if (wasPointer) {
      armCompletedPointerWatcher(pointerId)
    }
    inFlightRef.current = true
    try {
      await onCommitRef.current()
    } finally {
      inFlightRef.current = false
      const nowAt = document.activeElement
      const lostFocus = !nowAt || nowAt === document.body
      if (hadFocus && lostFocus) {
        returnFocusRef.current = true
        if (!sendingRef.current) {
          returnFocusRef.current = false
          focusControlOrRefusal()
        }
      }
    }
  }

  function start(
    fromPointer: boolean,
    pointerId: number | null = null,
    contactPoint: ScreenPoint | null = null,
    pointerType = '',
  ) {
    if (!readyRef.current || sendingRef.current || inFlightRef.current || timer.current !== null) return
    const now = Date.now()
    if (now < cancelDrainUntil.current) return
    if (fromPointer && now < settleUntil.current) return
    clearCompletedPointerWatcher()
    completedClickUntil.current = 0
    pointerHold.current = fromPointer
    activePointerId.current = fromPointer ? pointerId : null
    activeHoldPointRef.current = fromPointer ? contactPoint : null
    activeHoldPointerTypeRef.current = fromPointer ? pointerType : ''
    activeHoldVvRef.current = fromPointer ? readVisualViewportSnap() : null
    holdStartedAt.current = fromPointer ? now : 0
    startedDraftKeyRef.current = draftKeyRef.current
    startedSettleSignalRef.current = settleSignalRef.current
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
    const onHoldWindowBlur = () => abortHold(false, true)
    const onHoldVisibilityChange = () => {
      if (document.hidden) abortHold(false, true)
    }
    const onHoldViewportShift = () => {
      if (timer.current === null) return
      if (!isHoldContactIntact(
        control.current,
        pointerHold.current ? activeHoldPointRef.current : null,
        activeHoldPointerTypeRef.current,
        pointerHold.current ? activeHoldVvRef.current : null,
      )) {
        abortHold(false, true)
      }
    }
    window.addEventListener('blur', onHoldWindowBlur)
    document.addEventListener('visibilitychange', onHoldVisibilityChange)
    window.addEventListener('scroll', onHoldViewportShift, { capture: true, passive: true })
    window.addEventListener('resize', onHoldViewportShift, { passive: true })
    const holdVv = validVisualViewport()
    holdVv?.addEventListener?.('scroll', onHoldViewportShift, { passive: true })
    holdVv?.addEventListener?.('resize', onHoldViewportShift, { passive: true })
    if (fromPointer) {
      const onHoldPointerUp = (ev: PointerEvent) => {
        if (timer.current === null || !pointerHold.current) return
        if (isSecondaryPointer(ev) || ignorePointerEvent(ev)) return
        const pad = ev.pointerType === 'touch' ? TOUCH_FUZZ_PX : 0
        if (!isInsideElement(control.current, ev, pad)) {
          abortHold(false, true)
        }
      }
      const onHoldPointerCancel = (ev: PointerEvent) => {
        if (timer.current === null || !pointerHold.current) return
        if (isSecondaryPointer(ev) || ignorePointerEvent(ev)) return
        abortHold(false, true)
      }
      const onHoldPointerMove = (ev: PointerEvent) => {
        if (timer.current === null || !pointerHold.current) return
        if (isSecondaryPointer(ev) || ignorePointerEvent(ev) || !hasPointCoords(ev)) return
        const pt: ScreenPoint = { x: ev.clientX, y: ev.clientY }
        const vvSnap = readVisualViewportSnap()
        activeHoldPointRef.current = pt
        activeHoldVvRef.current = vvSnap
        const pType = ev.pointerType || activeHoldPointerTypeRef.current
        if (!isHoldContactIntact(control.current, pt, pType, vvSnap)) {
          abortHold(false, true)
        }
      }
      window.addEventListener('pointerup', onHoldPointerUp, true)
      window.addEventListener('pointercancel', onHoldPointerCancel, true)
      window.addEventListener('pointermove', onHoldPointerMove, { capture: true, passive: true })
      activeHoldCleanupRef.current = () => {
        window.removeEventListener('blur', onHoldWindowBlur)
        document.removeEventListener('visibilitychange', onHoldVisibilityChange)
        window.removeEventListener('scroll', onHoldViewportShift, { capture: true })
        window.removeEventListener('resize', onHoldViewportShift)
        holdVv?.removeEventListener?.('scroll', onHoldViewportShift)
        holdVv?.removeEventListener?.('resize', onHoldViewportShift)
        window.removeEventListener('pointerup', onHoldPointerUp, true)
        window.removeEventListener('pointercancel', onHoldPointerCancel, true)
        window.removeEventListener('pointermove', onHoldPointerMove, { capture: true })
      }
    } else {
      activeHoldCleanupRef.current = () => {
        window.removeEventListener('blur', onHoldWindowBlur)
        document.removeEventListener('visibilitychange', onHoldVisibilityChange)
        window.removeEventListener('scroll', onHoldViewportShift, { capture: true })
        window.removeEventListener('resize', onHoldViewportShift)
        holdVv?.removeEventListener?.('scroll', onHoldViewportShift)
        holdVv?.removeEventListener?.('resize', onHoldViewportShift)
      }
    }
  }

  function openStep(openPoint: ScreenPoint | null = null) {
    if (!ready || confirming || sending || inFlightRef.current) return
    if (timer.current !== null) stop()
    confirmReadyAtRef.current = Date.now() + CANCEL_DRAIN_MS
    openTapPointRef.current = openPoint
    const parkedAt = parkedPoint(parkedMouse.current)
    if (openPoint === null && parkedAt !== null) {
      parkedMouseAtOpenRef.current = parkedAt
      parkedMouseMovedRef.current = false
    } else {
      parkedMouseAtOpenRef.current = null
      parkedMouseMovedRef.current = true
    }
    lastMousePointRef.current = null
    reflowStaleAimRef.current = false
    reflowAnchorPointRef.current = null
    cancelLastRectRef.current = null
    lastReflowBurstAtRef.current = null
    lastReflowSourceRef.current = null
    cancelPrevRectsRef.current = []
    cancelDisplacedNonTouchRef.current = null
    clearConfirmPointerState()
    staleConfirmRef.current = false
    stepDraftKeyRef.current = draftKeyRef.current
    stepSettleSignalRef.current = settleSignalRef.current
    setConfirming(true)
  }

  function close(dismissed: boolean) {
    if (sendingRef.current || inFlightRef.current) return
    staleConfirmRef.current = false
    openTapPointRef.current = null
    parkedMouseAtOpenRef.current = null
    parkedMouseMovedRef.current = true
    lastMousePointRef.current = null
    reflowStaleAimRef.current = false
    reflowAnchorPointRef.current = null
    cancelLastRectRef.current = null
    lastReflowBurstAtRef.current = null
    lastReflowSourceRef.current = null
    cancelPrevRectsRef.current = []
    cancelDisplacedNonTouchRef.current = null
    clearConfirmPointerState()
    if (dismissed) {
      control.current?.focus()
    }
    setConfirming(false)
  }

  function shouldBlockConfirmPointer(
    ev: { clientX?: number; clientY?: number; pointerType?: string },
    pointerTypeOverride?: string,
    mutate = true,
  ): boolean {
    const now = Date.now()
    if (now < confirmReadyAtRef.current) return true
    pruneCancelPrevRects(now)
    const hasCoords = hasPointCoords(ev)
    const pt: ScreenPoint = {
      x: typeof ev.clientX === 'number' ? ev.clientX : 0,
      y: typeof ev.clientY === 'number' ? ev.clientY : 0,
    }
    const pType = pointerTypeOverride || ev.pointerType || ''
    if (openTapPointRef.current && hasCoords && isNearPoint(pt, openTapPointRef.current, SAME_POINT_RADIUS_PX)) {
      return true
    }
    if (
      !parkedMouseMovedRef.current
      && parkedMouseAtOpenRef.current
      && hasCoords
      && pType !== 'touch'
      && isNearPoint(pt, parkedMouseAtOpenRef.current, SAME_POINT_RADIUS_PX)
    ) {
      return true
    }
    const pinnedCancel = cancelDisplacedNonTouchRef.current
    if (
      pinnedCancel
      && pType !== 'touch'
      && cancelBtnRef.current
      && document.activeElement === cancelBtnRef.current
      && hasCoords
      && (
        pinnedCancel.rects.some((r) => isPointInRect(pt, r, TOUCH_FUZZ_PX))
        || (pinnedCancel.anchor !== null && isNearPoint(pt, pinnedCancel.anchor, TOUCH_FUZZ_PX))
      )
    ) {
      return true
    }
    if (hasCoords && cancelPrevRectsRef.current.some((e) => isPointInRect(pt, e.rect, TOUCH_FUZZ_PX))) {
      return true
    }
    if (reflowStaleAimRef.current) {
      if (pType === 'touch' && hasCoords && cancelPrevRectsRef.current.length > 0) {
        if (mutate) {
          reflowStaleAimRef.current = false
          reflowAnchorPointRef.current = null
          cancelPrevRectsRef.current = []
          cancelDisplacedNonTouchRef.current = null
          lastReflowBurstAtRef.current = null
          lastReflowSourceRef.current = null
        }
        return false
      }
      return true
    }
    return false
  }

  function consumeBlockedConfirmPointer() {
    // Extend settle window only; NEVER infer re-selection by clearing
    // openTapPointRef, reflowStaleAimRef, or cancelPrevRectRef on a blocked tap.
    confirmReadyAtRef.current = Math.max(confirmReadyAtRef.current, Date.now() + CANCEL_DRAIN_MS)
  }

  async function confirm() {
    if (
      !readyRef.current
      || sendingRef.current
      || inFlightRef.current
      || draftKeyRef.current !== stepDraftKeyRef.current
      || settleSignalRef.current !== stepSettleSignalRef.current
    ) {
      return
    }
    snapshotDisplacedFields()
    const hadFocus = Boolean(stepRef.current?.contains(document.activeElement))
    inFlightRef.current = true
    try {
      await onCommitRef.current()
    } finally {
      inFlightRef.current = false
      const at = document.activeElement
      const stillHere = !at || at === document.body || Boolean(stepRef.current?.contains(at))
      returnFocusRef.current = hadFocus && stillHere
      staleConfirmRef.current = false
      setConfirming(false)
    }
  }

  const confirmId = `${named.act}-confirm`
  const describedBy = extraDescribedBy
    ? `${named.description} ${weightId} ${extraDescribedBy}`
    : `${named.description} ${weightId}`
  return (
    <div className="actrow">
      <button
        type="button"
        ref={control}
        id={named.act}
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready || sending}
        aria-labelledby={`${named.name} ${named.act}`}
        aria-describedby={describedBy}
        onPointerDown={(ev) => {
          if (ev.button !== 0 || ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey || isSecondaryPointer(ev)) return
          if (isBlockedByDisplacedField(ev)) {
            ev.preventDefault()
            return
          }
          const pt = hasPointCoords(ev) ? { x: ev.clientX, y: ev.clientY } : null
          if (pt) {
            lastHoldTapPointRef.current = pt
          }
          start(true, typeof ev.pointerId === 'number' ? ev.pointerId : null, pt, ev.pointerType || '')
        }}
        onPointerUp={(ev) => {
          if (ignorePointerEvent(ev)) return
          if (hasPointCoords(ev)) {
            lastHoldTapPointRef.current = { x: ev.clientX, y: ev.clientY }
          }
          releasePointer()
        }}
        onPointerLeave={(ev) => { if (!ignorePointerEvent(ev)) cancelLeave() }}
        onPointerCancel={(ev) => { if (!ignorePointerEvent(ev)) cancelInterrupt() }}
        onContextMenu={cancelInterrupt}
        onClick={(ev) => {
          if (ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return
          if (hasPointCoords(ev)) {
            if (isBlockedByDisplacedField(ev)) {
              lastHoldTapPointRef.current = null
              return
            }
          } else if (displacedGuards && guardKey) {
            displacedGuards.delete(guardKey)
          }
          const now = Date.now()
          if (completedPointerPendingRelease.current) {
            const leftBeforeClick = leftWhileCompletedRef.current
            clearCompletedPointerWatcher()
            completedClickUntil.current = 0
            if (!leftBeforeClick) {
              lastHoldTapPointRef.current = null
              return
            }
          }
          if (now < completedClickUntil.current) {
            completedClickUntil.current = 0
            lastHoldTapPointRef.current = null
            return
          }
          if (now < cancelClickUntil.current || now < settleUntil.current) {
            lastHoldTapPointRef.current = null
            return
          }
          const openPoint = hasPointCoords(ev)
            ? { x: ev.clientX, y: ev.clientY }
            : lastHoldTapPointRef.current
          lastHoldTapPointRef.current = null
          openStep(openPoint)
        }}
        onKeyDown={(ev) => {
          if (
            ev.key === 'Enter'
            && !ev.ctrlKey && !ev.altKey && !ev.metaKey && !ev.shiftKey
          ) {
            ev.preventDefault()
            if (displacedGuards && guardKey) displacedGuards.delete(guardKey)
            lastHoldTapPointRef.current = null
            if (!ev.repeat) openStep(null)
          }
          if (
            ev.key === ' '
            && !ev.ctrlKey && !ev.altKey && !ev.metaKey && !ev.shiftKey
          ) {
            ev.preventDefault()
            if (displacedGuards && guardKey) displacedGuards.delete(guardKey)
            if (!ev.repeat) start(false)
          }
        }}
        onKeyUp={(ev) => {
          if (ev.key === ' ') {
            ev.preventDefault()
            abortHold(false, true)
          }
        }}
        onBlur={cancelBlur}
      >
        {label}
        <small>{small}</small>
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      <p className="wnote" id={weightId}>{weight}</p>
      {confirming && (
        <div
          role="group"
          aria-labelledby={`${named.name} ${confirmId}`}
          aria-describedby={named.description}
          tabIndex={-1}
          ref={stepRef}
          className="confirmstep"
          onKeyDown={(ev) => {
            clearConfirmPointerState()
            if (ev.key === 'Escape') {
              ev.preventDefault()
              if (!sendingRef.current && !inFlightRef.current) close(true)
            }
          }}
          onBlur={(ev) => {
            if (sendingRef.current || inFlightRef.current) return
            const next = ev.relatedTarget
            if (!(next instanceof Node) || !stepRef.current?.contains(next)) close(false)
          }}
        >
          <small>{small}</small>{' '}
          {records && <p className="wnote">{records}</p>}
          <button
            type="button"
            ref={confirmBtnRef}
            className="fill"
            id={confirmId}
            aria-labelledby={`${named.name} ${confirmId}`}
            aria-describedby={named.description}
            disabled={!ready || sending}
            onPointerDown={(ev) => {
              if (ev.button !== 0 || ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey || isSecondaryPointer(ev)) return
              const blocked = shouldBlockConfirmPointer(ev)
              if (blocked) {
                ev.preventDefault()
                consumeBlockedConfirmPointer()
              }
              confirmPointerActRef.current = {
                pointerId: typeof ev.pointerId === 'number' ? ev.pointerId : null,
                pointerType: ev.pointerType || '',
                blocked,
                endedAt: null,
              }
            }}
            onMouseDown={(ev) => {
              if (ev.button !== 0 || ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return
              const now = Date.now()
              const act = confirmPointerActRef.current
              if (isConfirmPointerActLive(act, now)) {
                if (act && act.blocked) ev.preventDefault()
                return
              }
              const blocked = shouldBlockConfirmPointer(ev, 'mouse')
              if (blocked) {
                ev.preventDefault()
                consumeBlockedConfirmPointer()
              }
              confirmPointerActRef.current = {
                pointerId: null,
                pointerType: 'mouse',
                blocked,
                endedAt: null,
              }
            }}
            onPointerCancel={(ev) => {
              if (!matchesConfirmPointer(ev)) return
              clearConfirmPointerState()
            }}
            onContextMenu={() => {
              clearConfirmPointerState()
            }}
            onFocus={() => {
              const now = Date.now()
              if (isConfirmPointerActLive(confirmPointerActRef.current, now)) return
              clearConfirmPointerState()
              openTapPointRef.current = null
              reflowStaleAimRef.current = false
              reflowAnchorPointRef.current = null
              cancelPrevRectsRef.current = []
              cancelDisplacedNonTouchRef.current = null
              lastReflowBurstAtRef.current = null
              lastReflowSourceRef.current = null
              confirmReadyAtRef.current = 0
            }}
            onClick={(ev) => {
              if (ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return
              const now = Date.now()
              const act = confirmPointerActRef.current
              const liveAct = isConfirmPointerActLive(act, now) ? act : null
              clearConfirmPointerState()
              if (liveAct && liveAct.blocked) return
              const isPointerClick = liveAct !== null || hasPointCoords(ev)
              if (isPointerClick && shouldBlockConfirmPointer(ev, liveAct ? liveAct.pointerType : undefined)) {
                consumeBlockedConfirmPointer()
                return
              }
              void confirm()
            }}
          >
            {CONFIRM(label)}
          </button>{' '}
          <button
            type="button"
            ref={cancelBtnRef}
            className="quiet"
            disabled={sending}
            onFocus={() => {
              const r = readRect(cancelBtnRef.current)
              if (r) cancelLastRectRef.current = r
            }}
            onBlur={() => {
              if (isConfirmPointerActLive(confirmPointerActRef.current, Date.now())) return
              cancelDisplacedNonTouchRef.current = null
            }}
            onPointerEnter={() => {
              const r = readRect(cancelBtnRef.current)
              if (r) cancelLastRectRef.current = r
            }}
            onClick={() => { if (!sendingRef.current && !inFlightRef.current) close(true) }}
          >
            {CANCEL}
          </button>
        </div>
      )}
    </div>
  )
}

function AnswerAct({
  a,
  seat,
  fallbackRefusal,
  keptPolicySlots,
  displacedGuards,
  onActed,
  onStale,
  onEdit,
  onClearSibling,
}: {
  a: OpenAppeal
  seat: Seat
  fallbackRefusal: string | null
  keptPolicySlots: Set<string>
  displacedGuards: Map<string, DisplacedFieldGuard>
  onActed: (appealId: string, said: string) => void
  onStale: (appealId: string, kind: ActKind, said: string, authAtEpoch?: number) => void
  onEdit: () => void
  onClearSibling: () => void
}) {
  const anchored = safeId(a.concerns.report_id)
  const outcomes = anchored ? ALL_OUTCOMES : COVERAGE_OUTCOMES
  const url = `/api/console/appeals/${encodeURIComponent(a.appeal_id)}/answer`
  const [outcome, setOutcome] = useDraft(`appeal:answer:outcome:${a.appeal_id}`)
  const [policy, setPolicy] = useDraft(`appeal:answer:policy:${a.appeal_id}`)
  const [cards, setCards] = useDraft(`appeal:answer:cards:${a.appeal_id}`)
  const [reason, setReason] = useDraft(`appeal:answer:reason:${a.appeal_id}`)
  const [policySlotDraft, setPolicySlotDraft] = useDraft(`appeal:answer:policy-slot:${a.appeal_id}`)
  const answer = useAct(setReason, setOutcome, setPolicy, setCards, setPolicySlotDraft)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const shownRefused = refused !== null ? refused : fallbackRefusal
  const ids = appealIds(a.appeal_id)
  const needsPolicy = outcome === 'record_expired'
  const needsCards = !anchored && !needsPolicy
  const keepPolicySlot = policySlotDraft === '1' || keptPolicySlots.has(a.appeal_id)
  const [settleSignal, setSettleSignal] = useState(0)
  const prevOutcomeRef = useRef(outcome)
  const prevSendingRef = useRef(sending)
  const crossMountSettleRef = useRef(0)
  if (prevOutcomeRef.current !== outcome) {
    const prev = prevOutcomeRef.current
    prevOutcomeRef.current = outcome
    if (
      (prev === 'record_expired' && outcome !== '' && outcome !== 'record_expired')
      || (keepPolicySlot && outcome !== '' && outcome !== 'record_expired')
    ) {
      crossMountSettleRef.current += 1
    }
  }
  const effectiveSettleSignal = settleSignal + crossMountSettleRef.current
  useEffect(() => {
    if (needsPolicy) {
      keptPolicySlots.add(a.appeal_id)
      if (policySlotDraft !== '1') setPolicySlotDraft('1')
    } else if (outcome === '' && (sending || prevSendingRef.current)) {
      keptPolicySlots.delete(a.appeal_id)
      if (policySlotDraft !== '') setPolicySlotDraft('')
    }
    prevSendingRef.current = sending
  }, [needsPolicy, outcome, sending, a.appeal_id, keptPolicySlots, policySlotDraft, setPolicySlotDraft])
  const showPolicySlot = needsPolicy || (anchored && keepPolicySlot)
  const answerGuardKey = `answer:${a.appeal_id}`
  const ready = hasVisibleCharacter(reason)
    && Boolean(outcome)
    && (!needsPolicy || hasVisibleCharacter(policy))

  async function submit() {
    setRefused(null)
    onEdit()
    let status = 0
    const body: Record<string, unknown> = { outcome, reason }
    if (needsPolicy) {
      body.policy = policy
    } else if (!anchored) {
      body.checked_cards = parseCheckedCards(cards)
    }
    try {
      await post(
        url,
        body,
        'the appeal answer was refused',
        answer,
        (s) => { status = s },
      )
      keptPolicySlots.delete(a.appeal_id)
      displacedGuards.delete(answerGuardKey)
      if (policySlotDraft !== '') setPolicySlotDraft('')
      onClearSibling()
      onActed(a.appeal_id, `Answer recorded for appeal ${a.appeal_id}.`)
    } catch (err) {
      const guard = displacedGuards.get(answerGuardKey)
      if (guard) {
        guard.refused = true
        guard.refusedAt = Date.now()
      }
      const msg = visibleOrFallback(err instanceof Error ? err.message : '', 'the appeal answer was refused')
      const authEpoch = authEpochOf(err)
      setRefused(msg, authEpoch)
      if (status === 403 || status === 404 || status === 409) {
        onStale(a.appeal_id, 'answer', msg, authEpoch)
      }
    }
  }

  const outcomeLabelId = `appeal-outcome-label-${a.appeal_id}`
  const policyLabelId = `appeal-policy-label-${a.appeal_id}`
  const cardsLabelId = `appeal-cards-label-${a.appeal_id}`
  const reasonLabelId = `appeal-answer-reason-label-${a.appeal_id}`
  const caveatId = `appeal-caveat-${a.appeal_id}`
  const chosenLabel = outcomes.find(([v]) => v === outcome)?.[1]
  const caveat = OUTCOME_CAVEAT[outcome]
  const confirmRecords = chosenLabel && caveat ? `${chosenLabel} — ${caveat}` : chosenLabel

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={`appeal-outcome-${a.appeal_id}`} id={outcomeLabelId}>
        Outcome
      </label>
      <select
        id={`appeal-outcome-${a.appeal_id}`}
        value={outcome}
        disabled={sending}
        aria-labelledby={`${ids.who} ${outcomeLabelId}`}
        aria-describedby={ids.meta}
        onChange={(ev) => {
          const next = ev.target.value
          const prev = outcome
          displacedGuards.delete(answerGuardKey)
          setRefused(null)
          onEdit()
          const willKeepPolicy = keepPolicySlot || prev === 'record_expired' || next === 'record_expired'
          if (willKeepPolicy) {
            keptPolicySlots.add(a.appeal_id)
            if (policySlotDraft !== '1') setPolicySlotDraft('1')
          }
          if (next !== 'record_expired' && policy !== '') {
            setPolicy('')
          }
          if (
            (prev === 'record_expired' && next !== 'record_expired')
            || (willKeepPolicy && next !== '' && next !== 'record_expired' && next !== prev)
          ) {
            setSettleSignal((n) => n + 1)
          }
          prevOutcomeRef.current = next
          setOutcome(next)
        }}
      >
        <option value="">Choose an outcome</option>
        {outcomes.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
      </select>

      {showPolicySlot && (
        <>
          <label className="reasonlabel" htmlFor={`appeal-policy-${a.appeal_id}`} id={policyLabelId}>
            Retention policy reference
          </label>
          <input
            id={`appeal-policy-${a.appeal_id}`}
            className="reasonin"
            value={needsPolicy ? policy : ''}
            disabled={sending || !needsPolicy}
            aria-labelledby={`${ids.who} ${policyLabelId}`}
            aria-describedby={ids.meta}
            onChange={(ev) => {
              if (!needsPolicy) return
              displacedGuards.delete(answerGuardKey)
              setRefused(null)
              onEdit()
              setPolicy(ev.target.value)
            }}
          />
        </>
      )}

      {needsCards && (
        <>
          <label className="reasonlabel" htmlFor={`appeal-cards-${a.appeal_id}`} id={cardsLabelId}>
            Checked card IDs (comma-separated, leave blank if none)
          </label>
          <input
            id={`appeal-cards-${a.appeal_id}`}
            className="reasonin"
            value={cards}
            disabled={sending}
            aria-labelledby={`${ids.who} ${cardsLabelId}`}
            aria-describedby={ids.meta}
            onChange={(ev) => { displacedGuards.delete(answerGuardKey); setRefused(null); onEdit(); setCards(ev.target.value) }}
          />
        </>
      )}

      <label className="reasonlabel" htmlFor={`appeal-answer-reason-${a.appeal_id}`} id={reasonLabelId}>
        Why this answer, in your words
      </label>
      <input
        id={`appeal-answer-reason-${a.appeal_id}`}
        className="reasonin"
        value={reason}
        disabled={sending}
        aria-labelledby={`${ids.who} ${reasonLabelId}`}
        aria-describedby={ids.meta}
        onChange={(ev) => { displacedGuards.delete(answerGuardKey); setRefused(null); onEdit(); setReason(ev.target.value) }}
      />

      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={`${outcome}\u0000${policy}\u0000${cards}\u0000${reason}`}
        settleSignal={effectiveSettleSignal}
        displacedGuards={displacedGuards}
        guardKey={answerGuardKey}
        label="Hold to record this answer"
        small={`answered by ${by(seat)} · reason required · sealed`}
        weight={WEIGHT.answer}
        records={confirmRecords}
        extraDescribedBy={caveat ? caveatId : undefined}
        named={{ act: `appeal-answer-act-${a.appeal_id}`, name: ids.who, description: ids.meta }}
        onCommit={() => once(submit)}
      />

      {caveat && <p className="escmeta" id={caveatId}>{caveat}</p>}

      {shownRefused && (
        <p
          className="refused"
          role="status"
          tabIndex={-1}
          data-refusal-appeal-id={a.appeal_id}
        >
          {shownRefused}
        </p>
      )}
    </div>
  )
}

function TakeOverAct({
  a,
  seat,
  fallbackRefusal,
  displacedGuards,
  onActed,
  onStale,
  onEdit,
  onClearSibling,
}: {
  a: OpenAppeal
  seat: Seat
  fallbackRefusal: string | null
  displacedGuards: Map<string, DisplacedFieldGuard>
  onActed: (appealId: string, said: string) => void
  onStale: (appealId: string, kind: ActKind, said: string, authAtEpoch?: number) => void
  onEdit: () => void
  onClearSibling: () => void
}) {
  const url = `/api/console/appeals/${encodeURIComponent(a.appeal_id)}/take-over`
  const [reason, setReason] = useDraft(`appeal:take-over:reason:${a.appeal_id}`)
  const answer = useAct(setReason)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const shownRefused = refused !== null ? refused : fallbackRefusal
  const ids = appealIds(a.appeal_id)
  const takeOverGuardKey = `take-over:${a.appeal_id}`
  const ready = hasVisibleCharacter(reason)

  async function submit() {
    setRefused(null)
    onEdit()
    let status = 0
    try {
      await post(
        url,
        { reason },
        'taking this appeal over was refused',
        answer,
        (s) => { status = s },
      )
      displacedGuards.delete(takeOverGuardKey)
      onClearSibling()
      onActed(a.appeal_id, `Took over appeal ${a.appeal_id}.`)
    } catch (err) {
      const guard = displacedGuards.get(takeOverGuardKey)
      if (guard) {
        guard.refused = true
        guard.refusedAt = Date.now()
      }
      const msg = visibleOrFallback(err instanceof Error ? err.message : '', 'taking this appeal over was refused')
      const authEpoch = authEpochOf(err)
      setRefused(msg, authEpoch)
      if (status === 403 || status === 404 || status === 409) {
        onStale(a.appeal_id, 'take-over', msg, authEpoch)
      }
    }
  }

  const reasonLabelId = `appeal-takeover-reason-label-${a.appeal_id}`
  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={`appeal-takeover-reason-${a.appeal_id}`} id={reasonLabelId}>
        Why you are taking this appeal over, in your words
      </label>
      <input
        id={`appeal-takeover-reason-${a.appeal_id}`}
        className="reasonin"
        value={reason}
        disabled={sending}
        aria-labelledby={`${ids.who} ${reasonLabelId}`}
        aria-describedby={ids.meta}
        onChange={(ev) => { displacedGuards.delete(takeOverGuardKey); setRefused(null); onEdit(); setReason(ev.target.value) }}
      />

      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={reason}
        displacedGuards={displacedGuards}
        guardKey={takeOverGuardKey}
        label="Hold to take over this appeal"
        small={`taken over by ${by(seat)} · reason required · sealed`}
        weight={WEIGHT.takeOver}
        named={{ act: `appeal-takeover-act-${a.appeal_id}`, name: ids.who, description: ids.meta }}
        onCommit={() => once(submit)}
      />

      {shownRefused && (
        <p
          className="refused"
          role="status"
          tabIndex={-1}
          data-refusal-appeal-id={a.appeal_id}
        >
          {shownRefused}
        </p>
      )}
    </div>
  )
}

function AppealRow({
  a,
  seat,
  now,
  staleNotice,
  keptPolicySlots,
  displacedGuards,
  onActed,
  onStale,
  onEdit,
}: {
  a: OpenAppeal
  seat: Seat
  now: () => number
  staleNotice: { act: ActKind; message: string } | null
  keptPolicySlots: Set<string>
  displacedGuards: Map<string, DisplacedFieldGuard>
  onActed: (appealId: string, said: string) => void
  onStale: (appealId: string, kind: ActKind, said: string, authAtEpoch?: number) => void
  onEdit: (appealId: string) => void
}) {
  const ids = appealIds(a.appeal_id)
  const liveEmergencyHold = LIVE_OVERLAYS.has(a.overlay) || Boolean(a.concerns.emergency)
  const loud = LIVE_OVERLAYS.has(a.overlay) || Boolean(a.emergency)
  const hasEmergency = loud || Boolean(a.concerns.emergency)
  const contentWithheld = a.content_withheld === true
  const cardLinksSuppressed = a.card_accessible === false
    || contentWithheld
    || a.this_seat?.code === 'shield_seat'
    || a.this_seat?.code === 'elevated_shield_only'
  const anchored = safeId(a.concerns.report_id)
  const words = anchored
    ? a.concerns.description
    : a.concerns.uncovered_claim?.description
  const where = a.concerns.uncovered_claim?.where
  const when = a.concerns.uncovered_claim?.when
  const elapsed = age(a.opened_at, now)

  const mayAnswer = a.this_seat ? a.this_seat.may_answer : false
  const mayTakeOver = a.this_seat ? a.this_seat.may_take_over : false
  const rawSeatMessage = a.this_seat ? a.this_seat.message : null
  const seatMessage = rawSeatMessage !== null && hasGenuinelyVisibleGlyph(rawSeatMessage)
    ? rawSeatMessage
    : (!mayAnswer && !mayTakeOver && (rawSeatMessage !== null || a.this_seat?.code !== null))
      ? 'This seat cannot act on this appeal.'
      : null

  const answerRefusalKey = `/api/console/appeals/${encodeURIComponent(a.appeal_id)}/answer`
  const takeOverRefusalKey = `/api/console/appeals/${encodeURIComponent(a.appeal_id)}/take-over`
  const [answerRefused, setAnswerRefused] = useRefusal(answerRefusalKey)
  const [takeOverRefused, setTakeOverRefused] = useRefusal(takeOverRefusalKey)
  useEffect(() => {
    if (!mayAnswer && answerRefused !== null) setAnswerRefused(null)
    if ((mayAnswer || !mayTakeOver) && takeOverRefused !== null) setTakeOverRefused(null)
  }, [mayAnswer, mayTakeOver, answerRefused, takeOverRefused, setAnswerRefused, setTakeOverRefused])
  const clearAnswerRefusal = useCallback(() => setAnswerRefused(null), [setAnswerRefused])
  const clearTakeOverRefusal = useCallback(() => setTakeOverRefused(null), [setTakeOverRefused])
  const editThisRow = useCallback(() => onEdit(a.appeal_id), [onEdit, a.appeal_id])

  const kicker = loud
    ? (a.held_by === seat.handle
      ? 'emergency · open appeal · held by you'
      : a.held_by
        ? 'emergency · open appeal · held by another seat'
        : 'emergency · open appeal · nobody holds it')
    : (a.held_by === seat.handle
      ? 'open appeal · held by you'
      : a.held_by
        ? 'open appeal · held by another seat'
        : 'open appeal · nobody holds it')

  return (
    <article className={`esc${loud ? ' high' : ''}`}>
      <div className="esckick">{kicker}</div>
      <div className="escwho" id={ids.who}>{a.appeal_id}</div>
      <div className="escmeta" id={ids.meta}>
        {a.card_id !== null
          ? <>card <span className="mono">{a.card_id}</span></>
          : 'no card'}
        {a.concerns.report_id && <> · report <span className="mono">{a.concerns.report_id}</span></>}
        {!anchored && <> · un-anchored question</>}
        {' · '}
        {a.held_by ? <>held by <span className="mono">{a.held_by}</span></> : 'unheld'}
        {a.overlay !== 'none' && <> · overlay <span className="mono">{a.overlay}</span></>}
        {elapsed && <> · opened {elapsed} ago</>}
        {a.concerns.emergency && (
          <> · emergency card <span className="mono">{a.concerns.emergency.card_id}</span></>
        )}
      </div>
      <p className="escmeta">Reporter identity is withheld on this surface to protect who asked.</p>
      {hasEmergency && (
        <>
          {liveEmergencyHold && (
            <p className="escmeta">
              Live emergency hold: answering this appeal does not release the emergency hold, and releasing the hold does not answer her appeal.
            </p>
          )}
          {!cardLinksSuppressed && (a.card_id !== null || a.concerns.emergency) && (
            <div className="actrow">
              {a.card_id !== null && (
                <a className="ghost" href={cardHref(a.card_id)}>Open card {a.card_id}</a>
              )}
              {a.concerns.emergency && a.concerns.emergency.card_id !== a.card_id && (
                <a className="ghost" href={cardHref(a.concerns.emergency.card_id)}>
                  Open emergency card {a.concerns.emergency.card_id}
                </a>
              )}
            </div>
          )}
        </>
      )}
      {contentWithheld && (
        <p className="escmeta">
          Appeal content withheld — elevated shield. Only the holding shield seat can read the narrative words.
        </p>
      )}
      {(where || when) && (
        <p className="escmeta">
          {where && <>Where: {where}</>}
          {where && when && ' · '}
          {when && <>When: {when}</>}
        </p>
      )}
      {words && <p className="escwhy askwords">{words}</p>}
      {!mayAnswer && !mayTakeOver && seatMessage && (
        <p className="unsigned">{seatMessage}</p>
      )}
      {mayAnswer && (
        <AnswerAct
          a={a}
          seat={seat}
          fallbackRefusal={staleNotice?.act === 'answer' ? staleNotice.message : null}
          keptPolicySlots={keptPolicySlots}
          displacedGuards={displacedGuards}
          onActed={onActed}
          onStale={onStale}
          onEdit={editThisRow}
          onClearSibling={clearTakeOverRefusal}
        />
      )}
      {!mayAnswer && mayTakeOver && (
        <TakeOverAct
          a={a}
          seat={seat}
          fallbackRefusal={staleNotice?.act === 'take-over' ? staleNotice.message : null}
          displacedGuards={displacedGuards}
          onActed={onActed}
          onStale={onStale}
          onEdit={editThisRow}
          onClearSibling={clearAnswerRefusal}
        />
      )}
    </article>
  )
}

export function Appeals({
  seat,
  now = Date.now,
}: {
  seat: Seat | null
  now?: () => number
}) {
  const [listing, setListing] = useState<{
    seat: string
    gen: number
    acted: number
    data: Listing | 'failed'
  } | null>(null)
  const store = useContext(Drafts)
  const [notices, setNotices] = useState<NoticeMap>(() =>
    store ? parseNotices(store.refusal(SAID_KEY)) : emptyNotices(),
  )
  const presentedRef = useRef<Map<string, string>>(new Map())
  const keptPolicySlotsRef = useRef<Set<string>>(new Set())
  const displacedGuardsRef = useRef<Map<string, DisplacedFieldGuard>>(new Map())
  const [acted, markActed] = useActed('appeals')
  const actedRef = useRef(acted)
  actedRef.current = acted
  const sectionRef = useRef<HTMLElement | null>(null)
  const status = useRef<HTMLParagraphElement | null>(null)
  const failedRef = useRef<HTMLParagraphElement | null>(null)
  const calmRef = useRef<HTMLParagraphElement | null>(null)
  const listHeadingRef = useRef<HTMLDivElement | null>(null)
  const landAfterActedRef = useRef<number | null>(null)
  const lastActedAppealIdRef = useRef<string | null>(null)
  const seatHandle = seat ? seat.handle : null
  const seatSessionGenRef = useRef(0)
  const lastSeatForGenRef = useRef<string | null>(seatHandle)
  const lastStoreForGenRef = useRef<DraftStore | null>(store)
  if (lastSeatForGenRef.current !== seatHandle || lastStoreForGenRef.current !== store) {
    lastSeatForGenRef.current = seatHandle
    lastStoreForGenRef.current = store
    seatSessionGenRef.current += 1
    landAfterActedRef.current = null
    lastActedAppealIdRef.current = null
  }
  const currentSeatSessionGen = seatSessionGenRef.current
  const reqSeq = useRef(0)
  const unmounted = useRef(false)
  const read = useConsoleRead()

  // Hydrate unseen notices that settled while unmounted (e.g. 409/403/200 from
  // an in-flight act across route unmount -> remount) instead of wiping on
  // mount, and on unmount clear ONLY notices that were actually presented on
  // this mounted instance (safe under React StrictMode and still preventing
  // Mount 1's displayed announcements from leaking onto a calm Mount 2,
  // issue 2830a).
  useEffect(() => {
    if (!store) return
    const follow = () => setNotices(parseNotices(store.refusal(SAID_KEY)))
    follow()
    const unsub = store.subscribe(follow)
    return () => {
      unsub()
      const presented = presentedRef.current
      if (presented.size === 0) return
      const current = parseNotices(store.refusal(SAID_KEY))
      let changed = false
      const next = emptyNotices()
      for (const [id, entry] of Object.entries(current)) {
        if (presented.get(id) === JSON.stringify(entry)) {
          changed = true
        } else {
          next[id] = entry
        }
      }
      presented.clear()
      if (changed) store.setRefusal(SAID_KEY, serializeNotices(next))
    }
  }, [store])

  const updateNotices = useCallback((
    mutator: (prev: NoticeMap) => NoticeMap,
    authAtEpoch?: number,
  ) => {
    if (store) {
      const prev = parseNotices(store.refusal(SAID_KEY))
      const next = mutator(prev)
      if (next === prev) return
      store.setRefusal(SAID_KEY, serializeNotices(next), authAtEpoch)
    } else {
      setNotices((prev) => mutator(prev))
    }
  }, [store])

  const clearAllNotices = useCallback(() => {
    presentedRef.current.clear()
    if (store) store.setRefusal(SAID_KEY, null)
    else setNotices(emptyNotices())
  }, [store])

  useEffect(() => {
    unmounted.current = false
    return () => {
      unmounted.current = true
      reqSeq.current += 1
    }
  }, [])

  const load = useCallback((forSeat: string, forGen: number, forActed: number) => {
    const seq = ++reqSeq.current
    read('/api/console/appeals')
      .then(async (r) => {
        if (!r.ok) throw new Error(String(r.status))
        const body: unknown = await r.json()
        if (!valid(body)) throw new Error('incomplete')
        if (!unmounted.current && seq === reqSeq.current) {
          setListing({ seat: forSeat, gen: forGen, acted: forActed, data: body })
        }
      })
      .catch(() => {
        if (!unmounted.current && seq === reqSeq.current) {
          setListing({ seat: forSeat, gen: forGen, acted: forActed, data: 'failed' })
        }
      })
    return () => {
      if (reqSeq.current === seq) reqSeq.current += 1
    }
  }, [read])

  const prevSeat = useRef<string | null>(seatHandle)
  const prevStore = useRef<DraftStore | null>(store)
  useEffect(() => {
    const seatChanged = prevSeat.current !== seatHandle
    const storeChanged = prevStore.current !== store
    if (seatChanged || storeChanged) {
      prevSeat.current = seatHandle
      prevStore.current = store
      reqSeq.current += 1
      landAfterActedRef.current = null
      lastActedAppealIdRef.current = null
      keptPolicySlotsRef.current.clear()
      displacedGuardsRef.current.clear()
      setListing(null)
      if (!store || !storeChanged) clearAllNotices()
      else presentedRef.current.clear()
    }
    if (!seatHandle) return
    return load(seatHandle, currentSeatSessionGen, acted)
  }, [seatHandle, store, currentSeatSessionGen, acted, load, clearAllNotices])

  const settled = listing !== null
    && listing.seat === seatHandle
    && listing.gen === currentSeatSessionGen
    && listing.acted === acted

  // Gate top-status announcements on a settled read (`listing.acted === acted`)
  // so `shownSaid` never renders above stale armed rows during an in-flight
  // re-read, while preserving unpresented post-act confirmation / stale refusal
  // notices across a failed follow-up `GET /api/console/appeals` without
  // resurfacing already-presented sibling refusals (issue 3363).
  const shownSaid = (() => {
    if (!settled) return ''
    if (listing.data !== 'failed') {
      return visibleNoticeMessages(notices, listing.data.appeals).join(' ')
    }
    const unpresented = emptyNotices()
    for (const [id, entry] of Object.entries(notices)) {
      if (presentedRef.current.get(id) !== JSON.stringify(entry)) {
        unpresented[id] = entry
      }
    }
    return visibleNoticeMessages(unpresented, []).join(' ')
  })()
  const shownSaidRef = useRef(shownSaid)
  shownSaidRef.current = shownSaid

  // Record notices that have actually been rendered against a healthy settled
  // listing on this mounted instance so unmount cleanup clears them without
  // dropping unseen settlements (or retry notices whose follow-up listing fails).
  useEffect(() => {
    if (
      !seatHandle
      || !settled
      || listing.data === 'failed'
    ) return
    for (const [id, entry] of Object.entries(notices)) {
      presentedRef.current.set(id, JSON.stringify(entry))
    }
  }, [seatHandle, settled, listing, notices])

  useEffect(() => {
    const targetActed = landAfterActedRef.current
    if (targetActed === null || !settled || !listing || listing.acted < targetActed) return
    landAfterActedRef.current = null
    const targetAppealId = lastActedAppealIdRef.current
    lastActedAppealIdRef.current = null
    const at = document.activeElement
    if (at && at !== document.body) return
    if (shownSaidRef.current && status.current) {
      status.current.focus()
    } else if (failedRef.current) {
      failedRef.current.focus()
    } else {
      const refusals = sectionRef.current
        ? [...sectionRef.current.querySelectorAll<HTMLElement>('p.refused[tabindex="-1"]')]
        : []
      const matchedRefusal = targetAppealId !== null
        ? refusals.find((el) => el.getAttribute('data-refusal-appeal-id') === targetAppealId)
        : undefined
      const rowRefusal = matchedRefusal || refusals[0]
      if (rowRefusal) {
        focusWithoutDisplacing(rowRefusal)
      } else if (calmRef.current) {
        calmRef.current.focus()
      } else if (listHeadingRef.current) {
        listHeadingRef.current.focus()
      } else {
        status.current?.focus()
      }
    }
  }, [settled, listing])

  const requestReloadWithFocus = useCallback((appealId: string | null) => {
    if (seatSessionGenRef.current !== currentSeatSessionGen) return
    const pendingActed = landAfterActedRef.current !== null ? landAfterActedRef.current : 0
    const nextActed = (
      store ? store.acted('appeals') : Math.max(actedRef.current, pendingActed)
    ) + 1
    lastActedAppealIdRef.current = appealId
    landAfterActedRef.current = nextActed
    markActed()
  }, [currentSeatSessionGen, store, markActed])

  const handleRefresh = useCallback(() => {
    requestReloadWithFocus(null)
  }, [requestReloadWithFocus])

  const clearNoticeFor = useCallback((appealId: string) => {
    if (seatSessionGenRef.current !== currentSeatSessionGen) return
    presentedRef.current.delete(appealId)
    updateNotices((prev) => {
      if (!Object.hasOwn(prev, appealId)) return prev
      const next = cloneNotices(prev)
      delete next[appealId]
      return next
    })
  }, [currentSeatSessionGen, updateNotices])

  const handleActed = useCallback((appealId: string, message: string) => {
    if (seatSessionGenRef.current !== currentSeatSessionGen) return
    keptPolicySlotsRef.current.delete(appealId)
    displacedGuardsRef.current.delete(`answer:${appealId}`)
    displacedGuardsRef.current.delete(`take-over:${appealId}`)
    updateNotices((prev) => {
      const next = cloneNotices(prev)
      next[appealId] = { kind: 'acted', message }
      return next
    })
    requestReloadWithFocus(appealId)
  }, [currentSeatSessionGen, updateNotices, requestReloadWithFocus])

  const handleStale = useCallback(
    (appealId: string, kind: ActKind, message: string, authAtEpoch?: number) => {
      if (seatSessionGenRef.current !== currentSeatSessionGen) return
      updateNotices(
        (prev) => {
          const next = cloneNotices(prev)
          next[appealId] = { kind: 'stale', act: kind, message }
          return next
        },
        authAtEpoch,
      )
      requestReloadWithFocus(appealId)
    },
    [currentSeatSessionGen, updateNotices, requestReloadWithFocus],
  )

  if (
    !seat
    || !seatHandle
    || listing === null
    || listing.seat !== seatHandle
    || listing.gen !== currentSeatSessionGen
  ) return null
  const data = listing.data

  return (
    <section className="holds" aria-label="Open appeals" ref={sectionRef}>
      <p className="exportnote">DRAFT, not locked</p>
      <p role="status" aria-live="polite" tabIndex={-1} ref={status}>{shownSaid}</p>
      {settled && data === 'failed' && (
        <>
          <p className="escrefused" role="status" tabIndex={-1} ref={failedRef}>
            Open appeals could not be read from this seat.
          </p>
          <div className="actrow">
            <button type="button" className="quiet" onClick={handleRefresh}>
              Refresh
            </button>
          </div>
        </>
      )}
      {settled && data !== 'failed' && data.appeals.length === 0 && (
        <p className="esccalm" tabIndex={-1} ref={calmRef}>No open appeals.</p>
      )}
      {settled && data !== 'failed' && data.appeals.length > 0 && (
        <div className="card esccard">
          <div className="escwhat" tabIndex={-1} ref={listHeadingRef}>
            {`${data.appeals.length} open ${data.appeals.length === 1 ? 'appeal' : 'appeals'}`}
          </div>
          {data.appeals.map((a) => {
            const entry = notices[a.appeal_id]
            const staleNotice = entry && entry.kind === 'stale'
              ? { act: entry.act, message: entry.message }
              : null
            return (
              <AppealRow
                key={a.appeal_id}
                a={a}
                seat={seat}
                now={now}
                staleNotice={staleNotice}
                keptPolicySlots={keptPolicySlotsRef.current}
                displacedGuards={displacedGuardsRef.current}
                onActed={handleActed}
                onStale={handleStale}
                onEdit={clearNoticeFor}
              />
            )
          })}
        </div>
      )}
    </section>
  )
}
