import {
  createContext, useCallback, useContext, useEffect, useRef, useState,
} from 'react'

import { isSpaceKey } from './holdToSign'
import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, tagAuthError, useAct, useActed, useConsoleRead, useDraft,
  useInFlight, useRefusal,
} from './session'
import { hasGenuinelyVisibleGlyph } from './visibleText'

// THE HOLDS — what keeps THIS card open, and the four acts that let a named
// human release each one (THE LAST MILE · arc 1; founder ruling in council,
// 2026-08-29: **"close the loop before deploying it"**).
//
// WHAT THIS ENDS. `console_api.py` carried the finding in its own words:
// *"No emergency card in this platform's history has ever reached a
// terminal."* `statespec/model.py::terminals_unblocked` has FOUR clauses and
// every one of them had a performer somewhere and a button NOWHERE:
//
//   1. the emergency overlay — `triage/release.py::confirm_handoff`, a route
//      since M5a, and nothing under web/src ever called it;
//   2. the obligation — `protect.obligation_discharged`, ratified in 0002,
//      given its columns by 0003, and performed by NOTHING AT ALL until
//      `packages/spine/protect.py` landed with this lane;
//   3. the live notice — `notify/lifecycle.py::resolve_notice`, written at
//      D6, zero non-test callers, no route;
//   4. the open clock — `escalation.py::resolve_stale_task`, a route since
//      floor 4's engine, and nothing under web/src ever called it.
//
// So every emergency card whose deflection was rendered sat at
// `contact_attempted` forever, and an operator staring at a card that would
// not close had no surface that could even NAME which clause held it. Read:
// `GET /api/console/cards/{id}/holds` (`console/holds.py`, gated — born
// beside its acts, so a 401 is an ORDINARY answer here, handled as the amber
// admission and never the calm).
//
// **IN THE ESCALATIONS GRAMMAR, by C5-8's own standard** (the quarantine's,
// Storm's and the dispatcher lane's precedent): rows are `.esc` inside
// `.card.esccard`, kicker `.esckick`, mono headline `.escwho`, meta
// `.escmeta`, act `.escact`, calm `.esccalm`, admission `.escrefused` — one
// rule per atom, the amber-never-alarm guard inheriting by construction. The
// ONE class this screen adds is `.holds`, the section wrapper every sibling
// declares, given the siblings' own shared rule and nothing else.
//
// **CARD-SCOPED, unlike its three lane siblings**, so it stands with the
// case-room and the ledger on the same `?card=` and renders nothing at all
// when no card is asked for (§7.1: nothing to show is nothing shown).
//
// **IT REPORTS, IT DOES NOT PROMISE.** There is no "this card can now close"
// anywhere on this screen, deliberately. Releasing every hold on an `active`
// card still leaves it with no act to fire — of the ~~five~~ **SIX**
// terminal-committing actions the statespec declares, exactly ONE has a
// production caller (`early_not_campus`, the triage disposition) — so a
// surface that promised a close would be lying about the very thing this
// lane came to fix. It says which holds stand and which are clear, and
// stops.
//
// (**SIX, corrected 2026-08-30 on the door's F8**, old word kept because
// HOW it slipped is the lesson: `reterminalize` carries the terminal gate
// INLINED rather than calling `terminals_unblocked`, so a census over the
// function's NAME cannot see it. It has no caller either — the conclusion
// stands and only the count moved. **AND THE PROMISE LEAK WAS REAL:** the
// clock act's weight-note used to end "— the card clears only when its last
// open clock closes", a necessary condition that reads at 2 AM as a
// sufficient one. Struck on F10, at its site.)
//
// **⚠ TO THE NEXT BUILDER, NOT TO THE OPERATOR: TWO OF THESE FOUR HOLDS ARE
// ADVISORY AT THE WRITE.** `route/apply.py::commit_action` evaluates an act's
// guard against a default-axes fiction, so `terminals_unblocked` never fires
// inside the engine; the DATABASE is the only enforcement layer and it
// enforces exactly two of the four — 0003's `overlay_blocks_terminals` and
// 0115's `stale_blocks_terminals`. The discharge law over `spine.audiences`
// (I1) and terminals-clean over `spine.notices` (I5) have no constraint at
// all, so a card CAN terminate over an unserved audience or a live notice.
// `test_console_holds.py` pins that as a driven witness.
//
// **THIS SCREEN DOES NOT SAY SO, AND THE OMISSION IS A DECISION.** All four
// ARE holds in the statespec, which is the law this surface reports; that
// two of them are unenforced is a defect in the STORE, not a fact about the
// operator's duty. Printing "two of these are optional" would invite a human
// to skip the obligation the discharge law exists to make someone own. The
// gap belongs on the founder's sheet and in this comment, not on a screen
// where it reads as permission.
//
// **THE TWO STATES WITH NO HUMAN ACT SAY SO RATHER THAN OFFERING A BUTTON
// THE STORE WOULD REFUSE.** An `engaged` overlay is waiting on the MACHINE's
// half (the deflection rendered to the person), and an `approved` or
// `dispatching` notice is ended by another act or by the wire. Each renders
// as an honest sentence with no ceremony under it.
// (2026-10-01, EM-1, the founder's ruling 126: an `engaged` overlay on a
// TEXTED card — the read's `sms_only` — is not waiting on the machine,
// which can render no deflection for a text; its human act is a named
// human's own recorded attempt, and the row offers it in both live states.)
//
// **⚑ FLAGGED, NOT SMUGGLED (§11-A42, the Storm / quarantine / dispatch
// precedent): every HUMAN sentence and label on this screen is
// machine-authored and unratified, and ~~the arc report lists every one of
// them for his hand~~ `sheets/HOLDS_LANE_SENTENCES_FOR_RATIFICATION.md`
// lists every one of them for his hand** — the calm, the amber LEAD, the
// 401 sentence, the no-record and read-fail fallbacks, the four group
// headers, the kickers (the audience kicker in BOTH of its states), the
// meta words (the audience meta in both, the notice meta in both), the two
// no-act sentences, the unsigned imperatives, the four hold labels, the
// four accountability smalls, the four weight-notes with their wmetas, the
// four well labels, the four act-refusal fallbacks, and the section's aria
// label. Chrome, not wire words; none claims a person was told anything.
// (2026-10-01, EM-1, ruling 126: the texted attempt's sentences are NOT on
// that sheet. Each is marked "DRAFT — not seated" ~~in its own comment~~ in
// a comment that names it, and goes to his weekly batch, and the row that
// carries them displays one "DRAFT, not locked" mark, ruling 147.)
// (2026-10-12, door 4801's A4 and door 5078's A7: three comments mark the
// eight sentences — one names W-2 and W-1, one W-3 to W-7, and one W-8.)
// (2026-10-13, the founder's ruling 267, the week's lock that ruling 147 sets:
// the eight are seated as rendered, so ~~"Each is marked 'DRAFT — not
// seated'" … "and the row that carries them shows the mark 'DRAFT, not
// locked' once"~~ is no longer true. The three comments now record the
// seating, and the mark is off the texted row from this landing.)
//
// **THE POINTER WAS THE PROCESS DEFECT (the door's F7), and it is cured
// here rather than argued.** "The arc report" is not a document his hand
// can reach: the Storm / quarantine / dispatch precedent landed the
// candidate sentences on repo SHEETS, and a repo-wide grep for these
// strings returned this file and nothing else. The sheet now exists beside
// `sheets/SENTENCES_FOR_RATIFICATION_2026-08-29.md`. Nothing FORCED it —
// this surface sits outside `test_console_panel_sentences.py`'s four
// guarded surfaces — and the door was right that the sheet is exactly where
// F2, F3 and F5 would have been caught before shipping, because writing a
// sentence out beside "what a wrong word costs at 2 AM" is that review.

/** The wire contract, mirroring `console/holds.py`'s models — typed so a
 *  field the read renames breaks this file rather than blanking the surface
 *  (the siblings' fixture-honesty rule). */
export type AudienceHold = { audience_idx: number; status: string }
export type NoticeHold = {
  notice_id: string
  // WHICH SLOT THIS NOTICE STANDS TO — the field that lets an audience row
  // ask the same question `protect.py`'s CAS asks before it refuses (F3).
  audience_idx: number
  state: string
}
export type TaskHold = { task_id: string; kind: string; opened_at: string }
/** Harm-correction / HR-2 return hold (`holds.py::CorrectionHold`). Ids,
 *  raw machine reason word, and harmed-people count only — never a person's
 *  identity. */
export type CorrectionHold = {
  correction_event_id: string | null
  notice_id: string | null
  reason: string
  people: number
}
/** Ruling 118 (door 4613 A1): a notice holding a card whose protection
 *  reached nobody from resting — `holds.py`'s `RestHold`. Ids and raw
 *  machine words only; never a person's identity. */
export type RestHold = { notice_id: string; state: string; reason: string }
/** The ride-back ask (2026-09-30; the founder's rulings 134–137) — the
 *  card's newest ask in raw row codes, `holds.py`'s `RideBackHold`. Ids,
 *  raw machine words, and timestamps only; never a phone number, token, or
 *  reporter words. */
export type RideBackHold = {
  ask_id: string
  state: string
  answer: string | null
  why: string | null
  unsent_until: string | null
  window_ends_at: string | null
}
/** Issue 2645: one in-flight notice on this card actively held by Gate 6's
 *  rolling-window aggregate send cap (including quiet-hours thaw holds on
 *  executed outbox rows). Ids, slot index, machine state, integer counts,
 *  and timestamp only — never a recipient identity. */
export type AggregateCapHoldRow = {
  notice_id: string
  audience_idx: number
  state: string
  held_at: string | null
  cap: number | null
  combined_count: number | null
  window_seconds: number | null
}
/** Issue 844: a clock-ended dispatch (`dispatch_expired`) whose signed
 *  audience or need trace the record cannot read. Ids, slot index, and bounded
 *  machine words only — never a recipient identity or raw artifact payload. */
export type UnreadableAudienceHold = {
  notice_id: string
  audience_idx: number
  state: string
  reason: string
}
export type CardHolds = {
  card_id: string
  overlay: string
  live_overlays: string[]
  unserved: AudienceHold[]
  in_flight: NoticeHold[]
  open_tasks: TaskHold[]
  // The read's fifth and sixth lists (U11i; ruling 118), always served
  // (`holds.py`'s defaults are `[]`). Each silences the calm and renders its
  // own explicit operator card when non-empty.
  correction_holds: CorrectionHold[]
  rest_holds: RestHold[]
  // The seventh (2026-09-30), always served (`holds.py`'s default is
  // `[]`); optional here only so a read from before it still types.
  ride_back?: RideBackHold[]
  // issue 690 (2026-11-24): a member's alarm for this card's report waits in the
  // web door's queue, and the seat's acts a live hold would refuse are
  // refused for it. Always served (`holds.py`'s default is false); optional
  // so a read from before it still types. Renders an explicit amber status
  // card and silences the calm when true.
  alarm_waiting?: boolean
  // EM-1 (2026-10-01, ruling 126), always served (`holds.py`'s default is
  // false): every report on the card arrived by text, so its overlay moves
  // when a named person logs their own attempt. Optional for the same reason.
  sms_only?: boolean
  // J6 (2026-10-11, ruling 246), always served (`holds.py`'s default is
  // false): the attempt act is open to the seated operator on this card — texted,
  // or a web report with no render confirmation from its page, past the
  // provisional clock. Optional for the same reason.
  // (2026-11-04, bare-appeal-end, the hand's decision: or
  // the card an un-anchored appeal births, which reads this true with
  // `sms_only` and `unrendered_web` false; no other card does.)
  attempt_open?: boolean
  // J6 round 2, always served (`holds.py`'s default is false): the page
  // showed its guidance only after a named person logged an attempt.
  rendered_after_attempt?: boolean
  // J6 round 2, always served (default false): a web report whose page has
  // sent no render confirmation — the row's attempt promise is for it alone.
  unrendered_web?: boolean
  // J6 round 2, always served: PS-108's minutes (`UNRENDERED_MINUTES`).
  unrendered_minutes?: number
  // issue 941: monotonic count of `redirect.contact_attempted` events staged
  // for this card (`holds.py`'s default is 0). Optional so fixtures predating
  // it still type.
  attempt_count?: number
  // issue 2645: in-flight notices actively held by Gate 6's rolling-window
  // aggregate send cap (`holds.py`'s default is `[]`). Optional so fixtures
  // predating it still type.
  aggregate_cap_holds?: AggregateCapHoldRow[]
  // issue 844: clock-ended dispatches (`dispatch_expired`) whose signed
  // audience or need trace cannot be read (`holds.py`'s default is `[]`).
  // Optional so fixtures predating it still type.
  unreadable_audience_holds?: UnreadableAudienceHold[]
}

/** WHO IS AT THE SEAT — the server's own answer, passed down from the
 *  shell's whoami. Structurally identical to the siblings' `Seat` and
 *  deliberately NOT imported from one (reaching into a sibling component is
 *  the coupling the house declines). A LABEL ONLY: the name the server
 *  records comes from the signed cookie, and nothing here can name one. */
export type Seat = { handle: string; display_name: string }

/** THE ELAPSED AGE — the siblings' helper, body-identical (NaN gives '',
 *  clamped at 0, LARGEST UNIT ONLY; `Escalations.tsx` carries the whole
 *  argument for the coarse rung). Kept local, the house's own convention. */
function age(iso: string): string {
  const opened = new Date(iso).getTime()
  if (Number.isNaN(opened)) return ''
  const mins = Math.max(0, Math.floor((Date.now() - opened) / 60000))
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  return `${Math.floor(hours / 24)}d`
}

/** Deterministic UTC timestamp formatter (`YYYY-MM-DD HH:MM UTC`), avoiding
 *  local-timezone drift and never printing `Invalid Date`. */
function formatUtcStamp(iso: string): string {
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return ''
  const yyyy = d.getUTCFullYear()
  const mm = String(d.getUTCMonth() + 1).padStart(2, '0')
  const dd = String(d.getUTCDate()).padStart(2, '0')
  const hh = String(d.getUTCHours()).padStart(2, '0')
  const min = String(d.getUTCMinutes()).padStart(2, '0')
  return `${yyyy}-${mm}-${dd} ${hh}:${min} UTC`
}

const RFC3339_RE = /^(\d{4})-(\d{2})-(\d{2})[Tt](\d{2}):(\d{2}):(\d{2})(?:\.\d{1,9})?(?:([Zz])|([+-])(\d{2}):(\d{2}))$/

function isRecord(v: unknown): v is Record<string, unknown> {
  return v !== null && typeof v === 'object' && !Array.isArray(v)
}

function isNonEmptyString(v: unknown): v is string {
  return typeof v === 'string' && hasGenuinelyVisibleGlyph(v)
}

function isNonNegativeSafeInt(v: unknown): v is number {
  return typeof v === 'number' && Number.isSafeInteger(v) && v >= 0
}

function isOptionalNullableNonNegativeSafeInt(v: unknown): boolean {
  return v === undefined || v === null || isNonNegativeSafeInt(v)
}

function isIsoTimestamp(v: unknown): v is string {
  if (typeof v !== 'string') return false
  const m = RFC3339_RE.exec(v)
  if (!m) return false
  const year = Number(m[1])
  const month = Number(m[2])
  const day = Number(m[3])
  const hour = Number(m[4])
  const minute = Number(m[5])
  const second = Number(m[6])
  if (month < 1 || month > 12 || day < 1 || day > 31) return false
  if (hour > 23 || minute > 59 || second > 59) return false
  if (m[8] !== undefined) {
    const offHour = Number(m[9])
    const offMin = Number(m[10])
    if (offHour > 23 || offMin > 59) return false
  }
  const check = new Date(Date.UTC(year, month - 1, day))
  if (
    check.getUTCFullYear() !== year
    || check.getUTCMonth() !== month - 1
    || check.getUTCDate() !== day
  ) {
    return false
  }
  return !Number.isNaN(Date.parse(v))
}

function isNullableIsoTimestamp(v: unknown): v is string | null {
  return v === null || isIsoTimestamp(v)
}

function isAudienceHold(v: unknown): v is AudienceHold {
  if (!isRecord(v)) return false
  return isNonNegativeSafeInt(v.audience_idx)
    && isNonEmptyString(v.status)
}

function isNoticeHold(v: unknown): v is NoticeHold {
  if (!isRecord(v)) return false
  return isNonEmptyString(v.notice_id)
    && isNonNegativeSafeInt(v.audience_idx)
    && isNonEmptyString(v.state)
}

function isTaskHold(v: unknown): v is TaskHold {
  if (!isRecord(v)) return false
  return isNonEmptyString(v.task_id)
    && isNonEmptyString(v.kind)
    && isIsoTimestamp(v.opened_at)
}

function isCorrectionHold(v: unknown): v is CorrectionHold {
  if (!isRecord(v)) return false
  return (v.correction_event_id === null || isNonEmptyString(v.correction_event_id))
    && (v.notice_id === null || isNonEmptyString(v.notice_id))
    && isNonEmptyString(v.reason)
    && isNonNegativeSafeInt(v.people)
}

function isRestHold(v: unknown): v is RestHold {
  if (!isRecord(v)) return false
  return isNonEmptyString(v.notice_id)
    && isNonEmptyString(v.state)
    && isNonEmptyString(v.reason)
}

function isRideBackHold(v: unknown): v is RideBackHold {
  if (!isRecord(v)) return false
  return isNonEmptyString(v.ask_id)
    && isNonEmptyString(v.state)
    && (v.answer === null || isNonEmptyString(v.answer))
    && (v.why === null || isNonEmptyString(v.why))
    && isNullableIsoTimestamp(v.unsent_until)
    && isNullableIsoTimestamp(v.window_ends_at)
}

function isAggregateCapHoldRow(v: unknown): v is AggregateCapHoldRow {
  if (!isRecord(v)) return false
  return isNonEmptyString(v.notice_id)
    && isNonNegativeSafeInt(v.audience_idx)
    && isNonEmptyString(v.state)
    && (v.held_at === undefined || isNullableIsoTimestamp(v.held_at))
    && isOptionalNullableNonNegativeSafeInt(v.cap)
    && isOptionalNullableNonNegativeSafeInt(v.combined_count)
    && isOptionalNullableNonNegativeSafeInt(v.window_seconds)
}

function isUnreadableAudienceHold(v: unknown): v is UnreadableAudienceHold {
  if (!isRecord(v)) return false
  return isNonEmptyString(v.notice_id)
    && isNonNegativeSafeInt(v.audience_idx)
    && isNonEmptyString(v.state)
    && isNonEmptyString(v.reason)
}

function isValidCardHolds(got: unknown): got is CardHolds {
  if (!isRecord(got)) return false
  return isNonEmptyString(got.card_id)
    && isNonEmptyString(got.overlay)
    && Array.isArray(got.live_overlays)
    && got.live_overlays.every(isNonEmptyString)
    && Array.isArray(got.unserved)
    && got.unserved.every(isAudienceHold)
    && Array.isArray(got.in_flight)
    && got.in_flight.every(isNoticeHold)
    && Array.isArray(got.open_tasks)
    && got.open_tasks.every(isTaskHold)
    && Array.isArray(got.correction_holds)
    && got.correction_holds.every(isCorrectionHold)
    && Array.isArray(got.rest_holds)
    && got.rest_holds.every(isRestHold)
    && (got.ride_back === undefined
      || (Array.isArray(got.ride_back) && got.ride_back.every(isRideBackHold)))
    && (got.alarm_waiting === undefined || typeof got.alarm_waiting === 'boolean')
    && (got.aggregate_cap_holds === undefined
      || (Array.isArray(got.aggregate_cap_holds)
        && got.aggregate_cap_holds.every(isAggregateCapHoldRow)))
    && (got.unreadable_audience_holds === undefined
      || (Array.isArray(got.unreadable_audience_holds)
        && got.unreadable_audience_holds.every(isUnreadableAudienceHold)))
}

// DRAFT — not seated (Founder Ruling F5): routine confirmation labels for
// issue 961 ("Two separate presses"), matching RecordRequests.tsx,
// Appeals.tsx, and SeriousEvent.tsx.
const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`
const CANCEL = 'Cancel'

/** THE ONE OVERLAY STATE A HUMAN MAY MOVE — §5.8's order is engaged, then
 *  contact attempted, then handoff confirmed, and `confirm_handoff`'s CAS
 *  admits only the middle one. Spelled once, here, so no panel below can
 *  offer the ceremony from the wrong state. */
const RELEASABLE_OVERLAY = 'contact_attempted'

/** THE ONE NOTICE STATE A HUMAN MAY END HERE — `_end_notice`'s `resolve`
 *  row moves from `notice_active` and nowhere else. An `approved` notice is
 *  recalled by the case-room's withdrawal; a `dispatching` one is mid-wire. */
const RESOLVABLE_NOTICE = 'notice_active'

/** THE HOLD'S DURATION (§7.5) — the SAME number as `--dur-hold-sign` and as
 *  every sibling's `HOLD_MS`; `test_console_design.py::test_the_CLOCK_THAT_
 *  COMMITS_matches_the_ring_it_draws` collects every one and holds them all
 *  equal to the token. Reduced motion does not touch it — the ring carries
 *  `data-safety-motion` and this timer is plain JS; it is deliberation time,
 *  not decoration. */
export const HOLD_MS = 900
/** Genuine cancellation drain duration, matching `--dur-hold-drain` in
 *  `console-tokens.css` (DESIGN.md §7.5). Driven via `requestAnimationFrame`
 *  so `setTimeout` stays reserved exclusively for `HOLD_MS`. */
export const DRAIN_MS = 450
/** Maximum target rect shift (px) tolerated for a stationary touch before the
 *  hold cancels safely. */
export const SHIFT_TOLERANCE_PX = 4

type HoldPhase = 'idle' | 'holding' | 'draining' | 'refused'
type RefusalSignal = { seq: number; status: number | null }
type BoxRect = { left: number; top: number; right: number; bottom: number }

function clockNow(): number {
  return typeof performance !== 'undefined' ? performance.now() : Date.now()
}

function readBoxRect(el: HTMLElement | null): BoxRect | null {
  if (!el || typeof el.getBoundingClientRect !== 'function') return null
  const r = el.getBoundingClientRect()
  return { left: r.left, top: r.top, right: r.right, bottom: r.bottom }
}

function rectShifted(a: BoxRect | null, b: BoxRect | null): boolean {
  if (!a || !b) return false
  return (
    Math.hypot(b.left - a.left, b.top - a.top) > SHIFT_TOLERANCE_PX
    || Math.hypot(b.right - a.right, b.bottom - a.bottom) > SHIFT_TOLERANCE_PX
  )
}

/** WHICH HOLD AN ACT RELEASES, in the accessibility tree (issue 1090). A
 *  screen-reader user moving by control hears its name and its description,
 *  never the row above it, so with two audiences, two notices or two clocks
 *  every box and hold read alike. Each control in such a row is NAMED by what
 *  the row already shows as its identity (`name`: the ids of those elements),
 *  then its own label, and DESCRIBED by the row's meta line (`description`),
 *  then the weight-note it already named. Ids only, keyed by the hold's own
 *  identity (card and audience, notice, task): no new words. The overlay
 *  row's two acts, whose words his ruling 267 seated, pass none and stay as
 *  they were. */
type Row = { name: string; description: string }
/** The hold's own id and its row's name & description, handed from its act to
 *  the ceremony below without a new prop, so the ceremony's props (and the
 *  reason census's anchors on them) stay as they were; null for the overlay row. */
const HoldNamed = createContext<{ act: string; name: string; description: string } | null>(null)
/** Action-safety state handed from `ReleaseAct` to `HoldToSign` without
 *  adding props, keeping the reason census's anchors on `HoldToSign` intact. */
const HoldActionSafety = createContext<{
  sending: boolean
  draftKey?: string
  refusalSignal: RefusalSignal | null
  hasRefusal: boolean
}>({
  sending: false,
  draftKey: undefined,
  refusalSignal: null,
  hasRefusal: false,
})
const audienceIds = (cardId: string, idx: number) => ({
  who: `holds-audience-who-${cardId}-${idx}`, meta: `holds-audience-meta-${cardId}-${idx}`,
})
const noticeIds = (id: string) => ({
  who: `holds-notice-who-${id}`, id: `holds-notice-id-${id}`, meta: `holds-notice-meta-${id}`,
})
const taskIds = (id: string) => ({
  who: `holds-task-who-${id}`, id: `holds-task-id-${id}`, meta: `holds-task-meta-${id}`,
})

/** THE CEREMONY, SHARED BY THIS LANE'S ACTS — §7.5 hold-to-sign (pointer-hold
 *  or Space-hold, 900ms ink ring with `data-safety-motion`, early release
 *  draining over 450ms and committing nothing) PLUS the founder-ruled issue 961
 *  ("Two separate presses") accessible confirm step: Enter (non-repeat,
 *  unmodified) or a short click opens an inline `.confirmstep` group with
 *  Confirm and Cancel controls. Focus moves onto the group container (never
 *  onto Confirm) so a single Enter or repeated Enter commits nothing; Escape
 *  or Cancel dismisses and restores focus to the trigger; blur leaving the step
 *  dismisses without moving focus; editing the draft, `!ready`, `popstate`,
 *  `pagehide`, or hidden tab cancels cleanly. One `useInFlight` + local guard
 *  disarms both hold and confirm paths together. */
function HoldToSign(
  { ready, label, small, weightId, onCommit, children }:
  { ready: boolean; label: string; small: string; weightId: string
    onCommit: () => Promise<boolean> | void | Promise<void>; children: React.ReactNode },
) {
  const named = useContext(HoldNamed)
  const { sending, draftKey, refusalSignal, hasRefusal } = useContext(HoldActionSafety)
  const [phase, setPhase] = useState<HoldPhase>('idle')
  const phaseRef = useRef<HoldPhase>('idle')
  const [confirming, setConfirming] = useState(false)
  const [localSending, setLocalSending] = useState(false)
  const busy = sending || localSending
  const confirmingRef = useRef(false)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const drainRaf = useRef<number | null>(null)
  const drainStart = useRef<number | null>(null)
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const returnFocus = useRef(false)
  const startRect = useRef<BoxRect | null>(null)
  const activePointerId = useRef<number | null>(null)
  const holdSource = useRef<'pointer' | 'key' | null>(null)
  const held = useRef(false)
  const suppressClick = useRef(false)
  const detachGuards = useRef<(() => void) | null>(null)
  const readyRef = useRef(ready)
  readyRef.current = ready
  const sendingRef = useRef(busy)
  sendingRef.current = busy
  const onCommitRef = useRef(onCommit)
  onCommitRef.current = onCommit
  const inFlight = useRef(false)
  const lastDraft = useRef(draftKey)
  const lastRefusalSeq = useRef<number | null>(null)
  const prevHasRefusal = useRef(hasRefusal)

  const setHoldPhase = useCallback((next: HoldPhase) => {
    phaseRef.current = next
    setPhase(next)
  }, [])

  const stopHoldTimer = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    if (detachGuards.current !== null) {
      detachGuards.current()
      detachGuards.current = null
    }
    startRect.current = null
    activePointerId.current = null
    holdSource.current = null
  }, [])

  const stopDrain = useCallback(() => {
    if (drainRaf.current !== null && typeof cancelAnimationFrame === 'function') {
      cancelAnimationFrame(drainRaf.current)
    }
    drainRaf.current = null
    drainStart.current = null
  }, [])

  const clearImmediate = useCallback((next: HoldPhase = 'idle') => {
    stopHoldTimer()
    stopDrain()
    setHoldPhase(next)
  }, [stopHoldTimer, stopDrain, setHoldPhase])

  const close = useCallback((dismissed: boolean) => {
    confirmingRef.current = false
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

  const cancelWithDrain = useCallback((suppressNextClick = false) => {
    held.current = false
    if (phaseRef.current !== 'holding') return
    if (suppressNextClick) suppressClick.current = true
    stopHoldTimer()
    stopDrain()
    if (typeof requestAnimationFrame !== 'function') {
      suppressClick.current = false
      setHoldPhase('idle')
      return
    }
    drainStart.current = clockNow()
    setHoldPhase('draining')
    const step = () => {
      if (drainStart.current === null || clockNow() - drainStart.current >= DRAIN_MS) {
        drainRaf.current = null
        drainStart.current = null
        suppressClick.current = false
        setHoldPhase('idle')
        return
      }
      drainRaf.current = requestAnimationFrame(step)
    }
    drainRaf.current = requestAnimationFrame(step)
  }, [stopHoldTimer, stopDrain, setHoldPhase])

  const cancelHold = useCallback(() => {
    cancelWithDrain(false)
  }, [cancelWithDrain])

  const attachGuards = useCallback(() => {
    if (detachGuards.current !== null) {
      detachGuards.current()
      detachGuards.current = null
    }
    const checkShift = () => {
      if (phaseRef.current !== 'holding') return
      if (rectShifted(startRect.current, readBoxRect(control.current))) {
        cancelWithDrain(true)
      }
    }
    const onScrollOrResize = () => { cancelWithDrain(true) }
    const onPopState = () => {
      if (phaseRef.current === 'holding') cancelWithDrain(true)
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onPageHide = () => {
      held.current = false
      suppressClick.current = false
      clearImmediate('idle')
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onVisibility = () => {
      if (document.visibilityState === 'hidden') onPageHide()
    }
    window.addEventListener('scroll', onScrollOrResize, { capture: true, passive: true })
    window.addEventListener('resize', onScrollOrResize, { passive: true })
    window.addEventListener('popstate', onPopState)
    window.addEventListener('pagehide', onPageHide)
    document.addEventListener('visibilitychange', onVisibility)
    const vv = window.visualViewport
    if (vv) {
      vv.addEventListener('resize', onScrollOrResize, { passive: true })
      vv.addEventListener('scroll', onScrollOrResize, { passive: true })
    }
    let ro: ResizeObserver | null = null
    if (typeof ResizeObserver === 'function' && control.current) {
      ro = new ResizeObserver(checkShift)
      ro.observe(control.current)
    }
    let po: PerformanceObserver | null = null
    if (typeof PerformanceObserver === 'function') {
      try {
        po = new PerformanceObserver(checkShift)
        po.observe({ type: 'layout-shift', buffered: false })
      } catch {
        po = null
      }
    }
    detachGuards.current = () => {
      window.removeEventListener('scroll', onScrollOrResize, { capture: true })
      window.removeEventListener('resize', onScrollOrResize)
      window.removeEventListener('popstate', onPopState)
      window.removeEventListener('pagehide', onPageHide)
      document.removeEventListener('visibilitychange', onVisibility)
      if (vv) {
        vv.removeEventListener('resize', onScrollOrResize)
        vv.removeEventListener('scroll', onScrollOrResize)
      }
      ro?.disconnect()
      po?.disconnect()
    }
  }, [cancelWithDrain, clearImmediate, close])

  useEffect(() => () => {
    held.current = false
    suppressClick.current = false
    clearImmediate('idle')
  }, [clearImmediate])
  useEffect(() => {
    if (phase !== 'holding' && phase !== 'draining' && !confirming) return
    const onPopState = () => {
      if (phaseRef.current === 'holding') cancelWithDrain(true)
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onPageHide = () => {
      held.current = false
      suppressClick.current = false
      clearImmediate('idle')
      if (confirmingRef.current && !inFlight.current && !sendingRef.current) {
        close(false)
      }
    }
    const onVisibility = () => {
      if (document.visibilityState === 'hidden') onPageHide()
    }
    window.addEventListener('popstate', onPopState)
    window.addEventListener('pagehide', onPageHide)
    document.addEventListener('visibilitychange', onVisibility)
    return () => {
      window.removeEventListener('popstate', onPopState)
      window.removeEventListener('pagehide', onPageHide)
      document.removeEventListener('visibilitychange', onVisibility)
    }
  }, [phase, confirming, cancelWithDrain, clearImmediate, close])
  useEffect(() => {
    if (busy) {
      if (phaseRef.current === 'holding' || phaseRef.current === 'draining') {
        clearImmediate('idle')
      }
      return
    }
    if (!ready) {
      returnFocus.current = false
      if (phaseRef.current === 'holding') cancelWithDrain(false)
      if (!inFlight.current && !sendingRef.current) {
        confirmingRef.current = false
        setConfirming(false)
      }
    }
  }, [ready, busy, clearImmediate, cancelWithDrain])
  useEffect(() => {
    if (lastDraft.current !== draftKey) {
      lastDraft.current = draftKey
      returnFocus.current = false
      if (phaseRef.current === 'holding') cancelWithDrain(false)
      if (!inFlight.current && !sendingRef.current) {
        confirmingRef.current = false
        setConfirming(false)
      }
    }
  }, [draftKey, cancelWithDrain])
  useEffect(() => {
    if (refusalSignal === null) {
      if (phaseRef.current === 'refused') setHoldPhase('idle')
      return
    }
    if (lastRefusalSeq.current !== refusalSignal.seq) {
      lastRefusalSeq.current = refusalSignal.seq
      suppressClick.current = false
      clearImmediate('refused')
      if (confirmingRef.current) {
        const at = document.activeElement
        const stillHere = !at || at === document.body
          || stepRef.current?.contains(at) === true
        close(stillHere)
      }
    }
  }, [refusalSignal, clearImmediate, setHoldPhase, close])
  useEffect(() => {
    if (hasRefusal && !prevHasRefusal.current) {
      if (phaseRef.current === 'holding' || phaseRef.current === 'draining') {
        clearImmediate('refused')
      }
      if (confirmingRef.current) {
        const at = document.activeElement
        const stillHere = !at || at === document.body
          || stepRef.current?.contains(at) === true
        close(stillHere)
      }
    } else if (!hasRefusal && prevHasRefusal.current && refusalSignal === null) {
      if (phaseRef.current === 'refused') setHoldPhase('idle')
    }
    prevHasRefusal.current = hasRefusal
  }, [hasRefusal, refusalSignal, clearImmediate, setHoldPhase, close])
  useEffect(() => { if (confirming) stepRef.current?.focus() }, [confirming])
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
      return (await onCommitRef.current()) === true
    } catch {
      return false
    } finally {
      inFlight.current = false
      setLocalSending(false)
    }
  }

  const commit = () => {
    const source = holdSource.current
    if (!readyRef.current || sendingRef.current || inFlight.current || confirmingRef.current) {
      clearImmediate('idle')
      return
    }
    if (rectShifted(startRect.current, readBoxRect(control.current))) {
      cancelWithDrain(true)
      return
    }
    clearImmediate('idle')
    if (source === 'pointer') held.current = true
    void send()
  }
  function start(source: 'pointer' | 'key', pointerId: number | null) {
    if (!ready || timer.current !== null) return
    if (!readyRef.current || sendingRef.current || inFlight.current) return
    if (confirmingRef.current) {
      confirmingRef.current = false
      setConfirming(false)
    }
    stopDrain()
    held.current = false
    suppressClick.current = false
    startRect.current = readBoxRect(control.current)
    activePointerId.current = pointerId
    holdSource.current = source
    setHoldPhase('holding')
    attachGuards()
    timer.current = setTimeout(commit, HOLD_MS)
  }
  function matchesPointer(pointerId: number | undefined): boolean {
    if (holdSource.current !== 'pointer') return false
    if (activePointerId.current === null) return true
    return pointerId === activePointerId.current
  }
  function openStep() {
    if (!ready || confirming || inFlight.current || busy) return
    if (phaseRef.current === 'holding') cancelWithDrain(false)
    confirmingRef.current = true
    setConfirming(true)
  }
  async function confirm() {
    if (!readyRef.current || inFlight.current || sendingRef.current) return
    let accepted = false
    try {
      accepted = await send()
    } finally {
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

  const confirmId = named ? `${named.act}-confirm` : undefined
  return (
    <div className="actrow">
      <button
        type="button"
        ref={control}
        id={named ? named.act : undefined}
        className={`fill signhold${phase === 'holding' ? ' holding' : ''}${phase === 'draining' ? ' draining' : ''}`}
        data-hold-state={phase}
        data-refusal-status={phase === 'refused' && refusalSignal?.status ? String(refusalSignal.status) : undefined}
        disabled={!ready}
        aria-describedby={weightId}
        aria-labelledby={named ? `${named.name} ${named.act}` : undefined}
        // POINTER-HOLD OR SPACE-HOLD (§7.5) PLUS ISSUE 961 TWO SEPARATE
        // PRESSES: Enter or a short click opens the inline confirm step and
        // never commits on its own.
        onPointerDown={(ev) => {
          if (ev.button !== 0) return
          start('pointer', typeof ev.pointerId === 'number' ? ev.pointerId : null)
        }}
        onPointerMove={(ev) => {
          if (!matchesPointer(ev.pointerId)) return
          if (rectShifted(startRect.current, readBoxRect(control.current))) {
            cancelWithDrain(true)
          }
        }}
        onPointerUp={(ev) => {
          if (!matchesPointer(ev.pointerId)) return
          if (phaseRef.current === 'holding') cancelWithDrain(false)
        }}
        onPointerLeave={(ev) => {
          if (holdSource.current === 'key') return
          if (holdSource.current === 'pointer' && activePointerId.current !== null && ev.pointerId !== activePointerId.current) {
            return
          }
          cancelWithDrain(true)
        }}
        onPointerCancel={(ev) => {
          if (!matchesPointer(ev.pointerId)) return
          cancelWithDrain(true)
        }}
        onTouchMove={() => {
          if (phaseRef.current !== 'holding') return
          if (rectShifted(startRect.current, readBoxRect(control.current))) {
            cancelWithDrain(true)
          }
        }}
        onTouchCancel={() => cancelWithDrain(true)}
        onContextMenu={() => cancelWithDrain(true)}
        onClick={() => {
          if (held.current) { held.current = false; return }
          if (suppressClick.current) { suppressClick.current = false; return }
          openStep()
        }}
        onKeyDown={(ev) => {
          if (
            ev.key === 'Enter'
            && !ev.ctrlKey && !ev.altKey && !ev.metaKey && !ev.shiftKey
          ) {
            ev.preventDefault()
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
          if (isSpaceKey(ev) && phaseRef.current === 'holding') cancelWithDrain(false)
        }}
        onBlur={cancelHold}
      >
        {label}
        {/* the accountability line, never optional — it names the human
            whose act this is at the console. ⚑ build-authored. */}
        <small>{small}</small>
        {/* THE INK RING. `data-safety-motion` is §11-A10's hook: the
            reduced-motion block does not reach it, so the 900ms stands for
            the operator who most needs the deliberation. */}
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      {/* §5.2's law — the consequence beside the button, and what the record
          will and will not say. ⚑ build-authored, per act. */}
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
            if (ev.key === 'Escape') {
              ev.preventDefault()
              if (!inFlight.current && !sendingRef.current) close(true)
            }
          }}
          onBlur={(ev) => {
            const next = ev.relatedTarget as Node | null
            if (!next) {
              if (inFlight.current || sendingRef.current) return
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
            aria-describedby={named ? named.description : weightId}
            disabled={!ready || busy}
            onClick={() => { void confirm() }}
          >
            {CONFIRM(label)}
          </button>{' '}
          <button
            type="button"
            className="quiet"
            disabled={busy}
            onClick={() => { if (!inFlight.current && !sendingRef.current) close(true) }}
          >
            {CANCEL}
          </button>
        </div>
      )}
    </div>
  )
}

/** One act's POST, the siblings' wire shape: the server's own `detail`
 *  surfaced whole (§7.3 — never narrowed), a machine fallback only when a
 *  response carries no sentence at all (⚑ build-authored fallbacks). */
async function post(url: string, body: unknown, fallback: string,
                    answer: (r: Response) => Response,
                    onResponse?: (r: Response) => void) {
  // The act's answer passes through its `useAct` (ruling 213, issue 534): a
  // 401 asks the session seam, and an accepted act empties the drafts it
  // carried. The act still throws its own refusal below.
  const r = answer(await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }))
  onResponse?.(r)
  if (!r.ok) {
    const parsed = await r.json().catch(() => null)
    try {
      // A validation 422's detail is a LIST, not a sentence — only a string
      // detail or structured `{ code, message }` is the server's own words;
      // anything else earns the fallback.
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
      tagAuthError(err, r)
      throw err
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

/** THE SHARED SHAPE OF ALL FOUR ACTS — a typed reason, then the ceremony.
 *  Every one of these holds is released by a NAMED HUMAN WITH A REASON: the
 *  four stores each refuse a blank one in their own words, and the button
 *  arms on `hasVisibleCharacter` so it can never arm where the server would
 *  refuse. The reason travels AS TYPED — this posts `reason`, never a
 *  cleaned copy of it. */
function ReleaseAct(
  { id, draftKey = `release:${id}`, url, refusalKey = url, well, label, small, lead, meta, seat, row, onActed }:
  { id: string; draftKey?: string; url: string; refusalKey?: string; well: string; label: string; small: string
    lead: React.ReactNode; meta: string; seat: Seat; row?: Row
    onActed: () => void },
) {
  const [reason, setReason] = useDraft(draftKey)
  const answer = useAct(setReason)
  // in flight is the seat's, not this mount's (issue 941, slice 0)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(refusalKey)
  const refusalSeqRef = useRef(0)
  const [refusalSignal, setRefusalSignal] = useState<RefusalSignal | null>(null)
  const ready = hasVisibleCharacter(reason) && !sending
  const commit = async (): Promise<boolean> => {
    let ok = false
    await once(async () => {
      ok = await release()
    })
    return ok
  }
  async function release(): Promise<boolean> {
    setRefused(null)
    setRefusalSignal(null)
    let status = 0
    try {
      // The reason is the body's ONE fact — the human is the session's
      // witnessed operator, and every one of these bodies FORBIDS extras.
      await post(
        url,
        { reason },
        'the act was refused',
        answer,
        (r) => {
          if (!r.ok) {
            status = r.status
            refusalSeqRef.current += 1
            setRefusalSignal({ seq: refusalSeqRef.current, status: r.status })
          }
        },
      )
      onActed()
      return true
    } catch (err) {
      if (status === 0) {
        refusalSeqRef.current += 1
        setRefusalSignal({ seq: refusalSeqRef.current, status: null })
      }
      setRefused((err as Error).message, authEpochOf(err))
      return false
    }
  }
  return (
    // issue 1090: the ceremony names its hold by this row (none for the
    // overlay's acts)
    <HoldNamed.Provider value={row ? { act: `hold-act-${id}`, name: row.name, description: row.description } : null}>
    <div className="escact">
      {/* ⚑ the reason well's question, the A43 ask-class shape. */}
      <label className="reasonlabel" htmlFor={`hold-${id}`}
             id={row && `hold-label-${id}`}>{well}</label>
      <input
        id={`hold-${id}`}
        className="reasonin"
        aria-labelledby={row && `${row.name} hold-label-${id}`}
        aria-describedby={row && row.description}
        value={reason}
        disabled={sending}
        onChange={(ev) => {
          setRefused(null)
          setRefusalSignal(null)
          setReason(ev.target.value)
        }}
      />
      <HoldActionSafety.Provider value={{
        sending,
        draftKey: `${seat.handle}\u0000${url}\u0000${reason}`,
        refusalSignal,
        hasRefusal: refused !== null,
      }}>
      <HoldToSign
        ready={ready}
        label={label}
        small={`${small} by ${seat.display_name} · reason required · sealed`}
        // what the hold is described by: its row's meta line, then its
        // weight-note (issue 1090); the weight-note alone where no row is
        weightId={row ? `${row.description} weight-${id}` : `weight-${id}`}
        onCommit={commit}
      >
        <p className="wnote" id={`weight-${id}`}>
          <b>{lead}</b>{' '}
          The hold is the weight.
          <span className="wmeta">{meta}</span>
        </p>
      </HoldToSign>
      </HoldActionSafety.Provider>
      {refused && (
        // §7.3 / DON'T 2 — amber ATTENTION carrying the server's sentence,
        // never alarm, and the row STAYS OPEN: a refused act must leave the
        // hold exactly where it was.
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
    </HoldNamed.Provider>
  )
}

/** HOLD 1 · THE EMERGENCY OVERLAY (§5.8, M5a's ruling ④). The machine's
 *  half advances `engaged` to `contact attempted` when the deflection is
 *  actually rendered to the person; THIS is the human's half — a named
 *  operator acknowledging the person reached the emergency channel. From
 *  `engaged` there is no human act at all and the row says so instead of
 *  offering a ceremony `confirm_handoff`'s CAS would refuse. */
// (2026-10-01, EM-1, the founder's ruling 126: for a TEXTED card, `smsOnly`,
// the machine's half can never fire, and a named human's own recorded
// attempt stands in for it — offered at `engaged` and again at
// `contact_attempted`, beside the incumbent confirmation. Both incumbent
// sentences below are false for such a card, so the texted branch wraps them
// and renders its own, each a draft.)
// (2026-10-11, J6, the founder's ruling 246: a WEB card with no render
// confirmation from its page takes the same attempt once past the provisional
// clock — `attemptOpen`, the read's `attempt_open`. The incumbent `engaged`
// sentence below was false from then on; it gives way to the shortest true
// one; at `contact_attempted` such a card was moved by a human's record, not
// a render, so it reads W-2. Both are drafts the design round locks.)
// (2026-11-04, bare-appeal-end, the hand's decision: the
// same attempt, on the card an un-anchored appeal births: no report, so no
// render can ever fire for it. `attemptOpen` with `smsOnly` and `unrendered`
// false reads that card alone; at `engaged` it says BARE_REACH, and at
// `contact_attempted` W-2. The confirmation is unchanged at both.)
// DRAFT — not seated (SR-5; ruling 126): W-2 (hoisted 2026-10-11 by J6,
// which reuses it).
const ATTEMPT_RECORDED = 'A named human recorded an attempt to reach this '
  + 'person. A named human confirms the person reached the emergency '
  + 'channel — or records another attempt.'
// DRAFT — not seated (SR-5; J6 round 3, door 5042's A3; the design round
// locks it, ruling 147): the web row's counterpart to the texted row's W-1 —
// how anyone could reach a person who reported on the web.
// (2026-10-12, J6 round 4, door 5042's round-3 A1 and door 5078's A2: the
// third sentence ~~"If your campus tries to reach them by its own means,
// record here what was tried and what happened."~~ follows W-1's
// tightening: it asks for the operator's OWN attempt, the one the act
// beneath seals in their name.)
const WEB_REACH = 'This person reported on the web. This panel shows no way '
  + 'to reach them, and nothing on this console can call, text or write to '
  + 'them. If you try to reach them by your campus\'s own means, record here '
  + 'what you tried and what happened.'
// DRAFT — not seated (SR-5; the hand's decision; the design
// round locks it, ruling 147): WEB_REACH's counterpart for the card an
// un-anchored appeal births. Each sentence is true in its exact scope, "this
// case", "this panel" and "this console": the appeals list shows what she said
// and never who asked. It asks for the operator's own attempt and claims no
// reach.
const BARE_REACH = 'This person appealed on the web, and this case holds no '
  + 'report. This panel shows no way to reach them. Nothing on this console '
  + 'can call, text or write to them. If you try to reach them by your '
  + 'campus\'s own means, record here what you tried and what happened.'

function OverlayRow(
  { cardId, overlay, smsOnly, attemptOpen, renderedLate, unrendered, minutes,
    attemptCount = 0, seat, onActed }:
  { cardId: string; overlay: string; smsOnly: boolean; attemptOpen: boolean
    renderedLate: boolean; unrendered: boolean; minutes: number | undefined
    attemptCount?: number; seat: Seat | null; onActed: () => void },
) {
  const releasable = overlay === RELEASABLE_OVERLAY
  const attemptable = smsOnly || attemptOpen
  // (2026-10-13, J6 round 7, door 5078's round-3 A2: ~~`attemptable ||
  // renderedLate || !releasable`~~ marked the texted row too, whose only
  // words — W-1 to W-8 — the founder's ruling 267
  // (exchange/RULINGS_2026-10-13.md:27) seated. The mark now shows on
  // exactly the states that show a J6 sentence that ruling left unlocked:
  // S1 with WEB_REACH, or "No attempt can be recorded here for this
  // channel.", at `engaged`; S3 after a late render; W-2 reused on a web
  // row at `contact_attempted` with the attempt open — and on no state of a
  // wholly texted card. `attempt_open` is true for every texted card, hence
  // the `!smsOnly` outside.)
  // (2026-11-04, bare-appeal-end, the hand's decision: the
  // same term marks an appeal's bare card at `engaged`, with BARE_REACH, and
  // at `contact_attempted`, with W-2. Its words are as unlocked as J6's.)
  const showsUnlockedJ6Words =
    !smsOnly && (attemptOpen || renderedLate || !releasable)
  return (
    <div className="esc high">
      {/* ⚑ */}
      <div className="esckick">emergency overlay · the hold is live</div>
      <div className="escwho">{overlay}</div>
      {smsOnly ? (
        <div className="escmeta">
          {/* ~~DRAFT — not seated (SR-5; ruling 126)~~ seated by his ruling
              267 (2026-10-13), the mark off at this landing: W-2, then
              W-1. */}
          {/* (2026-10-12, door 5078's A1 and A3: W-1's third sentence read
              ~~"If your campus tries to reach them by its own means, record
              here what was tried and what happened; the handoff can be
              confirmed after that."~~ It now asks for the operator's OWN
              attempt, the one W-4 and W-6 seal in their name, and is two
              sentences. Its first two sentences are unchanged: each is true
              only in its exact scope, "this panel" and "this console"
              (door 5078's A2).) */}
          {releasable
            ? ATTEMPT_RECORDED
            : 'This person reported by text. This panel shows no number for '
              + 'them, and nothing on this console can call or text them. '
              + 'If you try to reach them by your campus\'s own means, '
              + 'record here what you tried and what happened. Then the '
              + 'handoff can be confirmed.'}
        </div>
      ) : (
      <div className="escmeta">
        {/* ⚑ THE ROW DOES NOT CLEAR — IT GROWS A BUTTON. This said "this
            row clears when the member surface records the attempt" for the
            few hours between its writing and the door that read it (F5),
            and it is false: `OVERLAY_LIVE` is `{engaged,
            contact_attempted}`, so the member surface's write moves
            `engaged → contact_attempted` and the overlay is STILL a hold.
            An operator who read the old words concluded there was nothing
            to do here and left — the abandonment this lane was built to
            end. */}
        {releasable && renderedLate
          // DRAFT — not seated (SR-5; J6 round 2; the design round locks
          // it, ruling 147): the render came after a recorded attempt.
          // (2026-10-12, J6 round 4, door 5042's round-3 A3: derived from
          // his ratified "Shown a better door" (`lexicon.ts`, A35-RAT), the
          // word the Ledger gives this very seal; ~~the old sentence said the
          // page had confirmed it after the attempt.~~)
          ? 'The page showed a better door after the attempt was recorded.'
          : releasable && attemptOpen
          ? ATTEMPT_RECORDED
          : releasable
          ? 'the deflection was rendered — a named human confirms the '
            + 'person reached the emergency channel'
          // DRAFT — not seated (SR-5; ruling 246; the design round locks
          // it, ruling 147). ~~"the deflection has not been rendered to the
          // person yet. Nothing here can confirm a handoff that has not
          // been attempted; this row will offer its act once the member
          // surface records the attempt."~~ — false since J6: past the
          // clock the seated operator's own recorded attempt moves it.
          // (J6 round 2, door 4992's A5: the minutes are the read's,
          // PS-108's value, no longer a literal here.)
          // (J6 round 3, door 5042's A3: ~~"after ${minutes} minutes a named
          // human may record their own attempt here"~~ — anchored to when the
          // minutes run, and followed by the web row's counterpart to the
          // texted row's W-1. "Confirmed the guidance" means the page
          // confirmed it SHOWED the guidance, never that anyone read it; the
          // idiom is the design round's to settle, marked as such here.)
          // (J6 round 3, door 5041's A5: a read without the minutes keeps
          // the true half and never prints "undefined".)
          // (2026-10-12, J6 round 4, door 5042's round-3 A3: ~~"The page
          // has not confirmed the guidance."~~ — derived from his "Shown a
          // better door", and never "not shown": a queued report is shown
          // the guidance with no seal, so the negative keeps "confirmed".)
          : unrendered
          ? 'The page has not confirmed it showed a better door. '
            + (Number.isFinite(minutes)
              // (2026-10-12, J6 round 4, door 5042's round-3 A5: ~~"after
              // the report arrived"~~ — his Ledger word, one clock and one
              // phrasing with the refusal, and no second reading on the
              // queued path, whose `arrived_at` is earlier.)
              ? `From ${minutes} minutes after this case opened, a named `
                + 'human may record their own attempt here. '
              : '')
            + WEB_REACH
          // (2026-11-04, bare-appeal-end: with `smsOnly` and `unrendered`
          // false, the open attempt means an appeal's bare card alone.)
          : attemptOpen
          ? BARE_REACH
          // DRAFT — not seated (SR-5; J6 round 2, doors 4992 A3 and 4993
          // A7; the design round locks it, ruling 147): a card with no
          // report, or from another channel, takes no recorded attempt.
          // (2026-11-04, bare-appeal-end, the hand's decision: ~~"a card with no report"~~ — a card with no report and no
          // appeal; an appeal's bare card takes the branch above.)
          : 'No attempt can be recorded here for this channel.'}
      </div>
      )}
      {/* ~~RULING 147 — a changed operator screen carries his phrase
          "DRAFT, not locked" once, as text an assistive technology reads.~~
          (struck 2026-10-13, door 5079's A3: this row no longer carries
          the mark; the dated lines below say why.)
          ~~ponytail: it wears the Ledger's quiet-note face (`.exportnote`)
          rather than minting a rule; it goes when he locks or strikes the
          row.~~
          ~~`{smsOnly && (<p className="exportnote">DRAFT, not locked</p>)}`~~
          — it went at this landing (2026-10-13): his ruling 267 locked W-1
          to W-8, the only words this row adds, as rendered, so the row is
          no longer a draft in any state and carries no mark. */}
      {showsUnlockedJ6Words && (
        // RULING 147 — a changed operator screen carries his phrase
        // "DRAFT, not locked" once, as text an assistive technology reads.
        // ponytail: it wears the Ledger's quiet-note face (`.exportnote`)
        // rather than minting a rule; it goes when he locks or strikes the
        // row.
        // (2026-10-14, J6 round 9: the struck lines above speak of the
        // texted row; on a web card this row still adds J6's unlocked
        // words, so the mark returns for those states only —
        // `showsUnlockedJ6Words`, above.)
        <p className="exportnote">DRAFT, not locked</p>
      )}
      {attemptable && (seat
        ? (
          <ReleaseAct
            id={`attempt-${cardId}`}
            draftKey={`release:attempt-${cardId}:${overlay}:${attemptCount}`}
            refusalKey={`release:attempt-${cardId}:${overlay}:${attemptCount}`}
            url={`/api/console/cards/${cardId}/contact-attempted`}
            // ~~DRAFT — not seated (SR-5; ruling 126)~~ seated by his ruling
            // 267 (2026-10-13), the mark off at this landing: W-3 to W-7.
            well={'What was tried, by what means, and what happened — in '
              + 'your words. Not their number or name.'}
            label="Hold to record your attempt"
            small="recorded"
            lead="Your attempt is sealed in your name."
            // (2026-10-12, door 5078's A3: W-7 ~~"…was reached; the
            // emergency hold stays…"~~ is split at its semicolon, no word
            // changed, so neither piece runs past 20 words.)
            meta={'your record of what was tried — never a claim that '
              + 'anyone was reached. The emergency hold stays until a '
              + 'named human confirms the handoff'}
            seat={seat}
            onActed={onActed}
          />
        )
        // ~~DRAFT — not seated (SR-5; ruling 126)~~ seated by his ruling
        // 267 (2026-10-13), the mark off at this landing: W-8.
        : <Unsigned act="record a contact attempt" />)}
      {releasable && (seat
        ? (
          <ReleaseAct
            id={`overlay-${cardId}`}
            url={`/api/console/cards/${cardId}/handoff-confirmed`}
            well="How you know the person was handed off, in your words"
            label="Hold to confirm the handoff"
            small="confirmed"
            lead="The emergency hold releases."
            meta={'your acknowledgment that the person reached the '
              + 'channel — never a claim that anyone answered them'}
            seat={seat}
            onActed={onActed}
          />
        )
        : <Unsigned act="confirm this handoff" />)}
    </div>
  )
}

/** HOLD 2 · THE OBLIGATION (D-059's discharge law). One ratified audience
 *  still owed a notice. The act ends an obligation that is STILL OWED — an
 *  audience a notice already served is ended by the notice, not by a
 *  human's excuse, and the store refuses to blur the two.
 *
 *  **AND `unserved` MEANS TWO DIFFERENT THINGS, WHICH IS WHY THIS ROW ASKS
 *  WHETHER A NOTICE IS LIVE ON ITS SLOT** (the door's F3, 2026-08-30). The
 *  audience row goes `unserved → served` only when a notice reaches its
 *  honest lifecycle end, so for the WHOLE live window — approved,
 *  dispatching, `notice_active` — the column still reads `unserved` while a
 *  notice is standing to those very people. This row used to print *"this
 *  campus has not told these people and has not said why not"* in that
 *  state, four inches above the notice row saying its dispatch was live,
 *  with `Hold to discharge the obligation` immediately beneath it. That is
 *  the NORMAL mid-incident card, and at 2 AM the operator who believes the
 *  first sentence reaches for the adjacent button.
 *
 *  `protect.py`'s CAS now refuses that discharge — but a refusal an
 *  operator has to earn by pressing the wrong button is a worse surface,
 *  not a fixed one. So the row asks the same question the store asks, from
 *  the same read (`NoticeHold.audience_idx`), and where a notice is live it
 *  says what is true and points one row down at the act that IS lawful:
 *  resolving the notice serves this audience and clears both holds. The
 *  ceremony is withheld exactly the way this screen already withholds it
 *  from an `engaged` overlay and an `approved` notice — "the states with no
 *  human act SAY SO rather than offering a button the store would refuse."
 */
function AudienceRow(
  { cardId, a, live, seat, onActed }:
  { cardId: string; a: AudienceHold; live: boolean; seat: Seat | null
    onActed: () => void },
) {
  const ids = audienceIds(cardId, a.audience_idx)
  return (
    <div className="esc">
      {/* ⚑ */}
      <div className="esckick">
        {live
          ? 'obligation · a notice is standing to these people'
          : 'obligation · a notice is still owed'}
      </div>
      <div className="escwho" id={ids.who}>{`audience ${a.audience_idx}`}</div>
      {/* ⚑ */}
      <div className="escmeta" id={ids.meta}>
        {'status '}
        <span className="mono">{a.status}</span>
        {live
          ? ' · a notice on this slot has not finished — the record does '
            + 'not yet say these people were reached, and it does not say '
            + 'they were not. There is nothing to excuse while a notice is '
            + 'standing: end the notice below, and this row ends with it'
          : ' · this campus has not told these people and has not said '
            + 'why not'}
      </div>
      {!live && (seat
        ? (
          <ReleaseAct
            id={`aud-${cardId}-${a.audience_idx}`}
            // ONE template literal, not two concatenated: a caller-census
            // greps for the route's shape, and a URL split across a `+`
            // reads as UNCALLED to every one of them (measured — this
            // arc's own before/after census scored it NO until this line).
            url={`/api/console/cards/${cardId}/audiences/${a.audience_idx}/discharge`}
            row={{ name: ids.who, description: ids.meta }}
            well="Why these people are no longer owed a notice, in your words"
            label="Hold to discharge the obligation"
            small="discharged"
            lead="This campus stops owing these people a notice."
            meta={'your ruling, sealed in your name, with your reason — '
              + 'never a record that anyone was told'}
            seat={seat}
            onActed={onActed}
          />
        )
        : <Unsigned act="discharge this obligation" />)}
    </div>
  )
}

function formatCapWindow(windowSeconds: number): string {
  if (!Number.isInteger(windowSeconds) || windowSeconds <= 0) return ''
  if (windowSeconds % 3600 === 0) return `${windowSeconds / 3600}h`
  return `${windowSeconds}s`
}

/** HOLD 3 · THE LIVE NOTICE (§5.9: an in-flight notice blocks the quiet
 *  exits). Only `notice_active` has a human ending here; the other two
 *  in-flight states are answered elsewhere and the row says which. */
function NoticeRow(
  { n, capHeld = false, seat, onActed }:
  { n: NoticeHold; capHeld?: boolean; seat: Seat | null; onActed: () => void },
) {
  const resolvable = n.state === RESOLVABLE_NOTICE
  const ids = noticeIds(n.notice_id)
  return (
    <div className="esc">
      {/* ⚑ */}
      <div className="esckick">notice · still in flight</div>
      <div className="escwho" id={ids.who}>{n.state}</div>
      <div className="escmeta" id={ids.meta}>
        <span className="mono" id={ids.id}>{n.notice_id}</span>
        {' · '}
        {/* ⚑ THE READ KNOWS A ROW STATE, NOT A PERSON. This said "people
            are reading this notice now" for the few hours between its
            writing and the door that read it (F2), and this file's own
            read header forbids exactly that: "an audience is a SLOT and a
            notice is a DRAFT: the people behind them live in
            `delivery_projections`, which this read never touches."
            `notice_active` is the DISPATCH MACHINERY's word for itself. */}
        {resolvable
          ? 'this notice\'s dispatch is live'
          : 'this one is not ended here — an approved notice is recalled '
            + 'in the case-room, and one already dispatching is on the '
            + 'wire, where the honest answer is to wait'}
        {capHeld ? ' · held by rolling-window send cap' : ''}
      </div>
      {resolvable && (seat
        ? (
          <ReleaseAct
            id={`notice-${n.notice_id}`}
            url={`/api/console/notices/${n.notice_id}/resolve`}
            row={{ name: `${ids.who} ${ids.id}`, description: ids.meta }}
            well="Why the matter is over, in your words"
            label="Hold to resolve the notice"
            small="resolved"
            lead="The notice stops standing, and its audience ends with it."
            meta={'held rows end unsent, with your reason on each — never '
              + 'a recall of anything already delivered'}
            seat={seat}
            onActed={onActed}
          />
        )
        : <Unsigned act="resolve this notice" />)}
    </div>
  )
}

/** Issue 2645: one in-flight notice actively held by Gate 6's rolling-window
 *  aggregate send cap (covering both `approved` pre-dispatch holds and
 *  quiet-hours `notice_active`/`dispatching` thaw holds). Amber attention
 *  (`.esc.high`), never alarm; counts and ids only, zero person-data. */
function AggregateCapHoldItem({ h }: { h: AggregateCapHoldRow }) {
  const isNoticeActive = h.state === 'notice_active'
  const isDispatching = h.state === 'dispatching'
  const heldAge = h.held_at ? age(h.held_at) : ''
  const hasCounts = Number.isInteger(h.combined_count)
    && Number.isInteger(h.cap)
    && (h.cap as number) >= 0
    && (h.combined_count as number) > (h.cap as number)
  const formattedWindow = Number.isInteger(h.window_seconds)
    && (h.window_seconds as number) > 0
    ? formatCapWindow(h.window_seconds as number)
    : ''
  const windowLabel = formattedWindow ? ` in ${formattedWindow}` : ''
  return (
    <div className="esc high">
      <div className="esckick">
        {isNoticeActive
          ? 'rolling-window send cap · queued deliveries held'
          : 'rolling-window send cap · dispatch held'}
      </div>
      <div className="escwho">{h.state}</div>
      <div className="escmeta">
        <span className="mono">{h.notice_id}</span>
        {' · audience '}
        <span className="mono">{h.audience_idx}</span>
        {hasCounts
          ? ` · ${h.combined_count} distinct people > cap ${h.cap}${windowLabel}`
          : ''}
        {heldAge ? (
          <>
            {' · held '}
            <span className="mono">{heldAge}</span>
          </>
        ) : null}
        {isNoticeActive
          ? ' · remaining queued deliveries cannot thaw automatically; '
            + 'a second distinct human approval or a fresh notice is required'
          : isDispatching
            ? ' · dispatch cannot complete automatically; a second distinct '
              + 'human approval or a fresh notice is required'
            : ' · signed, not dispatched; a second distinct human approval '
              + 'or a fresh notice is required'}
      </div>
    </div>
  )
}

/** HOLD 4 · THE OPEN CLOCK (floor 4, 0115's `stale_blocks_terminals`). The
 *  sweep noticed silence on this card and a named human must answer it — a
 *  quiet veto may not be buried by closing the card over it. */
function TaskRow(
  { t, seat, onActed }:
  { t: TaskHold; seat: Seat | null; onActed: () => void },
) {
  const ids = taskIds(t.task_id)
  return (
    <div className="esc">
      {/* ⚑ */}
      {/* (2026-10-12, J6 round 4, door 5042's round-3 A8: for a
          `handoff_unconfirmed` task, a kicker saying the clock saw silence is not true
          — it opens when no handoff is confirmed on the cadence, often just
          after a human acted. DRAFT — not seated (SR-5; the design round
          words it, ruling 147); made true, not final.) */}
      {/* (2026-10-12, J6 round 5, door 5042's round-4 B1: ~~"the handoff
          is unconfirmed past its clock"~~ stated a present fact this row
          cannot read — it gets the task's kind, id and age, not the
          overlay; confirm_handoff closes no task, and only a named human's
          answer resolves one — so after a confirmation it was false. The
          kicker says only what opened the task, in the past tense. DRAFT
          for the lock, item 48.) */}
      <div className="esckick">
        {t.kind === 'handoff_unconfirmed'
          ? 'escalation · the handoff went unconfirmed past its clock'
          : 'escalation · the clock noticed silence'}
      </div>
      <div className="escwho" id={ids.who}>{t.kind}</div>
      <div className="escmeta" id={ids.meta}>
        <span className="mono" id={ids.id}>{t.task_id}</span>
        {' · open '}
        <span className="mono">{age(t.opened_at)}</span>
      </div>
      {/* (2026-10-12, J6 round 5, door 5042's round-4 A3: the mark moves
          from under the kicker to after the row's lines, as in OverlayRow.) */}
      {t.kind === 'handoff_unconfirmed' && (
        <p className="exportnote">DRAFT, not locked</p>
      )}
      {seat
        ? (
          <ReleaseAct
            id={`task-${t.task_id}`}
            url={`/api/console/stale/${t.task_id}/resolve`}
            row={{ name: `${ids.who} ${ids.id}`, description: ids.meta }}
            // (2026-10-12, J6 round 5, door 5042's round-4 A2: for a
            // `handoff_unconfirmed` task "the silence" was untrue — it opens
            // when no handoff is confirmed on the cadence, often just after
            // a human acted. DRAFT — not seated (SR-5; the lock's, item 48).
            // The raw kind stays in `.escwho` above: every row on this panel
            // shows its machine word under its kicker, the overlay row its
            // overlay and this row its kind, and that word is what the
            // Ledger and the record carry.)
            well={t.kind === 'handoff_unconfirmed'
              ? 'What you did after the handoff went unconfirmed, in your words'
              : 'What you did about the silence, in your words'}
            label="Hold to answer the clock"
            small="answered"
            lead="This escalation stops waiting."
            // ⚑ THE PROMISE IS GONE. The tail read "— the card clears only
            // when its last open clock closes" for the few hours between
            // its writing and the door that read it (F10). Strictly it is
            // a NECESSARY condition; at 2 AM it reads as a SUFFICIENT one,
            // and this file's own header disclaims exactly that: "IT
            // REPORTS, IT DOES NOT PROMISE." What the record will hold is
            // complete without it.
            meta="the task keeps your name and your sentence"
            seat={seat}
            onActed={onActed}
          />
        )
        : <Unsigned act="answer this clock" />}
    </div>
  )
}

/** Harm-correction / HR-2 return hold (`holds.py::CorrectionHold`).
 *  Ids, raw machine reason word, and harmed-people count only — never a
 *  person's identity.
 *  DRAFT — not seated (Founder Ruling F5): operator-only chrome copy. */
function CorrectionHoldRow({ c }: { c: CorrectionHold }) {
  return (
    <div className="esc">
      {/* DRAFT — not seated (Founder Ruling F5) */}
      <div className="esckick">correction · blocks closure</div>
      <div className="escwho">{c.reason}</div>
      <div className="escmeta">
        <span className="mono">{`${c.people} harmed`}</span>
        {c.notice_id && (
          <>
            {' · notice '}
            <span className="mono">{c.notice_id}</span>
          </>
        )}
        {c.correction_event_id && (
          <>
            {' · correction '}
            <span className="mono">{c.correction_event_id}</span>
          </>
        )}
      </div>
    </div>
  )
}

/** Zero-audience rest-gate hold (ruling 118, `holds.py::RestHold`).
 *  Notice id and raw machine words only — never a person's identity.
 *  DRAFT — not seated (Founder Ruling F5): operator-only chrome copy. */
function RestHoldRow({ r }: { r: RestHold }) {
  return (
    <div className="esc">
      {/* DRAFT — not seated (Founder Ruling F5) */}
      <div className="esckick">rest gate · rail item live</div>
      <div className="escwho">{r.reason}</div>
      <div className="escmeta">
        {'notice '}
        <span className="mono">{r.notice_id}</span>
        {' · state '}
        <span className="mono">{r.state}</span>
        {' · reason '}
        <span className="mono">{r.reason}</span>
      </div>
    </div>
  )
}

/** Reporter ride-back verification hold (rulings 134–137, `holds.py::RideBackHold`).
 *  Ids, raw machine words, and formatted UTC timestamps only — never a phone
 *  number, member token, or reporter words.
 *  DRAFT — not seated (Founder Ruling F5): operator-only chrome copy. */
function RideBackHoldRow({ rb }: { rb: RideBackHold }) {
  const unsentUntil = rb.unsent_until ? formatUtcStamp(rb.unsent_until) : ''
  const windowEndsAt = rb.window_ends_at ? formatUtcStamp(rb.window_ends_at) : ''
  return (
    <div className="esc">
      {/* DRAFT — not seated (Founder Ruling F5) */}
      <div className="esckick">ride-back ask · blocks attestation</div>
      <div className="escwho">{rb.state}</div>
      <div className="escmeta">
        {'ask '}
        <span className="mono">{rb.ask_id}</span>
        {' · state '}
        <span className="mono">{rb.state}</span>
        {rb.answer && (
          <>
            {' · answer '}
            <span className="mono">{rb.answer}</span>
          </>
        )}
        {rb.why && (
          <>
            {' · why '}
            <span className="mono">{rb.why}</span>
          </>
        )}
        {unsentUntil && (
          <>
            {' · unsent until '}
            <span className="mono">{unsentUntil}</span>
          </>
        )}
        {windowEndsAt && (
          <>
            {' · window ends '}
            <span className="mono">{windowEndsAt}</span>
          </>
        )}
      </div>
    </div>
  )
}

/** Member's alarm waiting in the intake queue (issue 690, `holds.py::alarm_waiting`).
 *  Amber attention (`.esc.high`), never alarm; zero alarm text or member identity.
 *  DRAFT — not seated (Founder Ruling F5): operator-only chrome copy. */
function AlarmWaitingRow() {
  return (
    <div className="esc high">
      {/* DRAFT — not seated (Founder Ruling F5) */}
      <div className="esckick">intake queue · alarm waiting</div>
      <div className="escwho">alarm_waiting</div>
      <div className="escmeta">
        A member&apos;s alarm for this card is waiting in the intake queue
        and blocks closure until it is processed.
      </div>
    </div>
  )
}

/** Clock-ended dispatch whose signed audience cannot be read (issue 844,
 *  `holds.py::UnreadableAudienceHold`). Notice id, slot index, and bounded
 *  machine words only — never a recipient identity or raw artifact payload.
 *  DRAFT — not seated (Founder Ruling F5): operator-only chrome copy. */
function UnreadableAudienceHoldRow({ u }: { u: UnreadableAudienceHold }) {
  return (
    <div className="esc high">
      {/* DRAFT — not seated (Founder Ruling F5) */}
      <div className="esckick">unreadable audience · blocks closure</div>
      <div className="escwho">{u.reason}</div>
      <div className="escmeta">
        {'notice '}
        <span className="mono">{u.notice_id}</span>
        {' · audience '}
        <span className="mono">{u.audience_idx}</span>
        {' · state '}
        <span className="mono">{u.state}</span>
      </div>
    </div>
  )
}

export function Holds(
  { cardId, seat = null }: { cardId: string; seat?: Seat | null },
) {
  const read = useConsoleRead()
  const [data, setData] = useState<CardHolds | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  // A RE-READ AFTER EVERY ACT, not a local state patch (the siblings'
  // precedent): what the surface then shows is the RECORD's answer to what
  // still holds, read back from the wire.
  const [acted, onActed] = useActed(`holds:${cardId}`)

  useEffect(() => {
    let live = true
    // Cleared before the re-read so an act that lands and a re-read that
    // then FAILS cannot render the old holds beside an admission that they
    // could not be read.
    setData(null)
    setRefused(null)
    read(`/api/console/cards/${cardId}/holds`)
      .then(async (r) => {
        if (r.ok) return r.json()
        // The read is gated (born beside its acts), so 401 is an ordinary
        // answer meaning one specific thing: this browser has no witnessed
        // seat. It rides the amber branch below, NEVER the calm. ⚑
        if (r.status === 401) {
          throw new Error('no operator is signed in — what holds a card '
            + 'open answers only to a witnessed seat')
        }
        const parsed = await r.json().catch(() => null)
        const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
        // ⚑ the read-fail fallback — the server's own `detail` first.
        throw new Error(detail || `the read failed (${r.status})`)
      })
      // A 200 must carry the WHOLE contract — every list and the
      // overlay. A body that parses but is not that shape answered nothing
      // in the contract; admit it rather than crash or blank.
      .then((got) => {
        if (!live) return
        if (isValidCardHolds(got)) {
          setData(got)
        } else {
          // ⚑
          setRefused('the read answered with no record')
        }
      })
      .catch((err: Error) => { if (live) setRefused(err.message) })
    return () => { live = false }
  }, [cardId, acted, read])

  // LOADING IS NOTHING (§7.2, DON'T 10) — the shell is painted and this
  // materializes when the read lands. No spinner, no skeleton.
  if (!data && !refused) return null

  // THE OVERLAY IS A HOLD ONLY WHEN THE STATESPEC SAYS SO, and the read
  // carries that set so this file keeps no copy of `OVERLAY_LIVE`.
  const overlayHolds = data !== null
    && data.live_overlays.includes(data.overlay)
  // Every standing hold class silences the calm and renders its own explicit
  // operator card below so no operator is left staring at a blank holds panel.
  const capHolds = data && Array.isArray(data.aggregate_cap_holds)
    ? data.aggregate_cap_holds
    : []
  const unreadableHolds = data && Array.isArray(data.unreadable_audience_holds)
    ? data.unreadable_audience_holds
    : []
  const rideBackHolds = data && Array.isArray(data.ride_back)
    ? data.ride_back
    : []
  const clear = data !== null && !overlayHolds
    && data.unserved.length === 0 && data.in_flight.length === 0
    && data.open_tasks.length === 0
    && data.rest_holds.length === 0
    && data.correction_holds.length === 0
    && (!data.ride_back || data.ride_back.length === 0)
    && data.alarm_waiting !== true
    && capHolds.length === 0
    && unreadableHolds.length === 0

  return (
    // ⚑ the section's name to a screen-reader user.
    <section className="holds" aria-label="What holds this card open">
      {refused && (
        // §7.3 / DON'T 2 — an amber admission with the bold LEAD, NEVER the
        // calm: an unreadable card reported as free would be the false calm
        // the covenant refuses. ⚑ the lead.
        <p className="escrefused" role="status">
          <b>what holds this card open could not be read</b>
          {` — ${refused}`}
        </p>
      )}

      {clear && (
        // §7.1 — THE BEST STATE, only ever on a read that ANSWERED with all
        // four clauses clear. It says the holds are gone and claims nothing
        // about whether an act exists to close this card. ⚑
        <p className="esccalm">
          Nothing holds this card open — no emergency hold, no obligation
          outstanding, no notice in flight, no clock waiting.
        </p>
      )}

      {data && overlayHolds && (
        <div className="card esccard">
          {/* ⚑ */}
          <div className="escwhat">emergency hold · blocks every terminal</div>
          <OverlayRow cardId={data.card_id} overlay={data.overlay}
                      smsOnly={data.sms_only === true}
                      attemptOpen={data.attempt_open === true}
                      renderedLate={data.rendered_after_attempt === true}
                      unrendered={data.unrendered_web === true}
                      minutes={data.unrendered_minutes}
                      attemptCount={data.attempt_count}
                      seat={seat} onActed={onActed} />
        </div>
      )}

      {data && data.alarm_waiting === true && (
        <div className="card esccard">
          {/* DRAFT — not seated (Founder Ruling F5) */}
          <div className="escwhat">member alarm waiting · blocks closure</div>
          <AlarmWaitingRow />
        </div>
      )}

      {data && data.unserved.length > 0 && (
        <div className="card esccard">
          {/* the count carries its basis (DON'T 5). ⚑ */}
          <div className="escwhat">
            {`${data.unserved.length} audience`
              + `${data.unserved.length === 1 ? '' : 's'} still owed a notice`}
          </div>
          {data.unserved.map((a) => (
            // THE SAME JOIN THE STORE REFUSES ON — `protect.py`'s CAS asks
            // whether any notice on THIS SLOT is in flight, and so does
            // this row. Per-slot, never per-card: a live notice on
            // audience 1 says nothing about audience 0, and the coarse
            // reading would put a false sentence on every other slot.
            <AudienceRow key={a.audience_idx} cardId={data.card_id} a={a}
                         live={data.in_flight.some(
                           (n) => n.audience_idx === a.audience_idx)}
                         seat={seat} onActed={onActed} />
          ))}
        </div>
      )}

      {data && data.in_flight.length > 0 && (
        <div className="card esccard">
          {/* ⚑ */}
          <div className="escwhat">
            {`${data.in_flight.length} notice`
              + `${data.in_flight.length === 1 ? '' : 's'} in flight`}
          </div>
          {data.in_flight.map((n) => (
            <NoticeRow
              key={n.notice_id}
              n={n}
              capHeld={capHolds.some((h) => h.notice_id === n.notice_id)}
              seat={seat}
              onActed={onActed}
            />
          ))}
        </div>
      )}

      {data && capHolds.length > 0 && (
        <div className="card esccard cap-hold-card">
          <div className="escwhat">
            {`${capHolds.length} notice`
              + `${capHolds.length === 1 ? '' : 's'} held by rolling-window send cap`}
          </div>
          {capHolds.map((h) => (
            <AggregateCapHoldItem key={h.notice_id} h={h} />
          ))}
        </div>
      )}

      {data && unreadableHolds.length > 0 && (
        <div className="card esccard">
          {/* DRAFT — not seated (Founder Ruling F5): count with basis */}
          <div className="escwhat">
            {`${unreadableHolds.length} unreadable audience hold`
              + `${unreadableHolds.length === 1 ? '' : 's'}`}
          </div>
          {unreadableHolds.map((u, idx) => (
            <UnreadableAudienceHoldRow
              key={`${u.notice_id}:${u.audience_idx}:${u.reason}:${idx}`}
              u={u}
            />
          ))}
        </div>
      )}

      {data && data.open_tasks.length > 0 && (
        <div className="card esccard">
          {/* ⚑ */}
          <div className="escwhat">
            {`${data.open_tasks.length} escalation`
              + `${data.open_tasks.length === 1 ? '' : 's'} unanswered`}
          </div>
          {data.open_tasks.map((t) => (
            <TaskRow key={t.task_id} t={t} seat={seat} onActed={onActed} />
          ))}
        </div>
      )}

      {data && data.correction_holds.length > 0 && (
        <div className="card esccard">
          {/* DRAFT — not seated (Founder Ruling F5): count with basis */}
          <div className="escwhat">
            {`${data.correction_holds.length} correction hold`
              + `${data.correction_holds.length === 1 ? '' : 's'}`}
          </div>
          {data.correction_holds.map((c, idx) => (
            <CorrectionHoldRow
              key={`${c.reason}:${c.correction_event_id || 'none'}:${c.notice_id || 'none'}:${idx}`}
              c={c}
            />
          ))}
        </div>
      )}

      {data && data.rest_holds.length > 0 && (
        <div className="card esccard">
          {/* DRAFT — not seated (Founder Ruling F5): count with basis */}
          <div className="escwhat">
            {`${data.rest_holds.length} rest hold`
              + `${data.rest_holds.length === 1 ? '' : 's'}`}
          </div>
          {data.rest_holds.map((r, idx) => (
            <RestHoldRow key={`${r.notice_id}:${r.reason}:${idx}`} r={r} />
          ))}
        </div>
      )}

      {data && rideBackHolds.length > 0 && (
        <div className="card esccard">
          {/* DRAFT — not seated (Founder Ruling F5): count with basis */}
          <div className="escwhat">
            {`${rideBackHolds.length} ride-back hold`
              + `${rideBackHolds.length === 1 ? '' : 's'}`}
          </div>
          {rideBackHolds.map((rb, idx) => (
            <RideBackHoldRow key={`${rb.ask_id}:${idx}`} rb={rb} />
          ))}
        </div>
      )}
    </section>
  )
}
