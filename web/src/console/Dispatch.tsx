import { useCallback, useEffect, useRef, useState } from 'react'
import { createContext, useContext } from 'react'

import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, tagAuthError, useAct, useActed, useConsoleRead, useDraft,
  useInFlight, useRefusal,
} from './session'
import { visibleOrFallback } from './visibleText'

// THE DISPATCHER LANE — the console surface where a named human sees and
// ANSWERS the pages and the assignments (founder ruling, 2026-08-29 council:
// **"one lane, both organs — open escalations' pages and assignments in the
// Escalations grammar, the seat's name on every act (acknowledge page ·
// assign · acknowledge assignment); locked in the same breath"**).
//
// WHAT THIS ENDS: `paging.acknowledge_page` and `assign/store.py`'s
// `assign_card`/`acknowledge` had ZERO production callers, and the pages
// ledger rendered nowhere — the lane could page a human who had no door to
// answer through, and §5.4's dispatcher was named by canon with no seat to
// assign from. Read: `GET /api/console/dispatch` (`console/dispatch_read.py`,
// gated — a witnessed seat gets the lists or nothing, so a 401 is an
// ORDINARY answer here, handled as the amber admission and never the calm).
//
// **IN THE ESCALATIONS GRAMMAR, BY C5-8's OWN STANDARD** (the quarantine's
// and Storm's precedent): rows are `.esc`/`.esc.high` inside `.card.esccard`
// (the proven ground), kicker `.esckick`, mono headline `.escwho`, meta
// `.escmeta`, act `.escact`, calm `.esccalm`, admission `.escrefused` — one
// rule per atom, the amber-never-alarm guard inheriting by construction.
// The ONE class this screen adds is `.dispatch`, the section wrapper every
// sibling declares, given the siblings' own shared rule and nothing else.
//
// **A PAGE ROW NAMES NO MEMBER, BY LAW** (0120: content-minimal — task and
// subject ids only; `member_ref` never enters the pages table). Every ref on
// this surface is STAFF: the on-call contact, the assignee seat, the human
// who signs. `subject_kind` is rendered RAW in the mono machine voice — it
// is in none of the lexicon's swept registries (confirmed against
// `test_console_lexicon.py`'s REGISTRIES), so raw is its lawful rendering
// and no map entry is owed.
//
// **THE SELF-ACK CEREMONIES CARRY NO REASON WELL, BY THE STORES' OWN LAW**
// — a deliberate departure from the resolve/readmit twins, said rather than
// smoothed: `acknowledge_page` takes no reason (an ack is an answer, not an
// account) and `assign/store.py::acknowledge` takes neither a reason nor a
// `by` (the assignee is already on the row). The hold IS the deliberation;
// the body posts empty and the server FORBIDS more (`AckIn`, extra=forbid).
// The assign act likewise seals no reason — §5.4's record is the
// assignment's own facts (who, by whom, until when). **THE 4AM COUNCIL'S
// TWO NEW ACTS DO CARRY ONE (2026-08-29):** the on-behalf close and the
// reassign are typed-reason acts by his own ratification, so each gets the
// reason well the twins use.
//
// **WHOSE NAME THE RECORD KEEPS, per act:** the page ack seals the SESSION's
// operator (`acked_by`, `page.acknowledged`); the assign seals the SESSION's
// operator as `assigned_by`; the assignment ack seals the ASSIGNEE on the
// row as the statement-maker — the store's law — and the GUARD admits only
// the assignee's own seat (door 1's finding 3), so the statement-maker and
// the driving seat are one name; the weight-note under that button says so.
// The ON-BEHALF close (0122) is the OTHER seat's lawful path: it seals the
// SESSION operator's OWN act (`assign.acknowledged_on_behalf`, actor = the
// dispatcher, `for` = the absent assignee) — never the assignee's
// statement. The REASSIGN seals the session operator closing the old row
// (`assign.reassigned` {from, to, by, reason}) and the new row's own
// `assign.assigned`. The Seat prop is a
// LABEL ONLY: the server records the signed cookie's name, never this prop.
//
// **v1 TAKES A PASTED CARD ID** in the assign form, disclosed here and on
// `sheets/DISPATCH_LANE.md`: a card picker is a future slice — the ids come
// from Storm's queue rows and the case-room, which already render them.
//
// **⚑ FLAGGED, NOT SMUGGLED (§11-A42, the Storm/quarantine precedent):
// every HUMAN sentence and label on this screen is machine-authored and
// listed on `sheets/DISPATCH_LANE.md` for his hand** — the calm, the amber
// LEAD, the 401 sentence, the no-record and read-fail fallbacks, the three
// group headers, the kickers, the meta words (card · sent · assigned · ack
// due · ack overdue), the three unsigned atoms, the FIVE hold labels, the
// five accountability smalls, the five weight-notes with their wmetas,
// the on-behalf lead clause, the seven well labels, the five act-refusal
// fallbacks, and the section's aria label (counts grown by the 4AM
// council's two acts, 2026-08-29 — the sheet's register grew with them).
// Chrome, not wire words; none claims a person was told anything.
//
// **⚑ THE FOLLOW-UP ROWS' WORDS (issues 1041 and 560, DD-001's first
// slice), build-authored and listed for the lane's sheet:** the three
// kickers ("follow-up · held by you", "follow-up", "follow-up · nobody
// holds it now"), the meta words (notice · task · → · held {age}), "listed
// here until a seat holds it", "closed from the escalations list", the group
// header "{n} follow-up(s) open", and the section's aria label, now
// "Dispatch — pages, assignments and follow-ups". None says a seat was told,
// paged or has acknowledged anything (ruling 302): a row names who holds it.
// "Nobody holds it now" is true of every state the read serves `held_by:
// null` for: no seat could be named, the seat named has left or is a shield
// seat, or no holding is written yet (the next beat names one).

const DispatchSeatEpoch = createContext<number>(0)

/** Closed delivery-attempt domains mirroring `spine.page_delivery_attempts`
 *  (migration 0134) and `packages/spine/console/dispatch_read.py`. */
export const ATTEMPT_SLOTS = ['primary', 'backup'] as const
export type AttemptSlot = (typeof ATTEMPT_SLOTS)[number]

export const ATTEMPT_STATES = ['submitting', 'accepted', 'refused', 'unknown'] as const
export type AttemptState = (typeof ATTEMPT_STATES)[number]

/** One recorded try to deliver a page (`spine.page_delivery_attempts`,
 *  issue 562). `observed_at` is null iff `state === 'submitting'`; `accepted`
 *  means only that the provider took the message (ruling 302), never that a
 *  human acknowledged the page. */
export type DispatchAttempt = {
  slot: AttemptSlot
  try_no: 1 | 2
  state: AttemptState
  seat_ref: string
  created_at: string
  observed_at: string | null
}

/** The wire contract, mirroring `console/dispatch_read.py`'s models — typed
 *  so a field the read renames breaks this file rather than blanking the
 *  surface (the siblings' fixture-honesty rule). */
export type DispatchPage = {
  page_id: string
  subject_kind: string
  subject_id: string
  card_id: string | null
  contact_ref: string
  channel: string
  sent_at: string
  ack_deadline: string
  stale_sealed_at: string | null
  manual_required_at: string | null
  attempts?: DispatchAttempt[]
  item_count?: number | null
}
export type DispatchAssignment = {
  assignment_id: string
  card_id: string
  assignee_ref: string
  assigned_at: string
  ack_deadline: string
}
/** One open last-inch follow-up and the seat that holds it
 *  (`DispatchFollowUp`; issues 1041 and 560, DD-001). Ids, a STAFF seat and
 *  two instants: never a person. */
export type DispatchFollowUp = {
  task_id: string
  notice_id: string
  card_id: string | null
  holding_id: string | null
  held_by: string | null
  held_since: string | null
  ack_due: string | null
}
export type OpenDispatch = {
  pages: DispatchPage[]
  assignments: DispatchAssignment[]
  follow_ups: DispatchFollowUp[]
}

/** THE STATES A FOLLOW-UP ROW IS SERVED IN — the read's contract
 *  (`dispatch_read.py`, `_FOLLOW_UPS`), declared once, here, for the rows
 *  and their tests:
 *    `held`      a live holding whose seat holds it now (`holding_id` and
 *                `held_by` both set);
 *    `unheld`    a live holding whose seat does not hold it now: none could
 *                be named, or the seat named has left or is a shield seat
 *                (`holding_id` set, `held_by` null);
 *    `unwritten` no holding written yet (both null).
 *  A row in none of them (a newer read's shape this screen does not know)
 *  is never guessed at: the gate below refuses the read whole. */
export const FOLLOW_UP_STATES = ['held', 'unheld', 'unwritten'] as const
export type FollowUpState = (typeof FOLLOW_UP_STATES)[number]

const isText = (v: unknown): v is string => typeof v === 'string'
const isTextOrNull = (v: unknown) => v === null || typeof v === 'string'

const ISO_INSTANT_RE =
  /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.\d+)?(?:Z|([+-])(\d{2}):(\d{2}))$/

// Migration 0134 CHECK: `seat_ref ~ '^[!-~]{1,64}$'` (ASCII printable non-space).
const SEAT_REF_RE = /^[!-~]{1,64}$/

function isDocumentHidden(): boolean {
  return document.hidden || document.visibilityState === 'hidden'
}

function isIsoInstant(v: unknown): v is string {
  if (typeof v !== 'string') return false
  const m = ISO_INSTANT_RE.exec(v)
  if (!m) return false
  const year = Number(m[1])
  const month = Number(m[2])
  const day = Number(m[3])
  const hour = Number(m[4])
  const minute = Number(m[5])
  const second = Number(m[6])
  if (month < 1 || month > 12 || day < 1 || day > 31 || hour > 23 || minute > 59 || second > 59) {
    return false
  }
  if (m[7] !== undefined) {
    const offHour = Number(m[8])
    const offMinute = Number(m[9])
    if (offHour > 23 || offMinute > 59) return false
  }
  const check = new Date(Date.UTC(year, month - 1, day))
  if (check.getUTCFullYear() !== year || check.getUTCMonth() !== month - 1 || check.getUTCDate() !== day) {
    return false
  }
  return !Number.isNaN(Date.parse(v))
}

function isValidAttempt(v: unknown): v is DispatchAttempt {
  if (typeof v !== 'object' || v === null || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  if (!Object.hasOwn(o, 'slot') || !Object.hasOwn(o, 'try_no')
      || !Object.hasOwn(o, 'state') || !Object.hasOwn(o, 'seat_ref')
      || !Object.hasOwn(o, 'created_at') || !Object.hasOwn(o, 'observed_at')) {
    return false
  }
  if (o.slot !== 'primary' && o.slot !== 'backup') return false
  if (o.try_no !== 1 && o.try_no !== 2) return false
  if (o.state !== 'submitting' && o.state !== 'accepted'
      && o.state !== 'refused' && o.state !== 'unknown') {
    return false
  }
  if (typeof o.seat_ref !== 'string' || !SEAT_REF_RE.test(o.seat_ref)) return false
  if (!isIsoInstant(o.created_at)) return false
  // Migration 0134 CHECK: `(state = 'submitting') = (observed_at IS NULL)`.
  if (o.state === 'submitting') return o.observed_at === null
  return isIsoInstant(o.observed_at)
}

function isValidPage(v: unknown): v is DispatchPage {
  if (typeof v !== 'object' || v === null || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  if (!Object.hasOwn(o, 'manual_required_at')
      || !(o.manual_required_at === null || typeof o.manual_required_at === 'string')) {
    return false
  }
  if (Object.hasOwn(o, 'attempts') && o.attempts !== undefined) {
    if (!Array.isArray(o.attempts)) return false
    const seen = new Set<string>()
    for (const item of o.attempts) {
      if (!isValidAttempt(item)) return false
      const key = `${item.slot}:${item.try_no}`
      if (seen.has(key)) return false
      seen.add(key)
    }
  }
  if (Object.hasOwn(o, 'item_count') && o.item_count !== undefined && o.item_count !== null) {
    if (o.subject_kind !== 'record_request_unanswered'
        || typeof o.item_count !== 'number'
        || !Number.isInteger(o.item_count)
        || !Number.isSafeInteger(o.item_count)
        || Object.is(o.item_count, -0)
        || o.item_count < 0) {
      return false
    }
  }
  return true
}

function validDispatch(got: unknown): got is OpenDispatch {
  if (typeof got !== 'object' || got === null || Array.isArray(got)) return false
  const o = got as Record<string, unknown>
  if (!Object.hasOwn(o, 'pages') || !Array.isArray(o.pages)) return false
  if (!Object.hasOwn(o, 'assignments') || !Array.isArray(o.assignments)) return false
  if (!Object.hasOwn(o, 'follow_ups') || !Array.isArray(o.follow_ups)) return false
  return o.pages.every(isValidPage)
    && o.follow_ups.every((f) => followUpState(f as DispatchFollowUp) !== null)
}

/** Honest operator description of each closed `DispatchAttempt.state`
 *  (issue 562, ruling 302; `DRAFT, not locked` operator chrome). */
function attemptStateNote(state: AttemptState): string {
  switch (state) {
    case 'submitting':
      return 'send in flight — no provider answer yet'
    case 'accepted':
      return 'provider took the message — not human acknowledgment'
    case 'refused':
      return 'provider refused — nobody was told by this attempt'
    case 'unknown':
      return 'provider outcome unknown — may or may not have arrived'
  }
}

/** Which declared state a served row is in, or null for none. Reads only
 *  the declared fields, so a field a newer read adds changes nothing. */
export function followUpState(f: DispatchFollowUp): FollowUpState | null {
  if (typeof f !== 'object' || f === null || Array.isArray(f)) return null
  if (!Object.hasOwn(f, 'task_id') || !Object.hasOwn(f, 'notice_id')
      || !Object.hasOwn(f, 'card_id') || !Object.hasOwn(f, 'holding_id')
      || !Object.hasOwn(f, 'held_by') || !Object.hasOwn(f, 'held_since')
      || !Object.hasOwn(f, 'ack_due')) {
    return null
  }
  if (!isText(f.task_id) || !isText(f.notice_id)
      || !isTextOrNull(f.card_id)
      || !(f.held_since === null || isIsoInstant(f.held_since))
      || !(f.ack_due === null || isIsoInstant(f.ack_due))) {
    return null
  }
  if (isText(f.holding_id) && isText(f.held_by)) return 'held'
  if (isText(f.holding_id) && f.held_by === null) return 'unheld'
  if (f.holding_id === null && f.held_by === null) return 'unwritten'
  return null
}

/** WHO IS AT THE SEAT — the server's own answer, passed down from the
 *  shell's whoami. Structurally identical to the siblings' `Seat` and
 *  deliberately NOT imported from one (reaching into a sibling component is
 *  the coupling the house declines). A LABEL ONLY: the name the server
 *  records comes from the signed cookie, and nothing here can name one. */
export type Seat = { handle: string; display_name: string }

/** THE ELAPSED AGE — the siblings' helper, body-identical (NaN → '',
 *  clamped at 0, LARGEST UNIT ONLY — the coarse rung is deliberate and its
 *  refinement is docketed and his; `Escalations.tsx:82-91` carries the
 *  whole argument). Kept local, the house's own convention: reaching into
 *  another's helper is the coupling the house declines. */
function age(iso: string): string {
  const opened = new Date(iso).getTime()
  if (Number.isNaN(opened)) return ''
  const mins = Math.max(0, Math.floor((Date.now() - opened) / 60000))
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  return `${Math.floor(hours / 24)}d`
}

/** The deadline's state word — the machine's own clock rendered, never a
 *  loudness: amber on this surface is gated on `stale_sealed_at`, the mark
 *  the sweep itself sealed, and a client-clock comparison must not earn what
 *  only the record's mark earns (the `high_need` boolean's own law). */
function ackState(deadline: string): string {
  const due = new Date(deadline).getTime()
  if (Number.isNaN(due)) return ''
  return due < Date.now() ? 'ack overdue' : 'ack due'
}

/** THE HOLD'S DURATION (§7.5) — the SAME number as `--dur-hold-sign` and as
 *  every sibling's `HOLD_MS`; `test_console_design.py::test_the_CLOCK_THAT_
 *  COMMITS_matches_the_ring_it_draws` collects every one and holds them all
 *  equal to the token. Reduced motion does not touch it — the ring carries
 *  `data-safety-motion` and this timer is plain JS; it is deliberation
 *  time, not decoration. */
export const HOLD_MS = 900

/** Bounded cancel-drain, trailing-click suppression, and post-outcome-switch
 *  pointer settling window (matching `--dur-hold-drain: 450ms` in
 *  `console-tokens.css`; tracked with `Date.now()` so zero extra `setTimeout`
 *  timers exist on this surface). */
const CANCEL_DRAIN_MS = 450
const SUPPRESS_CLICK_MS = 450
/** Pointer press duration threshold distinguishing an aborted mid-hold from a
 *  deliberate short click that opens the issue 961 confirm step. */
const ABORTED_HOLD_CLICK_MS = 250
/** Maximum target rect shift (px) tolerated while held before cancelling. */
const SHIFT_TOLERANCE_PX = 4
const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`
const CANCEL = 'Cancel'

/** WHICH ROW AN ACT LANDS ON, in the accessibility tree (issue 1090). A
 *  screen-reader user moving by control hears its name and its description,
 *  never the row above it, so with two rows every box and hold read alike.
 *  Each control in a row is NAMED by what the row already shows as its
 *  identity (`name`: the ids of those elements), then its own label, and
 *  DESCRIBED by the row's meta line (`description`), then the weight-note it
 *  already named. `act` is a hold's own id, so its label stays whole after the
 *  row's. Ids only, keyed by the act's own identity: no new words. */
type Named = { act: string; name: string; description: string }

/** A page row's ids: its breach class and its subject (the name), and its
 *  meta line (the description). */
const pageIds = (id: string) => ({
  who: `page-who-${id}`, subject: `page-subject-${id}`, meta: `page-meta-${id}`,
})
const pageNamed = (id: string, act: string): Named => ({
  act, name: `${pageIds(id).who} ${pageIds(id).subject}`, description: pageIds(id).meta,
})
/** An assignment row's ids: its card (the name) and its own meta line (the
 *  description; never the on-behalf lead clause, which wears the same class). */
const assignmentIds = (id: string) => ({
  who: `assignment-who-${id}`, meta: `assignment-meta-${id}`,
})
const assignmentNamed = (id: string, act: string): Named => ({
  act, name: assignmentIds(id).who, description: assignmentIds(id).meta,
})

/** THE CEREMONY, SHARED BY THIS LANE'S ACTS — §7.5's 900ms hold paired with
 *  issue 961's accessible two-separate-presses confirm step (`Enter` or short
 *  click opens `.confirmstep`, moving focus to the group, never onto Confirm;
 *  only activating Confirm commits). One local component so a second dialect
 *  of the ceremony is impossible on this surface by construction. */
const SAME_POINT_RADIUS_PX = 24
const PARKED_MOUSE_MOVE_PX = 4
const TOUCH_FUZZ_PX = 12
const REFLOW_MOVE_PX = 8
const CANCEL_RECT_TTL_MS = 3000
const CANCEL_RECT_CAP = 8
const DISPLACED_GUARD_TTL_MS = 3000
const WHEEL_SCROLL_WINDOW_MS = 150

type ScreenPoint = { x: number; y: number }
type ViewportRect = { left: number; top: number; right: number; bottom: number }
type VisualViewportSnap = { offsetLeft: number; offsetTop: number; scale: number }
type TimedRect = { rect: ViewportRect; at: number }
type CancelDisplacedNonTouch = {
  rects: ViewportRect[]
  anchor: ScreenPoint | null
}
type ConfirmPointerAct = {
  pointerId: number | null
  pointerType: string
  blocked: boolean
  endedAt: number | null
}
type DisplacedFieldGuard = {
  rects: ViewportRect[]
  priorHoldRect: ViewportRect | null
  scrollY: number
  refused: boolean
  refusedAt: number | null
  outsideAnchor: ScreenPoint | null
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

function sameRect(a: ViewportRect, b: ViewportRect): boolean {
  return Math.abs(a.left - b.left) <= 0.5
    && Math.abs(a.top - b.top) <= 0.5
    && Math.abs(a.right - b.right) <= 0.5
    && Math.abs(a.bottom - b.bottom) <= 0.5
}

function rectShifted(a: ViewportRect | null, b: ViewportRect | null): boolean {
  if (!a || !b) return false
  return Math.hypot(b.left - a.left, b.top - a.top) > SHIFT_TOLERANCE_PX
    || Math.hypot(b.right - a.right, b.bottom - a.bottom) > SHIFT_TOLERANCE_PX
}

function isConfirmPointerActLive(act: ConfirmPointerAct | null, now: number): boolean {
  if (!act) return false
  if (act.endedAt === null) return true
  return now - act.endedAt <= CANCEL_DRAIN_MS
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

function isNonPrimaryPointer(ev: {
  button?: number
  isPrimary?: boolean
  isTrusted?: boolean
  pointerType?: string
  pointerId?: number
  nativeEvent?: { isTrusted?: boolean }
}): boolean {
  if (typeof ev.button === 'number' && ev.button !== 0) return true
  return isSecondaryPointer(ev)
}

function HoldToSign(
  {
    ready,
    sending = false,
    seatEpoch = 0,
    draftKey,
    settleSignal = 0,
    displacedGuards,
    guardKey,
    label,
    small,
    weightId,
    named,
    onCommit,
    children,
  }: {
    ready: boolean
    sending?: boolean
    seatEpoch?: number
    draftKey?: string
    settleSignal?: number
    displacedGuards?: Map<string, DisplacedFieldGuard>
    guardKey?: string
    label: string
    small: string
    weightId: string
    named?: Named
    onCommit: () => Promise<void> | void
    children: React.ReactNode
  },
) {
  const [holding, setHolding] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [localSending, setLocalSending] = useState(false)
  const busy = sending || localSending
  const mountedRef = useRef(true)
  const confirmingRef = useRef(false)
  const inFlightRef = useRef(false)
  const flightIdRef = useRef(0)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const activeHoldCleanupRef = useRef<(() => void) | null>(null)
  const completedPointerPendingRelease = useRef(false)
  const completedPointerId = useRef<number | null>(null)
  const leftWhileCompletedRef = useRef(false)
  const completedCleanupRef = useRef<(() => void) | null>(null)
  const abortedPointerPendingRelease = useRef(false)
  const abortedPointerId = useRef<number | null>(null)
  const abortedCleanupRef = useRef<(() => void) | null>(null)
  const suppressClickUntil = useRef(0)
  const cancelDrainUntil = useRef(0)
  const cancelClickUntil = useRef(0)
  const settleUntil = useRef(0)
  const holdStartedAt = useRef(0)
  const holdStartRectRef = useRef<ViewportRect | null>(null)
  const pointerHold = useRef(false)
  const activePointerId = useRef<number | null>(null)
  const activeHoldPointRef = useRef<ScreenPoint | null>(null)
  const activeHoldPointerTypeRef = useRef('')
  const activeHoldVvRef = useRef<VisualViewportSnap | null>(null)
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const confirmBtnRef = useRef<HTMLButtonElement | null>(null)
  const cancelBtnRef = useRef<HTMLButtonElement | null>(null)
  const readyRef = useRef(ready)
  const sendingRef = useRef(busy)
  const seatEpochRef = useRef(seatEpoch)
  const onCommitRef = useRef(onCommit)
  const draftKeyRef = useRef(draftKey)
  const settleSignalRef = useRef(settleSignal)
  const startedDraftKeyRef = useRef<string | undefined>(draftKey)
  const startedSettleSignalRef = useRef(settleSignal)
  const startedSeatEpochRef = useRef(seatEpoch)
  const stepDraftKeyRef = useRef<string | undefined>(draftKey)
  const stepSettleSignalRef = useRef(settleSignal)
  const stepSeatEpochRef = useRef(seatEpoch)
  const staleConfirmRef = useRef(false)
  const returnFocusRef = useRef(false)
  const lastSeatEpochRef = useRef(seatEpoch)
  const pendingSeatSwitchPointerRef = useRef<{ pointerId: number | null } | null>(null)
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
  sendingRef.current = busy
  seatEpochRef.current = seatEpoch
  onCommitRef.current = onCommit
  draftKeyRef.current = draftKey
  settleSignalRef.current = settleSignal

  if (lastSeatEpochRef.current !== seatEpoch) {
    lastSeatEpochRef.current = seatEpoch
    const stillDownPointer =
      (timer.current !== null && pointerHold.current)
        ? { pointerId: activePointerId.current }
        : completedPointerPendingRelease.current
          ? { pointerId: completedPointerId.current }
          : abortedPointerPendingRelease.current
            ? { pointerId: abortedPointerId.current }
            : null
    flightIdRef.current += 1
    inFlightRef.current = false
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    activeHoldCleanupRef.current?.()
    activeHoldCleanupRef.current = null
    completedCleanupRef.current?.()
    completedCleanupRef.current = null
    abortedCleanupRef.current?.()
    abortedCleanupRef.current = null
    pointerHold.current = false
    activePointerId.current = null
    holdStartRectRef.current = null
    activeHoldPointRef.current = null
    activeHoldPointerTypeRef.current = ''
    activeHoldVvRef.current = null
    holdStartedAt.current = 0
    completedPointerPendingRelease.current = false
    completedPointerId.current = null
    leftWhileCompletedRef.current = false
    abortedPointerPendingRelease.current = stillDownPointer !== null
    abortedPointerId.current = stillDownPointer ? stillDownPointer.pointerId : null
    pendingSeatSwitchPointerRef.current = stillDownPointer
    suppressClickUntil.current = 0
    cancelDrainUntil.current = 0
    cancelClickUntil.current = 0
    settleUntil.current = 0
    confirmingRef.current = false
    staleConfirmRef.current = false
    returnFocusRef.current = false
    lastHoldTapPointRef.current = null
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
    confirmReadyAtRef.current = 0
    confirmPointerActRef.current = null
    if (holding) setHolding(false)
    if (confirming) setConfirming(false)
    if (localSending) setLocalSending(false)
  }

  if (lastSettleSignal.current !== settleSignal) {
    lastSettleSignal.current = settleSignal
    if (settleSignal > 0) {
      settleUntil.current = Date.now() + CANCEL_DRAIN_MS
    }
  }

  const clearConfirmPointerState = useCallback(() => {
    confirmPointerActRef.current = null
  }, [])

  const resetConfirmGuards = useCallback(() => {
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
    confirmReadyAtRef.current = 0
    clearConfirmPointerState()
  }, [clearConfirmPointerState])

  const clearPostCommitPointerWatcher = useCallback(() => {
    completedCleanupRef.current?.()
    completedCleanupRef.current = null
    completedPointerPendingRelease.current = false
    completedPointerId.current = null
    leftWhileCompletedRef.current = false
  }, [])

  const clearAbortPointerWatcher = useCallback(() => {
    abortedCleanupRef.current?.()
    abortedCleanupRef.current = null
    abortedPointerPendingRelease.current = false
    abortedPointerId.current = null
  }, [])

  const watchPostCommitPointer = useCallback((pointerId: number | null) => {
    clearPostCommitPointerWatcher()
    completedPointerPendingRelease.current = true
    completedPointerId.current = pointerId
    leftWhileCompletedRef.current = false
    const onPointerEnd = (ev: PointerEvent) => {
      if (isSecondaryPointer(ev)) return
      if (
        completedPointerId.current !== null
        && typeof ev.pointerId === 'number'
        && ev.pointerId !== completedPointerId.current
      ) {
        return
      }
      clearPostCommitPointerWatcher()
      if (ev.type === 'pointercancel') {
        suppressClickUntil.current = 0
        return
      }
      const btn = control.current
      const isDisabled = !btn || btn.disabled || sendingRef.current || inFlightRef.current
      if (isDisabled) {
        // Order A: pointer lifted while button was disabled -> browser emits no
        // compat click, so clear trailing-click suppression immediately.
        suppressClickUntil.current = 0
        return
      }
      // Order B: fast refusal re-enabled the button before finger lifted ->
      // suppress ONLY this completing press's trailing compat click (<= 450ms).
      const pad = ev.pointerType === 'touch' ? TOUCH_FUZZ_PX : 0
      if (isInsideElement(btn, ev, pad)) {
        suppressClickUntil.current = Date.now() + SUPPRESS_CLICK_MS
      } else {
        suppressClickUntil.current = 0
      }
    }
    const teardown = () => {
      clearPostCommitPointerWatcher()
      suppressClickUntil.current = 0
    }
    const onVisibilityChange = () => {
      if (isDocumentHidden()) teardown()
    }
    window.addEventListener('pointerup', onPointerEnd, true)
    window.addEventListener('pointercancel', onPointerEnd, true)
    window.addEventListener('blur', teardown)
    window.addEventListener('pagehide', teardown)
    document.addEventListener('visibilitychange', onVisibilityChange)
    completedCleanupRef.current = () => {
      window.removeEventListener('pointerup', onPointerEnd, true)
      window.removeEventListener('pointercancel', onPointerEnd, true)
      window.removeEventListener('blur', teardown)
      window.removeEventListener('pagehide', teardown)
      document.removeEventListener('visibilitychange', onVisibilityChange)
    }
  }, [clearPostCommitPointerWatcher])

  const watchAbortedPointerRelease = useCallback((pointerId: number | null) => {
    clearAbortPointerWatcher()
    abortedPointerPendingRelease.current = true
    abortedPointerId.current = pointerId
    const onPointerEnd = (ev: PointerEvent) => {
      if (isSecondaryPointer(ev)) return
      if (
        abortedPointerId.current !== null
        && typeof ev.pointerId === 'number'
        && ev.pointerId !== abortedPointerId.current
      ) {
        return
      }
      clearAbortPointerWatcher()
      if (ev.type === 'pointercancel') {
        suppressClickUntil.current = 0
        return
      }
      const btn = control.current
      const isDisabled = !btn || btn.disabled || sendingRef.current || inFlightRef.current
      if (isDisabled) {
        suppressClickUntil.current = 0
        return
      }
      const pad = ev.pointerType === 'touch' ? TOUCH_FUZZ_PX : 0
      if (isInsideElement(btn, ev, pad)) {
        suppressClickUntil.current = Date.now() + SUPPRESS_CLICK_MS
      } else {
        suppressClickUntil.current = 0
      }
    }
    const teardown = () => {
      clearAbortPointerWatcher()
      suppressClickUntil.current = 0
    }
    const onVisibilityChange = () => {
      if (isDocumentHidden()) teardown()
    }
    window.addEventListener('pointerup', onPointerEnd, true)
    window.addEventListener('pointercancel', onPointerEnd, true)
    window.addEventListener('blur', teardown)
    window.addEventListener('pagehide', teardown)
    document.addEventListener('visibilitychange', onVisibilityChange)
    abortedCleanupRef.current = () => {
      window.removeEventListener('pointerup', onPointerEnd, true)
      window.removeEventListener('pointercancel', onPointerEnd, true)
      window.removeEventListener('blur', teardown)
      window.removeEventListener('pagehide', teardown)
      document.removeEventListener('visibilitychange', onVisibilityChange)
    }
  }, [clearAbortPointerWatcher])

  useEffect(() => {
    const pending = pendingSeatSwitchPointerRef.current
    if (!pending) return
    pendingSeatSwitchPointerRef.current = null
    if (abortedPointerPendingRelease.current && abortedPointerId.current === pending.pointerId) {
      watchAbortedPointerRelease(pending.pointerId)
    }
  }, [seatEpoch, watchAbortedPointerRelease])

  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    activeHoldCleanupRef.current?.()
    activeHoldCleanupRef.current = null
    pointerHold.current = false
    activePointerId.current = null
    holdStartRectRef.current = null
    activeHoldPointRef.current = null
    activeHoldPointerTypeRef.current = ''
    activeHoldVvRef.current = null
    holdStartedAt.current = 0
    if (mountedRef.current) setHolding(false)
  }, [])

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
    if (abortedPointerPendingRelease.current) {
      return typeof ev.pointerId === 'number'
        && abortedPointerId.current !== null
        && ev.pointerId !== abortedPointerId.current
    }
    return false
  }, [])

  const abortHold = useCallback((
    clearCompletedClick = false,
    alwaysDrain = true,
    watchRelease = false,
  ) => {
    const wasHolding = timer.current !== null
    const wasPointer = pointerHold.current
    const savedPointerId = activePointerId.current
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
      if (watchRelease && wasPointer) {
        watchAbortedPointerRelease(savedPointerId)
      }
    } else if (clearCompletedClick) {
      lastHoldTapPointRef.current = null
      clearPostCommitPointerWatcher()
      clearAbortPointerWatcher()
      suppressClickUntil.current = 0
    } else if (alwaysDrain) {
      lastHoldTapPointRef.current = null
    }
  }, [stop, watchAbortedPointerRelease, clearPostCommitPointerWatcher, clearAbortPointerWatcher])

  const cancelLeave = useCallback(() => {
    if (timer.current === null && completedPointerPendingRelease.current) {
      leftWhileCompletedRef.current = true
      return
    }
    abortHold(false, true, true)
  }, [abortHold])

  const cancelInterrupt = useCallback(() => abortHold(false, true, true), [abortHold])
  const cancelPointerCancel = useCallback(() => abortHold(false, true, false), [abortHold])
  const cancelBlur = useCallback(() => {
    const canClearCompleted = !sendingRef.current
      && !inFlightRef.current
      && !completedPointerPendingRelease.current
      && !abortedPointerPendingRelease.current
    abortHold(canClearCompleted, true, true)
  }, [abortHold])
  const releasePointer = useCallback(() => abortHold(false, false, false), [abortHold])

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

  const closeStep = useCallback((dismissed: boolean) => {
    if (sendingRef.current || inFlightRef.current) return
    confirmingRef.current = false
    staleConfirmRef.current = false
    resetConfirmGuards()
    if (dismissed) {
      focusWithoutDisplacing(control.current)
    }
    if (mountedRef.current) setConfirming(false)
  }, [resetConfirmGuards])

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
    mountedRef.current = true
    return () => {
      mountedRef.current = false
      stop()
      clearPostCommitPointerWatcher()
      clearAbortPointerWatcher()
    }
  }, [stop, clearPostCommitPointerWatcher, clearAbortPointerWatcher])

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
      if (!isDocumentHidden()) return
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

  useEffect(() => {
    if (!ready) {
      abortHold(false, true, true)
      if (!busy && !inFlightRef.current) {
        confirmingRef.current = false
        staleConfirmRef.current = false
        resetConfirmGuards()
        setConfirming(false)
      } else if (confirmingRef.current) {
        staleConfirmRef.current = true
      }
    }
  }, [ready, busy, abortHold, resetConfirmGuards])

  useEffect(() => {
    if (busy) {
      stop()
      clearConfirmPointerState()
    } else if (!inFlightRef.current && staleConfirmRef.current) {
      confirmingRef.current = false
      staleConfirmRef.current = false
      resetConfirmGuards()
      setConfirming(false)
    }
  }, [busy, stop, clearConfirmPointerState, resetConfirmGuards])

  useEffect(() => {
    if (lastDraft.current !== draftKey) {
      lastDraft.current = draftKey
      abortHold(false, true, true)
      if (!sendingRef.current && !inFlightRef.current) {
        confirmingRef.current = false
        staleConfirmRef.current = false
        resetConfirmGuards()
        setConfirming(false)
      } else if (confirmingRef.current) {
        staleConfirmRef.current = true
      }
    }
  }, [draftKey, abortHold, resetConfirmGuards])

  useEffect(() => {
    if (lastEffectSettle.current !== settleSignal) {
      lastEffectSettle.current = settleSignal
      if (settleSignal > 0) {
        abortHold(false, true, true)
        if (!sendingRef.current && !inFlightRef.current) {
          confirmingRef.current = false
          staleConfirmRef.current = false
          resetConfirmGuards()
          setConfirming(false)
        } else if (confirmingRef.current) {
          staleConfirmRef.current = true
        }
      }
    }
  }, [settleSignal, abortHold, resetConfirmGuards])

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
        if (lastReflowBurstAtRef.current !== null) scrolledSinceResize = true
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
      if (isNonTouch) noteNonTouchMove(pt)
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
        } else if (!isNearPoint(pt, reflowAnchorPointRef.current, REFLOW_MOVE_PX) && !inFormerCancel) {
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
      if (isNonPrimaryPointer(ev) || ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return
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
      if (!confirmPointerActRef.current) return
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
    const onWindowBlur = () => clearConfirmPointerState()
    const onLeavePage = () => {
      clearConfirmPointerState()
      closeStep(false)
    }
    const onVisibilityChange = () => {
      if (isDocumentHidden()) onLeavePage()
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
    window.addEventListener('pagehide', onLeavePage)
    window.addEventListener('popstate', onLeavePage)
    document.addEventListener('visibilitychange', onVisibilityChange)
    const vv = validVisualViewport()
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
      window.removeEventListener('pagehide', onLeavePage)
      window.removeEventListener('popstate', onLeavePage)
      document.removeEventListener('visibilitychange', onVisibilityChange)
      vv?.removeEventListener?.('scroll', onScroll)
      vv?.removeEventListener?.('resize', onResize)
      ro?.disconnect()
    }
  }, [confirming, clearConfirmPointerState, matchesConfirmPointer, pruneCancelPrevRects, closeStep])

  useEffect(() => {
    if (!returnFocusRef.current || confirming || busy) return
    returnFocusRef.current = false
    focusControlOrRefusal()
  }, [confirming, busy, focusControlOrRefusal])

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
    confirmReadyAtRef.current = Math.max(confirmReadyAtRef.current, Date.now() + CANCEL_DRAIN_MS)
  }

  const commit = async () => {
    const wasPointer = pointerHold.current
    const pointerId = activePointerId.current
    const holdPoint = activeHoldPointRef.current
    const holdPointerType = activeHoldPointerTypeRef.current
    const holdVv = activeHoldVvRef.current
    const startRect = holdStartRectRef.current
    lastHoldTapPointRef.current = null
    stop()
    if (
      draftKeyRef.current !== startedDraftKeyRef.current
      || settleSignalRef.current !== startedSettleSignalRef.current
      || seatEpochRef.current !== startedSeatEpochRef.current
      || rectShifted(startRect, readRect(control.current))
      || !isHoldContactIntact(control.current, wasPointer ? holdPoint : null, holdPointerType, wasPointer ? holdVv : null)
    ) {
      const now = Date.now()
      cancelDrainUntil.current = now + CANCEL_DRAIN_MS
      cancelClickUntil.current = now + CANCEL_DRAIN_MS
      if (wasPointer) watchAbortedPointerRelease(pointerId)
      return
    }
    if (!readyRef.current || sendingRef.current || inFlightRef.current) return
    confirmingRef.current = false
    staleConfirmRef.current = false
    resetConfirmGuards()
    if (mountedRef.current) setConfirming(false)
    snapshotDisplacedFields()
    const at = document.activeElement
    const act = control.current?.closest('.escact')
    const hadFocus = !at || at === document.body || at === control.current || Boolean(act && act.contains(at))
    if (wasPointer) {
      watchPostCommitPointer(pointerId)
    }
    const flightId = ++flightIdRef.current
    const epoch = seatEpochRef.current
    inFlightRef.current = true
    if (mountedRef.current) setLocalSending(true)
    try {
      await onCommitRef.current()
    } finally {
      if (flightIdRef.current === flightId && seatEpochRef.current === epoch) {
        inFlightRef.current = false
        if (mountedRef.current) setLocalSending(false)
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
  }

  function start(
    source: 'pointer' | 'key',
    pointerId: number | null = null,
    contactPoint: ScreenPoint | null = null,
    pointerType = '',
  ) {
    if (!readyRef.current || sendingRef.current || inFlightRef.current || timer.current !== null) return
    const now = Date.now()
    if (now < cancelDrainUntil.current || (source === 'pointer' && now < settleUntil.current)) {
      if (source === 'pointer') {
        clearPostCommitPointerWatcher()
        suppressClickUntil.current = 0
        lastHoldTapPointRef.current = null
        watchAbortedPointerRelease(pointerId)
      }
      return
    }
    clearPostCommitPointerWatcher()
    clearAbortPointerWatcher()
    suppressClickUntil.current = 0
    if (confirmingRef.current) {
      confirmingRef.current = false
      staleConfirmRef.current = false
      resetConfirmGuards()
      if (mountedRef.current) setConfirming(false)
    }
    pointerHold.current = source === 'pointer'
    activePointerId.current = source === 'pointer' ? pointerId : null
    holdStartRectRef.current = readRect(control.current)
    activeHoldPointRef.current = source === 'pointer' ? contactPoint : null
    activeHoldPointerTypeRef.current = source === 'pointer' ? pointerType : ''
    activeHoldVvRef.current = source === 'pointer' ? readVisualViewportSnap() : null
    holdStartedAt.current = source === 'pointer' ? now : 0
    startedDraftKeyRef.current = draftKeyRef.current
    startedSettleSignalRef.current = settleSignalRef.current
    startedSeatEpochRef.current = seatEpochRef.current
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
    const onHoldWindowBlur = () => abortHold(false, true, false)
    const onHoldHide = () => abortHold(false, true, false)
    const onHoldVisibilityChange = () => {
      if (isDocumentHidden()) onHoldHide()
    }
    const onHoldPopState = () => abortHold(false, true, true)
    const onHoldViewportShift = () => {
      if (timer.current === null) return
      if (
        rectShifted(holdStartRectRef.current, readRect(control.current))
        || !isHoldContactIntact(
          control.current,
          pointerHold.current ? activeHoldPointRef.current : null,
          activeHoldPointerTypeRef.current,
          pointerHold.current ? activeHoldVvRef.current : null,
        )
      ) {
        abortHold(false, true, true)
      }
    }
    window.addEventListener('blur', onHoldWindowBlur)
    window.addEventListener('pagehide', onHoldHide)
    window.addEventListener('popstate', onHoldPopState)
    document.addEventListener('visibilitychange', onHoldVisibilityChange)
    window.addEventListener('scroll', onHoldViewportShift, { capture: true, passive: true })
    window.addEventListener('resize', onHoldViewportShift, { passive: true })
    const holdVv = validVisualViewport()
    holdVv?.addEventListener?.('scroll', onHoldViewportShift, { passive: true })
    holdVv?.addEventListener?.('resize', onHoldViewportShift, { passive: true })
    if (source === 'pointer') {
      const onHoldPointerUp = (ev: PointerEvent) => {
        if (timer.current === null || !pointerHold.current) return
        if (isSecondaryPointer(ev) || ignorePointerEvent(ev)) return
        const pad = ev.pointerType === 'touch' ? TOUCH_FUZZ_PX : 0
        if (!isInsideElement(control.current, ev, pad)) {
          abortHold(false, true, false)
        }
      }
      const onHoldPointerCancel = (ev: PointerEvent) => {
        if (timer.current === null || !pointerHold.current) return
        if (isSecondaryPointer(ev) || ignorePointerEvent(ev)) return
        abortHold(false, true, false)
      }
      const onHoldPointerMove = (ev: PointerEvent) => {
        if (timer.current === null || !pointerHold.current) return
        if (isSecondaryPointer(ev) || ignorePointerEvent(ev)) return
        if (rectShifted(holdStartRectRef.current, readRect(control.current))) {
          abortHold(false, true, true)
          return
        }
        if (!hasPointCoords(ev)) return
        const pt: ScreenPoint = { x: ev.clientX, y: ev.clientY }
        const vvSnap = readVisualViewportSnap()
        activeHoldPointRef.current = pt
        activeHoldVvRef.current = vvSnap
        const pType = ev.pointerType || activeHoldPointerTypeRef.current
        if (!isHoldContactIntact(control.current, pt, pType, vvSnap)) {
          abortHold(false, true, true)
        }
      }
      window.addEventListener('pointerup', onHoldPointerUp, true)
      window.addEventListener('pointercancel', onHoldPointerCancel, true)
      window.addEventListener('pointermove', onHoldPointerMove, { capture: true, passive: true })
      activeHoldCleanupRef.current = () => {
        window.removeEventListener('blur', onHoldWindowBlur)
        window.removeEventListener('pagehide', onHoldHide)
        window.removeEventListener('popstate', onHoldPopState)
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
        window.removeEventListener('pagehide', onHoldHide)
        window.removeEventListener('popstate', onHoldPopState)
        document.removeEventListener('visibilitychange', onHoldVisibilityChange)
        window.removeEventListener('scroll', onHoldViewportShift, { capture: true })
        window.removeEventListener('resize', onHoldViewportShift)
        holdVv?.removeEventListener?.('scroll', onHoldViewportShift)
        holdVv?.removeEventListener?.('resize', onHoldViewportShift)
      }
    }
  }

  function openStep(openPoint: ScreenPoint | null = null) {
    if (!readyRef.current || confirmingRef.current || sendingRef.current || inFlightRef.current) return
    const stillDownPointer =
      (timer.current !== null && pointerHold.current)
        ? { pointerId: activePointerId.current }
        : completedPointerPendingRelease.current
          ? { pointerId: completedPointerId.current }
          : abortedPointerPendingRelease.current
            ? { pointerId: abortedPointerId.current }
            : null
    if (timer.current !== null) stop()
    clearPostCommitPointerWatcher()
    clearAbortPointerWatcher()
    suppressClickUntil.current = 0
    if (stillDownPointer !== null) {
      watchAbortedPointerRelease(stillDownPointer.pointerId)
    }
    resetConfirmGuards()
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
    staleConfirmRef.current = false
    stepDraftKeyRef.current = draftKeyRef.current
    stepSettleSignalRef.current = settleSignalRef.current
    stepSeatEpochRef.current = seatEpochRef.current
    confirmingRef.current = true
    setConfirming(true)
  }

  async function confirm() {
    if (
      !readyRef.current
      || sendingRef.current
      || inFlightRef.current
      || draftKeyRef.current !== stepDraftKeyRef.current
      || settleSignalRef.current !== stepSettleSignalRef.current
      || seatEpochRef.current !== stepSeatEpochRef.current
    ) {
      return
    }
    snapshotDisplacedFields()
    const hadFocus = Boolean(stepRef.current?.contains(document.activeElement))
    const flightId = ++flightIdRef.current
    const epoch = seatEpochRef.current
    inFlightRef.current = true
    if (mountedRef.current) setLocalSending(true)
    try {
      await onCommitRef.current()
    } finally {
      if (flightIdRef.current === flightId && seatEpochRef.current === epoch) {
        inFlightRef.current = false
        if (mountedRef.current) setLocalSending(false)
        const at = document.activeElement
        const stillHere = !at || at === document.body || Boolean(stepRef.current?.contains(at))
        returnFocusRef.current = hadFocus && stillHere
        confirmingRef.current = false
        staleConfirmRef.current = false
        resetConfirmGuards()
        if (mountedRef.current) setConfirming(false)
      }
    }
  }

  const confirmId = named ? `${named.act}-confirm` : undefined
  return (
    <div className="actrow">
      <button
        type="button"
        ref={control}
        // a row's hold names its row first (issue 1090); the assign form,
        // which is no row, passes no `named` and stays as it was
        id={named && named.act}
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready || busy}
        aria-labelledby={named && `${named.name} ${named.act}`}
        aria-describedby={named ? `${named.description} ${weightId}` : weightId}
        // POINTER-HOLD OR SPACE-HOLD, OR TWO SEPARATE PRESSES (issue 961):
        // Enter or a short click opens `.confirmstep` without committing;
        // only activating Confirm or completing the 900ms hold commits.
        onPointerDown={(ev) => {
          if (isNonPrimaryPointer(ev) || ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return
          if (isBlockedByDisplacedField(ev)) {
            ev.preventDefault()
            return
          }
          if (!readyRef.current || sendingRef.current || inFlightRef.current || timer.current !== null) return
          const pt = hasPointCoords(ev) ? { x: ev.clientX, y: ev.clientY } : null
          const pid = typeof ev.pointerId === 'number' ? ev.pointerId : null
          const now = Date.now()
          if (now < cancelDrainUntil.current || now < settleUntil.current) {
            clearPostCommitPointerWatcher()
            suppressClickUntil.current = 0
            lastHoldTapPointRef.current = null
            watchAbortedPointerRelease(pid)
            return
          }
          clearPostCommitPointerWatcher()
          clearAbortPointerWatcher()
          suppressClickUntil.current = 0
          if (pt) lastHoldTapPointRef.current = pt
          start('pointer', pid, pt, ev.pointerType || '')
        }}
        onPointerUp={(ev) => {
          if (ignorePointerEvent(ev)) return
          if (hasPointCoords(ev)) {
            lastHoldTapPointRef.current = { x: ev.clientX, y: ev.clientY }
          }
          releasePointer()
        }}
        onPointerLeave={(ev) => { if (!ignorePointerEvent(ev)) cancelLeave() }}
        onPointerCancel={(ev) => { if (!ignorePointerEvent(ev)) cancelPointerCancel() }}
        onTouchMove={() => {
          if (timer.current === null || !pointerHold.current) return
          if (rectShifted(holdStartRectRef.current, readRect(control.current))) {
            abortHold(false, true, true)
          }
        }}
        onTouchCancel={() => cancelPointerCancel()}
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
            clearPostCommitPointerWatcher()
            suppressClickUntil.current = 0
            if (!leftBeforeClick) {
              lastHoldTapPointRef.current = null
              return
            }
          }
          if (abortedPointerPendingRelease.current) {
            clearAbortPointerWatcher()
            suppressClickUntil.current = 0
            lastHoldTapPointRef.current = null
            return
          }
          if (now < suppressClickUntil.current) {
            suppressClickUntil.current = 0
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
          if (ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return
          if (ev.key === 'Enter') {
            ev.preventDefault()
            if (!ev.repeat) {
              if (displacedGuards && guardKey) displacedGuards.delete(guardKey)
              lastHoldTapPointRef.current = null
              openStep(null)
            }
            return
          }
          if (ev.key === ' ') {
            ev.preventDefault()
            if (!ev.repeat) {
              if (displacedGuards && guardKey) displacedGuards.delete(guardKey)
              start('key')
            }
          }
        }}
        onKeyUp={(ev) => {
          if (ev.key === ' ') {
            ev.preventDefault()
            if (timer.current !== null && !pointerHold.current) {
              abortHold(false, true, false)
            }
          }
        }}
        onBlur={cancelBlur}
      >
        {label}
        {/* the accountability line, never optional — Round 1's unification:
            undrawn acts take `<past-participle> by {name}`, and it names the
            human whose act this is at the console. ⚑ build-authored. */}
        {/* PG-2's manual form names the acting account before submission;
            it does not establish that the act completed. ⚑ build-authored. */}
        <small>{small}</small>
        {/* THE INK RING. `data-safety-motion` is §11-A10's hook: the
            reduced-motion block does not reach it, so the 900ms stands for
            the operator who most needs the deliberation. */}
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      {/* §5.2's law — the consequence beside the button, and what the
          record will and will not say. ⚑ build-authored, per act. */}
      {children}
      {confirming && (
        <div
          role="group"
          aria-label={named ? undefined : CONFIRM(label)}
          aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
          aria-describedby={named ? named.description : weightId}
          tabIndex={-1}
          ref={stepRef}
          className="confirmstep"
          onKeyDown={(ev) => {
            clearConfirmPointerState()
            if (ev.key === 'Escape') {
              ev.preventDefault()
              if (!sendingRef.current && !inFlightRef.current) closeStep(true)
            }
          }}
          onBlur={(ev) => {
            if (sendingRef.current || inFlightRef.current) return
            const next = ev.relatedTarget
            if (!(next instanceof Node) || !stepRef.current?.contains(next)) closeStep(false)
          }}
        >
          <small>{small}</small>{' '}
          <button
            type="button"
            ref={confirmBtnRef}
            className="fill"
            id={confirmId}
            aria-labelledby={named && confirmId ? `${named.name} ${confirmId}` : undefined}
            aria-describedby={named ? named.description : weightId}
            disabled={!ready || busy}
            onPointerDown={(ev) => {
              if (isNonPrimaryPointer(ev) || ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return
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
            onContextMenu={() => clearConfirmPointerState()}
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
            disabled={busy}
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
            onClick={() => { if (!sendingRef.current && !inFlightRef.current) closeStep(true) }}
          >
            {CANCEL}
          </button>
        </div>
      )}
    </div>
  )
}

/** §7.3 / DON'T 2 — amber ATTENTION refusal with programmatic focus reachability
 *  when focus was left on `document.body` or inside this act (never stealing
 *  focus from another form or sign-in). */
function RefusalNote({ message }: { message: string | null }) {
  const ref = useRef<HTMLParagraphElement | null>(null)
  const prev = useRef<string | null>(null)
  useEffect(() => {
    const changed = message !== null && message !== prev.current
    prev.current = message
    if (!changed || !ref.current) return
    const at = document.activeElement
    const act = ref.current.closest('.escact')
    if (!at || at === document.body || (act !== null && act.contains(at))) {
      focusWithoutDisplacing(ref.current)
    }
  }, [message])
  if (!message) return null
  return <p className="refused" role="status" tabIndex={-1} ref={ref}>{message}</p>
}

/** One act's POST, the siblings' wire shape: the server's own `detail`
 *  surfaced whole (§7.3 — never narrowed), a machine fallback only when a
 *  response carries no sentence at all (⚑ build-authored fallbacks). */
async function post(url: string, body: unknown, fallback: string,
                    answer: (r: Response) => Response) {
  // The act's answer passes through its `useAct` (ruling 213, issue 534): a
  // 401 asks the session seam, and an accepted act empties the drafts it
  // carried. The act still throws its own refusal below.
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
    const parsed = await r.json().catch(() => null)
    try {
      // A validation 422's detail is a LIST, not a sentence — only a
      // string detail or structured `{ code, message }` is the server's own
      // words; anything else earns the honest fallback (door 1's note ii).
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

/** DON'T 11 / §5.9's atom, the ruled CLASS: the drawn lead clause, then one
 *  imperative naming the act being withheld. ⚑ build-authored imperatives. */
function Unsigned({ act }: { act: string }) {
  return (
    <p className="unsigned">
      Asking is free; acting signs your name. Sign in to {act}.
    </p>
  )
}

/** THE PAGE IS ANSWERED, BY NAME — `POST /pages/{id}/acknowledge` →
 *  `paging.acknowledge_page`. No reason well: the store's ack takes no
 *  reason (the header carries the law). The weight-note refuses the one
 *  claim an answered page most invites: the breach beneath it is NOT
 *  closed by this — its own row keeps its own act on its own surface. */
function AckPageAct(
  { p, seat, seatEpoch, onActed }:
  { p: DispatchPage; seat: Seat | null; seatEpoch: number; onActed: () => void },
) {
  const answer = useAct()
  // ONE `url`, the act's own: the key of its mark in flight and the
  // address `post` fetches. Each act of this lane binds it so, which is
  // also how the completion walk's census reads a screen's calls (a
  // literal bound to a name the file fetches, `walk_case.screen_calls`).
  const url = `/api/console/pages/${p.page_id}/acknowledge`
  // in flight is the seat's, not this mount's (issue 941, slice 0)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const seatEpochRef = useRef(seatEpoch)
  seatEpochRef.current = seatEpoch
  const commit = () => once(acknowledge)
  async function acknowledge() {
    const startedEpoch = seatEpochRef.current
    setRefused(null)
    try {
      // THE BODY IS EMPTY AND THE SERVER FORBIDS MORE (`AckIn`,
      // extra=forbid) — the actor comes from the session or the request
      // is refused.
      await post(url, {}, 'the acknowledgment was refused', answer)
      if (seatEpochRef.current !== startedEpoch) return
      onActed()
    } catch (err) {
      if (seatEpochRef.current !== startedEpoch) return
      const msg = visibleOrFallback(err instanceof Error ? err.message : '', 'the acknowledgment was refused')
      setRefused(msg, authEpochOf(err))
    }
  }
  if (!seat) return <Unsigned act="acknowledge this page" />
  return (
    <div className="escact">
      <HoldToSign
        ready={!sending}
        sending={sending}
        seatEpoch={seatEpoch}
        label="Hold to acknowledge the page"
        small={`acknowledged by ${seat.display_name} · sealed`}
        weightId={`weight-p-${p.page_id}`}
        named={pageNamed(p.page_id, `ack-page-${p.page_id}`)}
        onCommit={commit}
      >
        <p className="wnote" id={`weight-p-${p.page_id}`}>
          <b>The page stops waiting.</b>{' '}
          The hold is the weight.
          <span className="wmeta">
            an answer by name — never the breach beneath it closed
          </span>
        </p>
      </HoldToSign>
      <RefusalNote message={refused} />
    </div>
  )
}

type ManualOutcome = '' | 'attempted' | 'reached' | 'unreachable'

/** PG-2: the page remains unanswered, and its campus's manual path is owed.
 *  A witnessed seat records what happened; this never acknowledges the page
 *  or claims that a wire receipt reached a person. The server derives actor
 *  from the session and refuses a second record or an answered page. */
function ManualFallbackAct(
  { p, seat, seatEpoch, keptReachedSlots, displacedGuards, onActed }:
  { p: DispatchPage; seat: Seat | null; seatEpoch: number; keptReachedSlots: Set<string>; displacedGuards: Map<string, DisplacedFieldGuard>; onActed: () => void },
) {
  // the outcome is kept with the reference; once Reached is selected, the
  // reference slot stays mounted (disabled & cleared) across subsequent
  // outcome switches — including intermediate empty selections and refreshes —
  // so the Hold button never collapses upward onto the reference input's
  // coordinates (issue 3671), resetting only after an accepted submit clears
  // the form.
  const [chosen, setOutcome] = useDraft(`manual-outcome:${p.page_id}`)
  const outcome = chosen as ManualOutcome
  const [reachedRef, setReachedRef] = useDraft(`manual:${p.page_id}`)
  const [reachedSlotDraft, setReachedSlotDraft] = useDraft(`manual-slot:${p.page_id}`)
  const answer = useAct(setOutcome, setReachedRef, setReachedSlotDraft)
  const url = `/api/console/pages/${p.page_id}/manual-fallback`
  // in flight is the seat's, not this mount's (issue 941, slice 0)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const keepReachedSlot = reachedSlotDraft === '1' || keptReachedSlots.has(p.page_id)
  const [settleSignal, setSettleSignal] = useState(0)
  const prevOutcomeRef = useRef<ManualOutcome>(outcome)
  const prevSendingRef = useRef(sending)
  const crossMountSettleRef = useRef(0)
  if (prevOutcomeRef.current !== outcome) {
    const prev = prevOutcomeRef.current
    prevOutcomeRef.current = outcome
    if ((prev !== '' && outcome !== '') || (keepReachedSlot && outcome !== '' && outcome !== 'reached')) {
      crossMountSettleRef.current += 1
    }
  }
  const effectiveSettleSignal = settleSignal + crossMountSettleRef.current
  useEffect(() => {
    if (outcome === 'reached') {
      keptReachedSlots.add(p.page_id)
      if (reachedSlotDraft !== '1') setReachedSlotDraft('1')
    } else if (outcome === '' && (sending || prevSendingRef.current)) {
      keptReachedSlots.delete(p.page_id)
      if (reachedSlotDraft !== '') setReachedSlotDraft('')
    }
    prevSendingRef.current = sending
  }, [outcome, sending, p.page_id, keptReachedSlots, reachedSlotDraft, setReachedSlotDraft])
  const showReachedSlot = outcome === 'reached' || keepReachedSlot
  const ready = outcome !== '' && !sending &&
    (outcome !== 'reached' || /^[!-~]{1,64}$/.test(reachedRef))
  // issue 1090: each box and the hold are named by this page's row
  const row = pageNamed(p.page_id, `manual-hold-${p.page_id}`)
  const seatEpochRef = useRef(seatEpoch)
  seatEpochRef.current = seatEpoch

  const commit = () => once(record)
  async function record() {
    const startedEpoch = seatEpochRef.current
    setRefused(null)
    try {
      const body = outcome === 'reached'
        ? { outcome, reached_ref: reachedRef }
        : { outcome }
      await post(url, body, 'the manual-path record was refused', answer)
      if (seatEpochRef.current !== startedEpoch) return
      keptReachedSlots.delete(p.page_id)
      displacedGuards.delete(p.page_id)
      if (reachedSlotDraft !== '') setReachedSlotDraft('')
      onActed()
    } catch (err) {
      if (seatEpochRef.current !== startedEpoch) return
      const guard = displacedGuards.get(p.page_id)
      if (guard) {
        guard.refused = true
        guard.refusedAt = Date.now()
      }
      const msg = visibleOrFallback(err instanceof Error ? err.message : '', 'the manual-path record was refused')
      setRefused(msg, authEpochOf(err))
    }
  }

  return (
    <div className="escact">
      {/* DRAFT (A6): the manual-path prompt on the dispatch list. A page
          with no named backup is still described truthfully. */}
      <p className="wnote" id={`manual-weight-${p.page_id}`}>
        <b>Manual path required.</b>{' '}
        This page remains unacknowledged. Use your campus&apos;s manual path
        from its runbook now, then record what happened.
        <span className="wmeta">
          a witnessed account of the manual act — not proof of reach
        </span>
      </p>
      {seat && (
        <>
          <label className="reasonlabel" htmlFor={`manual-outcome-${p.page_id}`}
                 id={`manual-outcome-label-${p.page_id}`}>
            Outcome of manual path
          </label>
          <select
            className="reasonin"
            id={`manual-outcome-${p.page_id}`}
            aria-labelledby={`${row.name} manual-outcome-label-${p.page_id}`}
            aria-describedby={row.description}
            value={outcome}
            disabled={sending}
            onChange={(ev) => {
              const next = ev.target.value as ManualOutcome
              const prev = outcome
              displacedGuards.delete(p.page_id)
              setRefused(null)
              const willKeepReached = keepReachedSlot || prev === 'reached' || next === 'reached'
              if (willKeepReached) {
                keptReachedSlots.add(p.page_id)
                if (reachedSlotDraft !== '1') setReachedSlotDraft('1')
              }
              if (
                (prev !== '' && next !== prev)
                || (willKeepReached && next !== '' && next !== 'reached' && next !== prev)
              ) {
                setSettleSignal((n) => n + 1)
              }
              prevOutcomeRef.current = next
              setOutcome(next)
              setReachedRef('')
            }}
          >
            <option value="">Choose an outcome</option>
            <option value="attempted">Attempted</option>
            <option value="reached">Reached</option>
            <option value="unreachable">Unreachable</option>
          </select>
          {showReachedSlot && (
            <>
              <label className="reasonlabel" htmlFor={`manual-reached-${p.page_id}`}
                     id={`manual-reached-label-${p.page_id}`}>
                Reached reference
              </label>
              <input
                className="reasonin"
                id={`manual-reached-${p.page_id}`}
                aria-labelledby={`${row.name} manual-reached-label-${p.page_id}`}
                aria-describedby={row.description}
                type="text"
                maxLength={64}
                autoComplete="off"
                value={outcome === 'reached' ? reachedRef : ''}
                disabled={sending || outcome !== 'reached'}
                onChange={(ev) => {
                  if (outcome !== 'reached') return
                  displacedGuards.delete(p.page_id)
                  setRefused(null)
                  setReachedRef(ev.target.value)
                }}
              />
            </>
          )}
          <HoldToSign
            ready={ready}
            sending={sending}
            seatEpoch={seatEpoch}
            draftKey={`${outcome}\u0000${reachedRef}`}
            settleSignal={effectiveSettleSignal}
            displacedGuards={displacedGuards}
            guardKey={p.page_id}
            label="Hold to record manual path"
            small={`Record as ${seat.display_name}`}
            weightId={`manual-weight-${p.page_id}`}
            named={row}
            onCommit={commit}
          >
            <RefusalNote message={refused} />
          </HoldToSign>
        </>
      )}
    </div>
  )
}

/** THE OTHER SEAT'S LAWFUL PATH — `POST /assignments/{id}/acknowledge-
 *  on-behalf` → `assign/store.py::acknowledge_on_behalf` (the 4AM
 *  council's third fork, 2026-08-29; 0122's by-column). This CEREMONY
 *  replaced the pure withheld atom (the interim shape door 1 left): a
 *  non-assignee seat no longer meets a wall with no exit — it closes the
 *  absent assignee's ack as ITS OWN act, in its own name, with a typed
 *  reason. The lead clause keeps the atom's one load-bearing sentence:
 *  the acknowledgment itself stays the assignee's alone. */
function OnBehalfAct(
  { a, seat, seatEpoch, onActed }:
  { a: DispatchAssignment; seat: Seat; seatEpoch: number; onActed: () => void },
) {
  const [reason, setReason] = useDraft(`on-behalf:${a.assignment_id}`)
  const answer = useAct(setReason)
  const url =
    `/api/console/assignments/${a.assignment_id}/acknowledge-on-behalf`
  // in flight is the seat's, not this mount's (issue 941, slice 0)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const ready = hasVisibleCharacter(reason) && !sending
  // issue 1090: the box and the hold are named by this assignment's row
  const row = assignmentNamed(a.assignment_id, `behalf-hold-${a.assignment_id}`)
  const seatEpochRef = useRef(seatEpoch)
  seatEpochRef.current = seatEpoch
  const commit = () => once(close)
  async function close() {
    const startedEpoch = seatEpochRef.current
    setRefused(null)
    try {
      // The reason is the body's ONE fact — both names come from the
      // record (`OnBehalfIn`, extra=forbid: `by` is the session's
      // witnessed operator, `for` is the assignee on the row).
      await post(url, { reason }, 'the close was refused', answer)
      if (seatEpochRef.current !== startedEpoch) return
      onActed()
    } catch (err) {
      if (seatEpochRef.current !== startedEpoch) return
      const msg = visibleOrFallback(err instanceof Error ? err.message : '', 'the close was refused')
      setRefused(msg, authEpochOf(err))
    }
  }
  return (
    <div className="escact">
      {/* ⚑ the lead clause — the retired withheld atom's surviving
          sentence, kept because it is the law this ceremony stands on. */}
      <p className="escmeta">
        An acknowledgment is the assignee&apos;s own act — and{' '}
        <span className="mono">{a.assignee_ref}</span> is not at this seat.
      </p>
      {/* ⚑ the reason well's question, the A43 ask-class shape. */}
      <label className="reasonlabel"
             htmlFor={`behalf-${a.assignment_id}`}
             id={`behalf-label-${a.assignment_id}`}>
        Why you are closing this for {a.assignee_ref}, in your words
      </label>
      <input
        id={`behalf-${a.assignment_id}`}
        className="reasonin"
        aria-labelledby={`${row.name} behalf-label-${a.assignment_id}`}
        aria-describedby={row.description}
        value={reason}
        disabled={sending}
        onChange={(ev) => { setRefused(null); setReason(ev.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        seatEpoch={seatEpoch}
        draftKey={reason}
        label="Hold to close on their behalf"
        small={`closed on behalf by ${seat.display_name} · reason `
          + 'required · sealed'}
        weightId={`weight-b-${a.assignment_id}`}
        named={row}
        onCommit={commit}
      >
        <p className="wnote" id={`weight-b-${a.assignment_id}`}>
          <b>The ack closes on their behalf.</b>{' '}
          The hold is the weight.
          <span className="wmeta">
            your own act, sealed in your name, for the absent assignee —
            never dressed as their statement
          </span>
        </p>
      </HoldToSign>
      <RefusalNote message={refused} />
    </div>
  )
}

/** A NAMED HUMAN REDIRECTS AN UNANSWERED HAND-OFF — `POST
 *  /assignments/{id}/reassign` → `assign/store.py::reassign` (the 4AM
 *  council's ruled edge, 2026-08-29). The old assignment closes in the
 *  session operator's name with a typed reason (`assign.reassigned`
 *  {from, to, by, reason}); the new seat's clock starts as its own
 *  `assign.assigned`. A dispatcher's act, any witnessed seat — an
 *  acknowledged assignment refuses at the store (someone is working)
 *  and the sentence surfaces whole. */
function ReassignAct(
  { a, seat, onActed }:
  { a: DispatchAssignment; seat: Seat; onActed: () => void },
) {
  const seatEpoch = useContext(DispatchSeatEpoch)
  const [reason, setReason] = useDraft(`reassign:${a.assignment_id}`)
  const [assignee, setAssignee] = useDraft(`reassign-to:${a.assignment_id}`)
  const answer = useAct(setReason, setAssignee)
  // The ratified default, the assign form's own (seed #12, D-048).
  const [minutes, setMinutes] = useState('30')
  const url = `/api/console/assignments/${a.assignment_id}/reassign`
  // in flight is the seat's, not this mount's (issue 941, slice 0)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const mins = Number.parseInt(minutes, 10)
  const ready = hasVisibleCharacter(reason)
    && hasVisibleCharacter(assignee)
    && Number.isInteger(mins) && mins > 0 && !sending
  // issue 1090: the three boxes and the hold are named by this assignment's row
  const row = assignmentNamed(a.assignment_id, `reassign-hold-${a.assignment_id}`)
  const seatEpochRef = useRef(seatEpoch)
  seatEpochRef.current = seatEpoch
  const commit = () => once(reassign)
  async function reassign() {
    const startedEpoch = seatEpochRef.current
    setRefused(null)
    try {
      // Three facts and nothing else — the human is the session's
      // (`ReassignIn`, extra=forbid).
      await post(url,
                 { assignee_ref: assignee.trim(), ack_minutes: mins,
                   reason },
                 'the reassignment was refused', answer)
      if (seatEpochRef.current !== startedEpoch) return
      onActed()
    } catch (err) {
      if (seatEpochRef.current !== startedEpoch) return
      const msg = visibleOrFallback(err instanceof Error ? err.message : '', 'the reassignment was refused')
      setRefused(msg, authEpochOf(err))
    }
  }
  return (
    <div className="escact">
      {/* ⚑ the three wells' labels. */}
      <label className="reasonlabel" htmlFor={`reseat-${a.assignment_id}`}
             id={`reseat-label-${a.assignment_id}`}>
        The seat that takes it now
      </label>
      <input
        id={`reseat-${a.assignment_id}`}
        className="reasonin"
        aria-labelledby={`${row.name} reseat-label-${a.assignment_id}`}
        aria-describedby={row.description}
        value={assignee}
        disabled={sending}
        onChange={(ev) => { setRefused(null); setAssignee(ev.target.value) }}
      />
      <label className="reasonlabel" htmlFor={`remins-${a.assignment_id}`}
             id={`remins-label-${a.assignment_id}`}>
        Minutes allowed to acknowledge
      </label>
      <input
        id={`remins-${a.assignment_id}`}
        className="reasonin"
        aria-labelledby={`${row.name} remins-label-${a.assignment_id}`}
        aria-describedby={row.description}
        type="number"
        min={1}
        value={minutes}
        disabled={sending}
        onChange={(ev) => { setRefused(null); setMinutes(ev.target.value) }}
      />
      <label className="reasonlabel" htmlFor={`rewhy-${a.assignment_id}`}
             id={`rewhy-label-${a.assignment_id}`}>
        Why this passes to another seat, in your words
      </label>
      <input
        id={`rewhy-${a.assignment_id}`}
        className="reasonin"
        aria-labelledby={`${row.name} rewhy-label-${a.assignment_id}`}
        aria-describedby={row.description}
        value={reason}
        disabled={sending}
        onChange={(ev) => { setRefused(null); setReason(ev.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        seatEpoch={seatEpoch}
        draftKey={`${assignee}\u0000${minutes}\u0000${reason}`}
        label="Hold to reassign"
        small={`reassigned by ${seat.display_name} · reason required `
          + '· sealed'}
        weightId={`weight-r-${a.assignment_id}`}
        named={row}
        onCommit={commit}
      >
        <p className="wnote" id={`weight-r-${a.assignment_id}`}>
          <b>The assignment passes to a new seat.</b>{' '}
          The hold is the weight.
          <span className="wmeta">
            the old assignment closes in your name, with your reason —
            the new seat&apos;s clock starts fresh
          </span>
        </p>
      </HoldToSign>
      <RefusalNote message={refused} />
    </div>
  )
}

/** THE WORK CLOCK STARTS — `POST /assignments/{id}/acknowledge` →
 *  `assign/store.py::acknowledge`. No reason and no `by`, the store's own
 *  law: the seal's statement-maker is the ASSIGNEE on the row — so THIS
 *  ceremony is offered ONLY to that assignee's own seat (door 1's finding
 *  3: any other seat driving it would mint a human's statement from
 *  someone else's cookie; the server still refuses 403). Every other
 *  witnessed seat gets the ON-BEHALF ceremony instead — the 4AM
 *  council's lawful other-seat path, its own act in its own name. */
function AckAssignmentAct(
  { a, seat, seatEpoch, onActed }:
  { a: DispatchAssignment; seat: Seat | null; seatEpoch: number; onActed: () => void },
) {
  const answer = useAct()
  const url = `/api/console/assignments/${a.assignment_id}/acknowledge`
  // in flight is the seat's, not this mount's (issue 941, slice 0)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const seatEpochRef = useRef(seatEpoch)
  seatEpochRef.current = seatEpoch
  const commit = () => once(acknowledge)
  async function acknowledge() {
    const startedEpoch = seatEpochRef.current
    setRefused(null)
    try {
      await post(url, {}, 'the acknowledgment was refused', answer)
      if (seatEpochRef.current !== startedEpoch) return
      onActed()
    } catch (err) {
      if (seatEpochRef.current !== startedEpoch) return
      const msg = visibleOrFallback(err instanceof Error ? err.message : '', 'the acknowledgment was refused')
      setRefused(msg, authEpochOf(err))
    }
  }
  if (!seat) return <Unsigned act="acknowledge this assignment" />
  if (a.assignee_ref !== seat.handle) {
    return <OnBehalfAct a={a} seat={seat} seatEpoch={seatEpoch} onActed={onActed} />
  }
  return (
    <div className="escact">
      <HoldToSign
        ready={!sending}
        sending={sending}
        seatEpoch={seatEpoch}
        label="Hold to acknowledge the assignment"
        small={`acknowledged by ${seat.display_name} · sealed`}
        weightId={`weight-a-${a.assignment_id}`}
        named={assignmentNamed(a.assignment_id, `ack-assignment-${a.assignment_id}`)}
        onCommit={commit}
      >
        <p className="wnote" id={`weight-a-${a.assignment_id}`}>
          <b>The work clock starts.</b>{' '}
          The hold is the weight.
          <span className="wmeta">
            your own statement, sealed in your name - the guard admits
            only the assignee&apos;s seat
          </span>
        </p>
      </HoldToSign>
      <RefusalNote message={refused} />
    </div>
  )
}

/** A NAMED HUMAN HANDS A CARD TO A DUTY SEAT — §5.4's dispatcher, v1: no
 *  ranking, no recommendation, no default; a pasted card id (the header's
 *  disclosed slice), a seat ref, and the ack clock in minutes. The inputs
 *  reuse the reason well's drawn atoms rather than minting a form dialect. */
function AssignAct(
  { seat, seatEpoch, onActed }: { seat: Seat | null; seatEpoch: number; onActed: () => void },
) {
  const [card, setCard] = useDraft('assign-card')
  const [assignee, setAssignee] = useDraft('assign-to')
  const answer = useAct(setCard, setAssignee)
  // THE DEFAULT IS THE FOUNDER'S RATIFIED NUMBER, not an invention:
  // seed #12's assignment-ack clock, 30 min urgent (D-048, 2026-07-28)
  // — the same pair 0115's escalation clocks borrow. The field stays
  // editable as the campus-SLA override; door 1's finding 1.
  const [minutes, setMinutes] = useState('30')
  // the url names the card she typed, so the act in flight is the one
  // for that card, and her boxes cannot change while it is
  const url = `/api/console/cards/${card.trim()}/assign`
  // in flight is the seat's, not this mount's (issue 941, slice 0)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const mins = Number.parseInt(minutes, 10)
  // A pasted id must be a UUID before it touches a path: a stray `/`
  // walks off the route to framework text, and a non-uuid earns a 422
  // whose detail is a LIST — both worse sentences than this one (door
  // 1's note ii).
  const cardShaped = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i
    .test(card.trim())
  const ready = hasVisibleCharacter(card) && cardShaped
    && hasVisibleCharacter(assignee)
    && Number.isInteger(mins) && mins > 0 && !sending
  const seatEpochRef = useRef(seatEpoch)
  seatEpochRef.current = seatEpoch
  const commit = () => once(assign)
  async function assign() {
    const startedEpoch = seatEpochRef.current
    setRefused(null)
    try {
      // The body carries the act's two facts and NOTHING else — the
      // dispatcher is the session's witnessed operator and the server
      // FORBIDS a body that names one (`AssignIn`, extra=forbid).
      await post(url,
                 { assignee_ref: assignee.trim(), ack_minutes: mins },
                 'the assignment was refused', answer)
      if (seatEpochRef.current !== startedEpoch) return
      setMinutes('30')  // back to the ratified default, not to empty
      onActed()
    } catch (err) {
      if (seatEpochRef.current !== startedEpoch) return
      const msg = visibleOrFallback(err instanceof Error ? err.message : '', 'the assignment was refused')
      setRefused(msg, authEpochOf(err))
    }
  }
  return (
    <div className="card esccard">
      {/* the standing card's machine-voice heading (§5.5 idiom). ⚑ */}
      <div className="escwhat">assign a case</div>
      {seat ? (
        <div className="escact">
          {/* ⚑ the three form labels, build-authored. */}
          <label className="reasonlabel" htmlFor="assign-card">
            The card to assign, by its id
          </label>
          <input
            id="assign-card"
            className="reasonin"
            value={card}
            disabled={sending}
            onChange={(ev) => { setRefused(null); setCard(ev.target.value) }}
          />
          <label className="reasonlabel" htmlFor="assign-seat">
            The seat that takes it
          </label>
          <input
            id="assign-seat"
            className="reasonin"
            value={assignee}
            disabled={sending}
            onChange={(ev) => { setRefused(null); setAssignee(ev.target.value) }}
          />
          <label className="reasonlabel" htmlFor="assign-mins">
            Minutes allowed to acknowledge
          </label>
          <input
            id="assign-mins"
            className="reasonin"
            type="number"
            min={1}
            value={minutes}
            disabled={sending}
            onChange={(ev) => { setRefused(null); setMinutes(ev.target.value) }}
          />
          <HoldToSign
            ready={ready}
            sending={sending}
            seatEpoch={seatEpoch}
            draftKey={`${card}\u0000${assignee}\u0000${minutes}`}
            label="Hold to assign the case"
            small={`assigned by ${seat.display_name} · sealed`}
            weightId="weight-assign"
            onCommit={commit}
          >
            <p className="wnote" id="weight-assign">
              <b>One card lands on a named seat.</b>{' '}
              The hold is the weight.
              <span className="wmeta">
                an assignment recorded — never the work begun
              </span>
            </p>
          </HoldToSign>
          <RefusalNote message={refused} />
        </div>
      ) : (
        <Unsigned act="assign a case" />
      )}
    </div>
  )
}

/** One unanswered page. Ordinary is quiet ink; STALE — the sweep's own
 *  `stale_sealed_at` mark, a page whose ack clock ran out unanswered —
 *  earns the amber attention register (§2.3/§7.3: attention, never alarm;
 *  nothing broke, an answer is owed). Loud is gated on the record's mark,
 *  never on a client clock. */
function PageRow(
  { p, seat, seatEpoch, keptReachedSlots, displacedGuards, onActed }:
  { p: DispatchPage; seat: Seat | null; seatEpoch: number; keptReachedSlots: Set<string>; displacedGuards: Map<string, DisplacedFieldGuard>; onActed: () => void },
) {
  const stale = p.stale_sealed_at !== null
  return (
    <div className={`esc${stale ? ' high' : ''}`}>
      {/* ⚑ the kickers. */}
      <div className="esckick">
        {stale ? 'stale — its ack clock ran out · unanswered' : 'unanswered'}
      </div>
      {/* the breach class — the machine's own word, raw in the mono voice
          (no lexicon registry sweeps it; the header carries the check). */}
      <div className="escwho" id={pageIds(p.page_id).who}>{p.subject_kind}</div>
      <div className="escmeta" id={pageIds(p.page_id).meta}>
        <span className="mono" id={pageIds(p.page_id).subject}>{p.subject_id}</span>
        {/* ⚑ build-authored count label (issue 1522 / R12 A, DRAFT unseated). */}
        {typeof p.item_count === 'number' && (
          <>
            {' · '}
            {p.item_count === 1
              ? '1 question waiting'
              : `${p.item_count} questions waiting`}
          </>
        )}
        {p.card_id && (
          <> {'·'} card <span className="mono">{p.card_id}</span></>
        )}
        {' · '}
        <span className="mono">{p.channel}</span>
        {' → '}
        <span className="mono">{p.contact_ref}</span>
        {' · sent '}
        <span className="mono">{age(p.sent_at)}</span>
        {' · '}
        {ackState(p.ack_deadline)}
      </div>
      {Array.isArray(p.attempts) && (
        <div className="escmeta" data-page-attempts={p.page_id}>
          {p.attempts.length === 0 ? (
            'no delivery attempt recorded — a page row alone sends nothing'
          ) : (
            p.attempts.map((a) => {
              const when = a.observed_at !== null ? age(a.observed_at) : age(a.created_at)
              return (
                <div key={`${a.slot}:${a.try_no}`}>
                  {`${a.slot} try ${a.try_no} → `}
                  <span className="mono">{a.seat_ref}</span>
                  {' · '}
                  <span className="mono">{a.state}</span>
                  {` — ${attemptStateNote(a.state)}`}
                  {when !== '' && (
                    <>
                      {a.observed_at !== null ? ' · observed ' : ' · started '}
                      <span className="mono">{when}</span>
                    </>
                  )}
                </div>
              )
            })
          )}
        </div>
      )}
      <AckPageAct p={p} seat={seat} seatEpoch={seatEpoch} onActed={onActed} />
      {typeof p.manual_required_at === 'string' &&
        <ManualFallbackAct p={p} seat={seat} seatEpoch={seatEpoch} keptReachedSlots={keptReachedSlots} displacedGuards={displacedGuards} onActed={onActed} />}
    </div>
  )
}

/** One unacknowledged assignment — a card on a seat, the ack clock live. */
function AssignmentRow(
  { a, seat, seatEpoch, onActed }:
  { a: DispatchAssignment; seat: Seat | null; seatEpoch: number; onActed: () => void },
) {
  return (
    <div className="esc">
      {/* ⚑ */}
      <div className="esckick">assigned · unacknowledged</div>
      <div className="escwho" id={assignmentIds(a.assignment_id).who}>{a.card_id}</div>
      <div className="escmeta" id={assignmentIds(a.assignment_id).meta}>
        {'→ '}
        <span className="mono">{a.assignee_ref}</span>
        {' · assigned '}
        <span className="mono">{age(a.assigned_at)}</span>
        {' · '}
        {ackState(a.ack_deadline)}
      </div>
      <AckAssignmentAct a={a} seat={seat} seatEpoch={seatEpoch} onActed={onActed} />
      {/* the redirect, on every row a witnessed seat can see — a
          dispatcher's act, so it is not gated to the assignee. When no
          seat is signed in it renders NOTHING (not a second unsigned
          atom): the ack's atom above already speaks the gate's one
          truth, and DON'T 11 forbids the tease, not the silence. */}
      {seat && <ReassignAct a={a} seat={seat} onActed={onActed} />}
    </div>
  )
}

/** One open follow-up on the lane (DD-001's first slice): the seat that
 *  holds it, marked when it is this seat (a label only: the server's record
 *  names the holder, never this prop; handles are exact, so another letter
 *  case is another seat), or said plainly when nobody holds it now. It
 *  shows no acknowledgement state and offers no act: the
 *  follow-up is closed from the escalations list, and the acknowledgement
 *  arrives with its own act in a later slice. Nothing here says a seat was
 *  told; a row names who holds it. */
function FollowUpRow(
  { f, state, seat }:
  { f: DispatchFollowUp; state: FollowUpState; seat: Seat | null },
) {
  const mine = seat !== null && f.held_by !== null && f.held_by === seat.handle
  return (
    <div className="esc">
      {/* ⚑ the three kickers. */}
      <div className="esckick">{followUpKicker(state, mine)}</div>
      <div className="escwho">{f.card_id !== null && f.card_id}</div>
      <div className="escmeta">
        {/* ⚑ the meta words: notice · task · → · held {age}. */}
        {'notice '}
        <span className="mono">{f.notice_id}</span>
        {' · task '}
        <span className="mono">{f.task_id}</span>
        {f.held_by !== null ? (
          <>
            {' → '}
            <span className="mono">{f.held_by}</span>
            {f.held_since !== null && (
              <>
                {' · held '}
                <span className="mono">{age(f.held_since)}</span>
              </>
            )}
          </>
        ) : (
          // ⚑ the no-holder meta: true of `unheld` and `unwritten` alike.
          ' · listed here until a seat holds it'
        )}
        {/* ⚑ the pointer to where it is closed. */}
        {' · closed from the escalations list'}
      </div>
    </div>
  )
}

/** The kicker for each declared state: a state added to `FOLLOW_UP_STATES`
 *  does not compile here until its words are decided. */
function followUpKicker(state: FollowUpState, mine: boolean): string {
  switch (state) {
    case 'held':
      return mine ? 'follow-up · held by you' : 'follow-up'
    case 'unheld':
    case 'unwritten':
      return 'follow-up · nobody holds it now'
  }
}

export function Dispatch({ seat = null }: { seat?: Seat | null } = {}) {
  const read = useConsoleRead()
  const [data, setData] = useState<OpenDispatch | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  const keptReachedSlotsRef = useRef<Set<string>>(new Set())
  const displacedGuardsRef = useRef<Map<string, DisplacedFieldGuard>>(new Map())
  const seatHandle = seat ? seat.handle : null
  const prevSeatRef = useRef<string | null>(seatHandle)
  const seatEpochRef = useRef(0)
  if (prevSeatRef.current !== seatHandle) {
    prevSeatRef.current = seatHandle
    seatEpochRef.current += 1
    keptReachedSlotsRef.current.clear()
    displacedGuardsRef.current.clear()
  }
  const seatEpoch = seatEpochRef.current
  // A RE-READ AFTER EVERY ACT, not a local state patch (the siblings'
  // precedent): what the surface then shows is the RECORD's answer to what
  // still waits, read back from the wire.
  const [acted, onActed] = useActed('dispatch')

  useEffect(() => {
    let live = true
    // Cleared before the re-read so an act that lands and a re-read that
    // then FAILS cannot render the old lists beside an admission that they
    // could not be read (the siblings' precedent). On first mount both are
    // already null and this is a no-op.
    setData(null)
    setRefused(null)
    read('/api/console/dispatch')
      .then(async (r) => {
        if (r.ok) return r.json()
        // The read is gated (born beside its three acts), so 401 is an
        // ordinary answer meaning one specific thing: this browser has no
        // witnessed seat. Said in the surface's own words — what a reader
        // must know is what to DO. It rides the amber branch below, NEVER
        // the calm. ⚑ build-authored.
        if (r.status === 401) {
          throw new Error('no operator is signed in — pages and '
            + 'assignments answer only to a witnessed seat')
        }
        const parsed = await r.json().catch(() => null)
        try {
          const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
          // ⚑ the read-fail fallback — the server's own `detail` first.
          throw new Error(detail || `the read failed (${r.status})`)
        } catch (err) {
          throw new Error(visibleOrFallback((err as Error).message, `the read failed (${r.status})`))
        }
      })
      // A 200 must carry the WHOLE contract — all three arrays, and each
      // follow-up in a state this screen declares. A body that parses but
      // is not that shape answered nothing in the contract; admit it rather
      // than crash, blank, or guess who holds a follow-up (the siblings'
      // falsy-200 law).
      .then((got) => {
        if (!live) return
        if (validDispatch(got)) {
          setData(got)
        } else {
          // ⚑
          setRefused('the read answered with no record')
        }
      })
      .catch((err: unknown) => {
        if (live) {
          const raw = err instanceof Error ? err.message : ''
          setRefused(visibleOrFallback(raw, 'the read failed'))
        }
      })
    return () => { live = false }
  }, [acted, read])

  // LOADING IS NOTHING (§7.2, DON'T 10) — the shell is painted and this
  // materializes when the read lands. No spinner, no skeleton.
  if (!data && !refused) return null

  return (
    <DispatchSeatEpoch.Provider value={seatEpoch}>
      {/* ⚑ the section's name to a screen-reader user. */}
      <section className="dispatch"
               aria-label="Dispatch — pages, assignments and follow-ups">
        {refused && (
          // §7.3 / DON'T 2 — an amber admission with the bold LEAD, NEVER the
          // calm: an unreadable lane reported as answered would be the false
          // calm the covenant refuses. ⚑ the lead.
          <p className="escrefused" role="status" tabIndex={-1}>
            <b>the dispatch lane could not be read</b>
            {` — ${refused}`}
          </p>
        )}

        {data && data.pages.length === 0 && data.assignments.length === 0 &&
          data.follow_ups.length === 0 && (
          // §7.1 — THE BEST STATE, only ever on a read that ANSWERED with
          // all three lists empty: every page answered, every assignment
          // acknowledged, no follow-up open. ⚑
          <p className="esccalm">
            Nothing waits on this lane — every page answered, every
            assignment acknowledged.
          </p>
        )}

        {data && data.pages.length > 0 && (
          <div className="card esccard">
            {/* the count carries its basis (DON'T 5). ⚑ */}
            <div className="escwhat">
              {`${data.pages.length} page${data.pages.length === 1 ? '' : 's'}`
                + ' unanswered · a named answer is owed'}
            </div>
            {data.pages.map((p) => (
              <PageRow key={p.page_id} p={p} seat={seat} seatEpoch={seatEpoch} keptReachedSlots={keptReachedSlotsRef.current} displacedGuards={displacedGuardsRef.current} onActed={onActed} />
            ))}
          </div>
        )}

        {data && data.assignments.length > 0 && (
          <div className="card esccard">
            {/* ⚑ */}
            <div className="escwhat">
              {`${data.assignments.length} assigned · awaiting acknowledgment`}
            </div>
            {data.assignments.map((a) => (
              <AssignmentRow key={a.assignment_id} a={a} seat={seat}
                             seatEpoch={seatEpoch} onActed={onActed} />
            ))}
          </div>
        )}

        {data && data.follow_ups.length > 0 && (
          <div className="card esccard">
            {/* ⚑ */}
            <div className="escwhat">
              {`${data.follow_ups.length} follow-up`
                + `${data.follow_ups.length === 1 ? '' : 's'} open`}
            </div>
            {data.follow_ups.map((f) => {
              const state = followUpState(f)
              // the gate admitted only declared states; never guess one
              return state === null ? null : (
                <FollowUpRow key={f.task_id} f={f} state={state} seat={seat} />
              )
            })}
          </div>
        )}

        {data && <AssignAct seat={seat} seatEpoch={seatEpoch} onActed={onActed} />}
      </section>
    </DispatchSeatEpoch.Provider>
  )
}
