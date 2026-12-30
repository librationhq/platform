import { useCallback, useEffect, useRef, useState } from 'react'
import { useContext, useLayoutEffect } from 'react'

import { Entry } from './Entry'
import { sentence } from './lexicon'
import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, Drafts, useAct, useActed, useConsoleRead, useDraft, useInFlight,
  useRefusal,
} from './session'
import {
  hasWireRefusal, WireRefusedLabel, wireRefusalKey, WithheldWhyLabel,
  withheldCauseKey,
} from './WithheldWhy'

// THE CASE-ROOM — SCREEN 3, the notice/case READ half (DESIGN.md §5.6).
//
// PILOT ARC A · phase 2b. Every claim here arrives on the wire from
// `GET /api/console/cards/{id}/notices`; nothing is a fixture and nothing is
// guessed. This is the READ half plus the ONE act that belongs to a card —
// the hold-to-sign approval below. The grave acts are still owed here, and
// the FREEZE SWITCH is not owed here at all: it was built at R2 and it lives
// on the RAIL (`ConsoleShell.tsx`), because stopping every send on a campus
// is seat-scoped and a card's surface is the wrong place to keep it
// (§5.8, §11-A7 closed).
//
// **WHAT IT RENDERS, AND WHERE EACH THING COMES FROM:**
//
//  - **The triad** (§5.6): owner · the NAMED approver + their reason + when ·
//    expiry. The named human is always shown; a DRAFT that no one has signed
//    says exactly that rather than showing an anonymous gravity (DON'T 11).
//  - **The delivery ladder**, classed presumed-vs-confirmed by what the wire
//    PROVES. `confirmed_read` is the one rung that is a read (and the 0006
//    CHECK guarantees it only on first-party channels); `gateway_accepted` is
//    the ceiling and it is NOT a read — it renders as a presumed `Entry` with
//    all three signals (§5.6a, DON'T 4).
//  - **The fates that did not go** — a suppression the endpoint asked for
//    (◦, amber) and a failure (✕, INK, never alarm: a refusal that worked is
//    the system behaving, §7.3).
//  - **The withheld variant** (§5.6 L164): the operator sees the audience's
//    FATES, never its people — `notice_read.py` aggregates so no recipient
//    identity rides out (0015's whole reason), and this says so.
//  - **The confession linkage** where `correction_event_id` is set: this
//    notice corrects that sealed event, and reaches the same audience through
//    the same machinery (§5.7 L442).
//
// **WHAT IT DOES NOT RENDER, each because inventing it would put words in the
// record's mouth:** a DISPLAY NAME for `owner_ref`/`approver_ref` (they are
// registry refs — the same session wall §11-A14 records; the ref renders as
// the ref); the incident-evidence `confirmed` tier ("three agreeing reports",
// §5.6) — that is `spine.reports.verification_tier`, exposed only through the
// reduced-role queue view and outside this card-scoped read's grant, so this
// surface does not claim it and leaves it to the evidence read that already
// carries it (flagged, not decided).

/** The wire contract, mirroring `console/notice_read.py`'s models — typed so
 *  a field the read renames breaks this file rather than blanking the
 *  surface (the fixture-honesty rule `Ledger.tsx` states). */
export type DeliveryRung = {
  channel: string
  state: string
  count: number
  honesty: 'confirmed' | 'presumed' | 'did_not_go'
  /** True for `confirmed_read` and nothing else — the one claim that may not
   *  lie, computed and witnessed one layer down. */
  claims_read: boolean
  /** Issue 515: on a withheld rung, the recorded reason (`notify/withheld.py`);
   *  `null` elsewhere. Optional, and an absent one never earns his STOP
   *  sentence. */
  why?: string | null
  /** Issue 873: on a `queued` rung (or an ended notice's `endpoint_suppressed`
   *  rung, issue 483) that the wire refused (`notify/send.py::Unsendable.kind`),
   *  the refusal's kind; `null` elsewhere. Optional for legacy fixtures. */
  refused?: string | null
}
export type Approval = {
  approver_ref: string
  reason: string
  approved_at: string
}
export type Confession = {
  correction_event_id: string
  corrected_literal: string | null
  corrected_at: string | null
}
/** **WHAT THIS NOTICE ACTUALLY SAYS, AND WHERE THE READ GOT IT** (D-086
 *  piece 3). `source` is not decoration: `signed_artifact` means these are
 *  the bytes a named human signed and the wire will send
 *  (`notify/send.py::_drive_queued` reads the same field of the same
 *  artifact); `notice_columns` means nothing has been signed yet and the
 *  body was rendered from the notice's own frozen selection. `body` and
 *  `refusal` are exclusive — where there are no lawful words the read
 *  carries the raiser's own sentence rather than a blank. */
export type NoticeWords = {
  source: 'signed_artifact' | 'notice_columns'
  body: string | null
  refusal: string | null
  instruction: string | null
}
export type AggregateCapHold = {
  held: boolean
  held_at: string | null
  cap: number | null
  combined_count: number | null
  window_seconds: number | null
  queued_count: number
  reason: string
}
export type CardNotice = {
  notice_id: string
  state: string
  owner_ref: string
  urgency: string | null
  harm_correction: boolean
  expiry: string | null
  approval: Approval | null
  /** THE CONSEQUENCE, IN PEOPLE (§5.2) — the recipient_count of the snapshot
   *  the approval BINDS, read through `compose.NEWEST_SNAPSHOT`. `null` where
   *  this notice's lineage has no sealed assessment; the surface then says it
   *  cannot state the consequence and offers no signature. */
  recipient_count: number | null
  deliveries: DeliveryRung[]
  confession: Confession | null
  words: NoticeWords
  /** Issue 2369: server-computed approvability matching
   *  `POST /api/console/notices/{id}/approve`'s preconditions (`false` iff
   *  the console approve route refuses 409). Optional for legacy fixtures. */
  approvable?: boolean
  unapprovable_reason?: string | null
  /** Issue 2645: active Gate-6 rolling-window aggregate-cap hold read from
   *  `spine.outbox` (covering both `approved` pre-dispatch holds and
   *  quiet-hours `notice_active` thaw holds). Optional for legacy fixtures. */
  aggregate_cap_hold?: AggregateCapHold | null
  /** Issue 493 (DD-033): hex BLAKE2b-256 digest of the canonical rendering
   *  artifact served on an approvable draft and sent back on `/approve`. */
  rendering_hash?: string | null
  /** Issue 636: server-composed refusal sentence when the signed-in seat lacks
   *  approval authority for this notice (`unapprovable_reason ===
   *  'no_approval_authority'`). */
  approvable_detail?: string | null
}
export type CardNotices = { card_id: string; notices: CardNotice[] }

/** WHO IS AT THE SEAT — the server's own answer (`session/whoami`), passed
 *  down rather than re-fetched: the masthead already asked. */
export type Seat = { handle: string; display_name: string }

/** The local day, time and UTC offset of that moment. A notice lives for
 *  days, and when the clocks go back one hour comes twice. */
function clock(iso: string | null): string {
  if (!iso) return ''
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return ''
  const day = [d.getFullYear(), d.getMonth() + 1, d.getDate()]
    .map((part) => String(part).padStart(2, '0')).join('-')
  const time = d.toTimeString() // '16:14:41 GMT-0400 (...)'
  return `${day} ${time.slice(0, 5)} ${time.slice(12, 15)}:${time.slice(15, 17)}`
}

/** The kicker names the state and — when the state earns it — takes amber
 *  (§5.3/§5.4: attention is earned by state, never by decoration).
 *
 *  **BOTH WORDS GO THROUGH THE LEXICON (R8), AND THE STATE LEG NOW ALWAYS
 *  ANSWERS.** `pending_approval` is the one state he DREW — L295's `Awaiting
 *  signature · urgent · overrides quiet hours, recorded` and L339's `Urgent ·
 *  awaiting signature` — and the other eight he RATIFIED (`A35-RAT
 *  2026-08-14`), so every notice state this room can be handed reads as his
 *  sentence and none of the nine renders as the column's word.
 *
 *  **THE URGENCY LEG IS RAW BY RULING, ON THE WHOLE AXIS.** All four words
 *  answer `null`: `urgent` and `critical` are DELIBERATELY RAW in his own mono
 *  kicker, and `routine`/`elevated` he RULED raw — "the two you never drew
 *  match the two you did" — so neither is a key in the map at all. It asks
 *  anyway, through the same one gate as the state, because a second home is
 *  how the two-voices drift starts; an unknown key answers `null` and the wire
 *  word renders, which is the ruling. The ATTENTION test below stays on the
 *  raw wire word: the register is earned by the state, and a sentence must
 *  never be able to move it. */
function Kicker({ n }: { n: CardNotice }) {
  const capHeld = Boolean(
    n.aggregate_cap_hold
    && n.aggregate_cap_hold.held === true
    && typeof n.aggregate_cap_hold.reason === 'string'
    && n.aggregate_cap_hold.reason.length > 0,
  )
  const attn = n.harm_correction
    || n.urgency === 'urgent' || n.urgency === 'critical'
    || capHeld
  const parts = [sentence(`notice_state:${n.state}`) ?? n.state]
  if (n.urgency) parts.push(sentence(`urgency:${n.urgency}`) ?? n.urgency)
  if (n.harm_correction) parts.push('harm correction')
  return (
    <div className={`kicker notekick${attn ? ' attn' : ''}`}>
      {parts.join(' · ')}
    </div>
  )
}

/** §5.6's triad — the three locks, each from the wire.
 *
 *  **THE FIVE `.kv` LABELS WERE RULED AS ONE CLASS** (A44 row 9,
 *  `A44-RAT 2026-08-16`): five nouns, each the plainest word for its lock.
 *  None of them was in §11-A43's F2 docket — the docket under-enumerated and
 *  the A44 sitting's §0.4 measured the gap — so they carry his cite now, one
 *  marker per instance, under the one key the class was ruled by. */
function Triad({ n }: { n: CardNotice }) {
  return (
    <>
      <div className="kv">
        {/* A44 triad:owner · A44-RAT 2026-08-16 */}
        <span className="k">Owner</span>
        {/* a registry ref — the machine voice (§3.1) */}
        <span className="v mono">{n.owner_ref}</span>
      </div>
      {n.approval ? (
        <>
          <div className="kv">
            {/* A44 triad:approver · A44-RAT 2026-08-16 */}
            <span className="k">Approved by</span>
            {/* a HUMAN's act — Switzer, not mono, the same call `Ledger.tsx`
                makes for a human `actor_ref` (DON'T 11: the named human is on
                the record). */}
            <span className="v">{n.approval.approver_ref}</span>
          </div>
          <div className="kv">
            {/* A44 triad:reason · A44-RAT 2026-08-16 */}
            <span className="k">Reason</span>
            <span className="v">{n.approval.reason}</span>
          </div>
          <div className="kv">
            {/* A44 triad:approved · A44-RAT 2026-08-16 */}
            <span className="k">Approved</span>
            <span className="v mono">{clock(n.approval.approved_at)}</span>
          </div>
        </>
      ) : (
        // DON'T 11 — a draft names no human, and the surface SAYS so. Amber,
        // because it is a limit the machine is admitting (Voice 3).
        <div className="kv">
          {/* A44 triad:approver · A44-RAT 2026-08-16 */}
          <span className="k">Approved by</span>
          {/* A44 triad:unsigned · A44-RAT 2026-08-16 */}
          <span className="v warn">not yet — no human has signed this notice</span>
        </div>
      )}
      <div className="kv">
        {/* A44 triad:expiry · A44-RAT 2026-08-16 */}
        <span className="k">Expiry</span>
        {/* never "valid until None" — a notice may lawfully carry no expiry
            (the `expiry_in_flight` CHECK only binds it at `notice_active`).
            A44 triad:noexpiry · A44-RAT 2026-08-16 */}
        <span className={n.expiry ? 'v mono' : 'v'}>
          {n.expiry ? clock(n.expiry) : 'none recorded'}
        </span>
      </div>
    </>
  )
}

/** A channel in the human voice, or the wire's own word (R8). One helper for
 *  the two human-voice slots below, so a channel he never drew cannot be
 *  spelled one way in the ladder and another in the fates. */
export function chan(channel: string): string {
  return sentence(`channel:${channel}`) ?? channel
}

/** His STOP sentence is true only of a person who TEXTED STOP: a non-refused
 *  SMS rung the read serves as withheld `opted_out` (issue 515, issue 873).
 *  The channel is asked through `chan()`, the one home for its word. */
function saysStop(d: DeliveryRung): boolean {
  return !hasWireRefusal(d.refused)
    && d.state === 'endpoint_suppressed' && d.why === 'opted_out'
    && chan(d.channel) === chan('sms')
}

/** The fates, one row per (channel, state, cause, refusal), counts summed, in
 *  the order each first appears: genuine SMS STOP stays in its own bucket,
 *  every other withheld cause (issue 515) and every wire-refused kind (issue
 *  873) renders as its own row so distinct reasons never fold together. */
function foldFates(fates: DeliveryRung[]): DeliveryRung[] {
  const rows: DeliveryRung[] = []
  for (const d of fates) {
    const cause = withheldCauseKey(d.state, d.why, saysStop(d))
    const refusal = wireRefusalKey(d.refused)
    const same = rows.find((r) => chan(r.channel) === chan(d.channel)
      && r.state === d.state
      && withheldCauseKey(r.state, r.why, saysStop(r)) === cause
      && wireRefusalKey(r.refused) === refusal)
    if (same) same.count += d.count
    else rows.push({ ...d })
  }
  return rows
}

/** The delivery-honesty panel (§5.6 L399-403) — a required fixture of any
 *  surface that sends. */
function Delivery({ n }: { n: CardNotice }) {
  const rungs = n.deliveries.filter(
    (d) => d.honesty !== 'did_not_go' && !hasWireRefusal(d.refused),
  )
  const fates = foldFates(
    n.deliveries.filter(
      (d) => d.honesty === 'did_not_go' || hasWireRefusal(d.refused),
    ),
  )
  const capHold = n.aggregate_cap_hold
    && n.aggregate_cap_hold.held === true
    && typeof n.aggregate_cap_hold.reason === 'string'
    && n.aggregate_cap_hold.reason.length > 0
    ? n.aggregate_cap_hold
    : null
  return (
    <div className="deliverypanel">
      {/* **THE DRAWN WORD IS BACK** (A44 row 12, `A44-RAT 2026-08-16`). This
          read `Delivery` until the sitting; L399 draws `Delivery honesty` and
          §5.6 leans on that name TWICE — *"the delivery-honesty panel … a
          required fixture of any surface that sends"*, whose *"content is
          law, not copy"* (DESIGN.md L462), and once more as the schema's own
          `delivery_honesty_ceiling` CHECK (L469), which is a DB identifier
          rather than a third sentence. **Counted, not recited** (the
          re-door's bc8f690 P3-3, 2026-08-21): the register row that says
          "three times" is his and stands; this comment is the build's and is
          corrected. The build had kept the panel's law and dropped the
          half of the heading that says what the panel is FOR: not a list of
          sends, a statement of what the wire did and did not prove.
          A44 delivery:kicker · L399 · A44-RAT 2026-08-16 */}
      <div className="kicker">Delivery honesty</div>
      {capHold && (
        // Issue 2645: active Gate-6 rolling-window aggregate-cap hold, carried
        // in the server's own PII-free sentence (the `.terms b.warn` atom
        // already used for `n.words.refusal` below). Never alarm; attention
        // earned by state.
        <p className="terms cap-hold" role="status">
          <b className="warn">{capHold.reason}</b>
        </p>
      )}
      {n.deliveries.length === 0 && (
        // §7.1 — nothing dispatched is a calm sentence, not a zero-state card.
        // A44 delivery:none · A44-RAT 2026-08-16
        <p className="nodeliv">Nothing has been dispatched for this notice yet.</p>
      )}
      {rungs.map((d) => (
        <Entry
          key={`${d.channel}-${d.state}`}
          // THE VARIANT IS GATED ON `claims_read`, the wire-proven boolean —
          // NOT on a channel or a hopeful reading. A rung the wire did not
          // prove read can never reach the confirmed style. Sabotaging this
          // to always-confirmed is one of `CaseRoom.test.tsx`'s sabotages.
          variant={d.claims_read ? 'confirmed' : 'presumed'}
          // `.said` is the human voice, so the CHANNEL asks the lexicon: he
          // writes `SMS`, `email` and `voice` (L300/L393/L467) and never
          // `in_app` or `push`, which stay raw and stand on §11-A35. The join
          // `on` and the fates' marks below are the two words and two marks
          // doing structural work only — ruled as one row rather than left
          // out, because the census is complete or it is not a census.
          // A44 delivery:said · A44-RAT 2026-08-16
          said={`${d.count} on ${chan(d.channel)}`}
          // `.prov` IS the mono machine voice and his own drawing fills it
          // with machine words (L378: `confirmed · three agreeing reports ·
          // sealed e-99f2 ⛓`), so the STATE stays raw here by his rule, not
          // by omission. It cannot collide with the lexicon either: the one
          // delivery state he gave a sentence is a fate, filtered out below.
          //
          // **THE TWO RUNGS ARE ONE PAIR AND WERE RULED AS ONE** (A44 row 14):
          // §5.6a's whole law is the two halves together — what the wire
          // proved, and what it did NOT. Only the second half was in F2's
          // docket; the `confirmed` tier was measured into the sitting by the
          // A44 census.
          // A44 delivery:confirmed · A44-RAT 2026-08-16
          // A44 delivery:presumed · A44-RAT 2026-08-16
          tier={d.claims_read
            ? `${d.state} · a first-party receipt · the one rung that is a read`
            : `the wire proves ${d.state}, no more — never a read`}
        />
      ))}
      {fates.map((d) => {
        const wireRefused = hasWireRefusal(d.refused)
        const held = d.state === 'endpoint_suppressed' && !wireRefused
        const stop = saysStop(d)
        const cause = withheldCauseKey(d.state, d.why, stop)
        const refusal = wireRefusalKey(d.refused)
        // HIS SENTENCE FOR THE FATE, VIA THE LEXICON — L355 for the
        // suppression he drew, `A35-RAT 2026-08-14` for the failure he
        // ratified. Both words `_DID_NOT_GO` admits now speak in his voice.
        //
        // **THE ORPHAN DIED WITH THAT RATIFICATION.** This line carried a
        // build-authored tail — `did not reach the channel` — as the
        // fallback: a sentence living OUTSIDE the map, on the surface,
        // unmarked, the last one R8's sweep could not reach because a
        // fallback is not a map entry. Row 12 gave the slot his words, so the
        // tail is gone and the fallback is the raw wire term, which is what
        // `null` MEANS everywhere else on this console. Composing prose here
        // again would be growing the second home back.
        const said = wireRefused || (held && !stop)
          ? null
          : sentence(`delivery:${d.state}`)
        return (
          <div className={`fate ${held ? 'held' : 'gone'}`}
               key={`${chan(d.channel)}-${d.state}-${cause}-${refusal}`}>
            {/* DON'T 5 — never a bare mark: the reason travels with it. The
                MARK stays gated on the raw wire word: the register is the
                state's, and a sentence must never be able to move it.
                A44 delivery:fate · A44-RAT 2026-08-16 */}
            <b>{held ? '◦' : '✕'}</b>{' '}
            {`${d.count} ${chan(d.channel)} · `}
            {wireRefused && (
              <WireRefusedLabel refused={d.refused} state={d.state} why={d.why} channel={chan(d.channel)} />
            )}
            {!wireRefused && (held && !stop
              ? <WithheldWhyLabel why={d.why} channel={chan(d.channel)} />
              : (said ?? d.state))}
          </div>
        )
      })}
      {/* §5.6's WITHHELD variant, on the audience: the operator sees the
          fates, never the people.
          **THE NOUN IS RIGHT, AND THE REGISTER WAS THE THING BEHIND** (A44
          row 1, `A44-RAT 2026-08-16`). His drawn pair at L383-384 says
          *Reporter* — and it is drawn for the case-room's INCIDENT-EVIDENCE
          column, whose siblings are reports. This entry sits at the foot of
          the DELIVERY LADDER, whose rungs are `(channel, state) → count`, so
          what is withheld here is the people the notice was SENT TO. The
          build's sentence is provably true of its own read: `_DELIVERIES`
          (`console/notice_read.py`) selects no `recipient_ref`, no
          `endpoint`, no `page_token`, and GROUP BYs to a count. The drawn
          sentence would be factually WRONG in this slot — no reporter
          identity is anywhere near this panel. **What had quietly fallen
          behind was DESIGN.md §5.6's own component table**, which quoted the
          drawn pair as what renders; it is level again and carries both.
          **His reporter sentence is not missing — its slot is not built.**
          The evidence read (`spine.reports.verification_tier`) is outside
          this card-scoped grant, and the day it lands this panel carries TWO
          withholdings; whether L383 returns verbatim then is FLAGGED (F-A),
          not guessed. The dropped drawn clause *· the sealed record binds for
          everyone* stays OUT, by his ruling. */}
      <Entry
        variant="withheld"
        // A44 withheld:said · A44-RAT 2026-08-16
        said="Recipient identities are withheld from this seat"
        // A44 withheld:prov · A44-RAT 2026-08-16
        tier="you act on the audience, not the person"
      />
    </div>
  )
}

/** §5.6/§5.7's confession linkage — this notice corrects that event. */
function ConfessionLine({ c }: { c: Confession }) {
  return (
    <div className="confession">
      {/* A44 confession:lead · A44-RAT 2026-08-16 */}
      <b>corrects {c.correction_event_id}</b>{' '}
      {/* `.confession` is the human voice, so the CORRECTED WORD asks the
          lexicon like the ledger's own headline does — one answer for one
          literal, wherever it is read.
          The first tail's LAST SENTENCE is his, drawn at L410 verbatim; the
          second tail says the tie is real even when the body is unreadable,
          rather than hiding the linkage.
          A44 confession:sealed · L410 · A44-RAT 2026-08-16
          A44 confession:unreadable · A44-RAT 2026-08-16 */}
      {c.corrected_literal
        ? `— ${sentence(`event:${c.corrected_literal}`) ?? c.corrected_literal}`
          + `, sealed ${clock(c.corrected_at)}. `
          + 'The correction reaches the same audience through the same '
          + 'machinery.'
        : '— the corrected event is not readable from this seat. The tie is '
          + 'recorded; the body waits on the event.'}
    </div>
  )
}

/** THE SIGN-HOLD'S DURATION (§7.5, L500-503: *"ink ring fills over 900ms"*).
 *  It is the SAME number as `--dur-hold-sign` in `console-tokens.css`, and
 *  `test_console_design.py` holds the two equal — the ring's animation and the
 *  clock that actually commits must not drift, or the ceremony becomes theatre
 *  over a signature that lands earlier. **Reduced motion does not touch it:**
 *  the ring carries `data-safety-motion` (§11-A10) and this timer is plain JS.
 *  It is deliberation time, not decoration. */
export const HOLD_MS = 900

/** Short-click vs aborted-hold threshold (issue 961 / R2-F4): a pointer press
 *  released under 250ms opens the inline `.confirmstep` group; holding 250ms+
 *  and releasing early is treated as an aborted hold and suppresses the
 *  trailing synthetic click. */
const ABORTED_HOLD_CLICK_MS = 250
/** Bounded compatibility-click suppression window (ms), matching
 *  `--dur-hold-drain: 450ms` (tracked via `clockNow()` + rAF cleanup so zero
 *  extra `setTimeout` timers exist on this acting surface). */
const COMPAT_CLICK_MS = 450
/** Maximum pointer travel or target rect shift (px) tolerated for a stationary
 *  hold before cancelling safely. */
const SHIFT_TOLERANCE_PX = 4
/** Hit-test fuzz (px) when a browser retargets `pointerup` from a disabled
 *  trigger button onto an ancestor container at the same coordinates. */
const RETARGET_FUZZ_PX = 12

type BoxRect = { left: number; top: number; right: number; bottom: number }
type PointerPoint = { x: number; y: number }
type HeldPointerType = 'mouse' | 'pen' | 'touch'

function readPointerType(ev: { pointerType?: string }): HeldPointerType | null {
  if (ev.pointerType === 'mouse' || ev.pointerType === 'pen' || ev.pointerType === 'touch') {
    return ev.pointerType
  }
  return null
}

function isNonTouchPointerType(pt: HeldPointerType | null): boolean {
  return pt === 'mouse' || pt === 'pen'
}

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

function readPoint(ev: {
  clientX?: number
  clientY?: number
}): PointerPoint | null {
  if (typeof ev.clientX === 'number' && typeof ev.clientY === 'number'
      && Number.isFinite(ev.clientX) && Number.isFinite(ev.clientY)) {
    return { x: ev.clientX, y: ev.clientY }
  }
  return null
}

function pointMoved(a: PointerPoint | null, b: PointerPoint | null): boolean {
  if (!a || !b) return false
  return Math.hypot(b.x - a.x, b.y - a.y) > SHIFT_TOLERANCE_PX
}

type TouchLike = { identifier: number; clientX?: number; clientY?: number }

function findTouchById(
  list: ArrayLike<TouchLike> | null | undefined,
  id: number | null,
): TouchLike | null {
  if (!list || id === null) return null
  for (let i = 0; i < list.length; i += 1) {
    const item = list[i]
    if (item && item.identifier === id) return item
  }
  return null
}

function isSecondaryTouchEvent(
  ev: {
    touches?: ArrayLike<TouchLike> | null
    changedTouches?: ArrayLike<TouchLike> | null
  },
  primaryTouchId: number | null,
  primaryPointerId: number | null,
): boolean {
  const touches = ev.touches
  const changed = ev.changedTouches
  const hasTouches = Boolean(touches && touches.length > 0)
  const hasChanged = Boolean(changed && changed.length > 0)
  if (primaryTouchId !== null) {
    if (hasTouches && findTouchById(touches, primaryTouchId) !== null) return true
    if (hasChanged) return findTouchById(changed, primaryTouchId) === null
    return false
  }
  if (!hasTouches) {
    return false
  }
  if (primaryPointerId !== null && findTouchById(changed, primaryPointerId) !== null) {
    return false
  }
  return true
}

function hasOtherTouchOnControlOrStart(
  touches: ArrayLike<TouchLike> | null | undefined,
  excludeId: number,
  btn: HTMLButtonElement | null,
  startPt: PointerPoint | null,
): boolean {
  if (!touches || touches.length <= 1) return false
  const box = readBoxRect(btn)
  for (let i = 0; i < touches.length; i += 1) {
    const other = touches[i]
    if (!other || other.identifier === excludeId) continue
    const pt = readPoint(other)
    if (pt === null) return true
    if (startPt !== null && !pointMoved(startPt, pt)) return true
    if (isPointInNonEmptyBox(box, pt, 0)) return true
  }
  return false
}

function isPointInBox(box: BoxRect, pt: PointerPoint, fuzz = 0): boolean {
  if (pt.x < box.left - fuzz) return false
  if (pt.x > box.right + fuzz) return false
  if (pt.y < box.top - fuzz) return false
  if (pt.y > box.bottom + fuzz) return false
  return true
}

function isPointInNonEmptyBox(box: BoxRect | null, pt: PointerPoint | null, fuzz = 0): boolean {
  if (!box || !pt) return false
  if (box.right <= box.left || box.bottom <= box.top) return false
  return isPointInBox(box, pt, fuzz)
}

function isEventInElementBounds(
  el: HTMLElement,
  ev: { clientX?: number; clientY?: number },
  fuzz = 0,
): boolean {
  if (typeof el.getBoundingClientRect !== 'function') return true
  const rect = el.getBoundingClientRect()
  if (rect.width <= 0 || rect.height <= 0) return true
  const pt = readPoint(ev)
  if (!pt) return true
  return isPointInBox(rect, pt, fuzz)
}

function isTargetButtonOrDisabledAncestor(
  btn: HTMLButtonElement | null,
  target: EventTarget | null,
): boolean {
  if (!btn || !(target instanceof Node)) return false
  return btn.contains(target) || (btn.disabled && target.contains(btn))
}

function isPointerOnButton(
  btn: HTMLButtonElement | null,
  ev: { target: EventTarget | null; clientX?: number; clientY?: number },
): boolean {
  if (!btn || !(ev.target instanceof Node)) return false
  if (btn.contains(ev.target)) {
    return isEventInElementBounds(btn, ev, 0)
  }
  if (!btn.disabled || !ev.target.contains(btn)) return false
  if (typeof btn.getBoundingClientRect !== 'function') return false
  const rect = btn.getBoundingClientRect()
  if (rect.width <= 0 || rect.height <= 0) return false
  const pt = readPoint(ev)
  if (!pt) return false
  return isPointInBox(rect, pt, RETARGET_FUZZ_PX)
}

function isDocumentHidden(): boolean {
  return document.hidden || document.visibilityState === 'hidden'
}

function isSpaceKey(ev: { key: string; code?: string }): boolean {
  return ev.key === ' ' || ev.key === '\u00a0' || ev.code === 'Space' || ev.key === 'Spacebar'
}

function isEnterKey(ev: { key: string; code?: string }): boolean {
  return ev.key === 'Enter' || ev.code === 'NumpadEnter'
}

function isActKey(ev: { key: string; code?: string }): boolean {
  return isEnterKey(ev) || isSpaceKey(ev)
}

function isExplicitSecondaryPointer(ev: {
  isPrimary?: boolean
  isTrusted?: boolean
  nativeEvent?: { isTrusted?: boolean; isPrimary?: boolean }
}): boolean {
  if (ev.isPrimary !== false) return false
  const trusted = ev.isTrusted === true || ev.nativeEvent?.isTrusted === true
  if (trusted) return true
  const raw = ev.nativeEvent || ev
  return Object.prototype.hasOwnProperty.call(raw, 'isPrimary')
}

function isSecondaryPointer(ev: {
  isPrimary?: boolean
  isTrusted?: boolean
  pointerType?: string
  nativeEvent?: { isTrusted?: boolean; isPrimary?: boolean }
}): boolean {
  if (ev.isPrimary !== false) return false
  if (isExplicitSecondaryPointer(ev)) return true
  return Boolean(ev.pointerType)
}

/** Deterministic fingerprint of the reviewed notice target (`CardNotice`),
 *  used in `draftKey` so any in-place refresh that changes words, audience,
 *  expiry, state, urgency, digest, or approvability disarms `.confirmstep`
 *  and aborts any active hold before unreviewed bytes can be posted
 *  (DD-033 / issue 493 x issue 961). */
function noticeTargetKey(n: CardNotice): string {
  return JSON.stringify([
    n.notice_id,
    n.state,
    n.owner_ref,
    n.urgency,
    n.harm_correction,
    n.expiry,
    n.recipient_count,
    n.rendering_hash,
    n.words
      ? [n.words.source, n.words.body, n.words.instruction, n.words.refusal]
      : null,
    n.confession
      ? [
        n.confession.correction_event_id,
        n.confession.corrected_literal,
        n.confession.corrected_at,
      ]
      : null,
    n.approvable,
    n.unapprovable_reason,
    n.approvable_detail,
  ])
}

/** Shared hold + issue 961 ("Two separate presses") ceremony component for
 *  `SignPanel` and `RefusePanel`. Carries explicit sign and refuse
 *  `setTimeout(..., HOLD_MS)` clocks (`test_console_design.py` floor = 2)
 *  directly inside the component so every safety invariant (R2-F2..F5,
 *  PROBE-6/SK-4, synchronous single-flight lock, `seatEpoch` isolation across
 *  direct & ABA seat switches) holds identically on both panels. */
function ActCeremony({
  kind,
  seat,
  ready,
  sending,
  seatEpoch,
  draftKey,
  weightId,
  stepId,
  confirmId,
  onCommit,
  children,
}: {
  kind: 'sign' | 'refuse'
  seat: Seat
  ready: boolean
  sending: boolean
  seatEpoch: number
  draftKey: string
  weightId: string
  stepId: string
  confirmId: string
  onCommit: () => Promise<boolean>
  children: React.ReactNode
}) {
  const [holding, setHolding] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [localSending, setLocalSending] = useState(false)
  const busy = sending || localSending
  const isSign = kind === 'sign'
  const isRefuse = kind === 'refuse'

  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const controlRef = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const mountedRef = useRef(true)
  const holdActiveRef = useRef(false)
  const holdSourceRef = useRef<'pointer' | 'key' | null>(null)
  const activePointerIdRef = useRef<number | null>(null)
  const activePointerTypeRef = useRef<HeldPointerType | null>(null)
  const activeTouchIdRef = useRef<number | null>(null)
  const pendingTouchIdRef = useRef<number | null>(null)
  const pendingTouchAtRef = useRef(0)
  const pendingTouchPointRef = useRef<PointerPoint | null>(null)
  const holdStartedAtRef = useRef(0)
  const holdDraftKeyRef = useRef<string | null>(null)
  const startRectRef = useRef<BoxRect | null>(null)
  const startPointRef = useRef<PointerPoint | null>(null)
  const detachHoldGuardsRef = useRef<(() => void) | null>(null)

  const pointerReleasePendingRef = useRef(false)
  const detachPointerReleaseRef = useRef<(() => void) | null>(null)
  const watchedPointerIdRef = useRef<number | null>(null)
  const watchedPointerTypeRef = useRef<HeldPointerType | null>(null)
  const watchedTouchIdRef = useRef<number | null>(null)
  const watchedStartRectRef = useRef<BoxRect | null>(null)
  const suppressNextClickRef = useRef(false)
  const suppressClickUntilRef = useRef(0)
  const detachTransientClickRef = useRef<(() => void) | null>(null)

  const confirmingRef = useRef(false)
  const openedDraftKeyRef = useRef<string | null>(null)
  const staleConfirmRef = useRef(false)
  const stepPointerDownRef = useRef(false)
  const stepPointerIdRef = useRef<number | null>(null)
  const stepPointerTypeRef = useRef<HeldPointerType | null>(null)
  const stepPointerSeqRef = useRef(0)
  const confirmSpaceDownRef = useRef(false)
  const returnFocusRef = useRef(false)
  const inFlightRef = useRef(false)
  const flightIdRef = useRef(0)

  const readyRef = useRef(ready)
  readyRef.current = ready
  const busyRef = useRef(busy)
  busyRef.current = busy
  const seatEpochRef = useRef(seatEpoch)
  seatEpochRef.current = seatEpoch
  const draftKeyRef = useRef(draftKey)
  draftKeyRef.current = draftKey
  const onCommitRef = useRef(onCommit)
  onCommitRef.current = onCommit

  const clearTransientClickSuppression = useCallback(() => {
    detachTransientClickRef.current?.()
    detachTransientClickRef.current = null
    suppressNextClickRef.current = false
    suppressClickUntilRef.current = 0
  }, [])

  const armTransientClickSuppression = useCallback((compatWindowMs?: number) => {
    clearTransientClickSuppression()
    suppressNextClickRef.current = true
    let active = true
    let rafId: number | null = null
    const expire = () => {
      if (!active) return
      active = false
      clearTransientClickSuppression()
    }
    const onVisibility = () => {
      if (isDocumentHidden()) expire()
    }
    const onWindowBlur = (ev: Event) => {
      if (ev.target instanceof Node) return
      expire()
    }
    window.addEventListener('pagehide', expire, false)
    window.addEventListener('popstate', expire, false)
    window.addEventListener('blur', onWindowBlur, false)
    window.addEventListener('contextmenu', expire, true)
    document.addEventListener('visibilitychange', onVisibility, false)
    if (typeof compatWindowMs === 'number' && compatWindowMs > 0) {
      const deadline = clockNow() + compatWindowMs
      suppressClickUntilRef.current = deadline
      if (typeof requestAnimationFrame === 'function') {
        const step = () => {
          if (!active) return
          if (clockNow() >= deadline) {
            rafId = null
            expire()
            return
          }
          rafId = requestAnimationFrame(step)
        }
        rafId = requestAnimationFrame(step)
      }
    } else if (typeof requestAnimationFrame === 'function') {
      rafId = requestAnimationFrame(() => {
        rafId = null
        expire()
      })
    } else {
      queueMicrotask(expire)
    }
    detachTransientClickRef.current = () => {
      active = false
      window.removeEventListener('pagehide', expire, false)
      window.removeEventListener('popstate', expire, false)
      window.removeEventListener('blur', onWindowBlur, false)
      window.removeEventListener('contextmenu', expire, true)
      document.removeEventListener('visibilitychange', onVisibility, false)
      if (rafId !== null && typeof cancelAnimationFrame === 'function') {
        cancelAnimationFrame(rafId)
        rafId = null
      }
    }
  }, [clearTransientClickSuppression])

  const clearPointerWatchers = useCallback(() => {
    detachPointerReleaseRef.current?.()
    detachPointerReleaseRef.current = null
    pointerReleasePendingRef.current = false
    watchedPointerIdRef.current = null
    watchedPointerTypeRef.current = null
    watchedTouchIdRef.current = null
    watchedStartRectRef.current = null
  }, [])

  const clearPendingTouch = useCallback(() => {
    pendingTouchIdRef.current = null
    pendingTouchAtRef.current = 0
    pendingTouchPointRef.current = null
  }, [])

  const stopHold = useCallback(() => {
    if (timerRef.current !== null) clearTimeout(timerRef.current)
    timerRef.current = null
    detachHoldGuardsRef.current?.()
    detachHoldGuardsRef.current = null
    holdActiveRef.current = false
    holdSourceRef.current = null
    activePointerIdRef.current = null
    activePointerTypeRef.current = null
    activeTouchIdRef.current = null
    clearPendingTouch()
    holdStartedAtRef.current = 0
    holdDraftKeyRef.current = null
    startRectRef.current = null
    startPointRef.current = null
    setHolding(false)
  }, [clearPendingTouch])

  const closeStep = useCallback((dismissed: boolean) => {
    confirmingRef.current = false
    openedDraftKeyRef.current = null
    staleConfirmRef.current = false
    stepPointerDownRef.current = false
    stepPointerIdRef.current = null
    stepPointerTypeRef.current = null
    stepPointerSeqRef.current += 1
    confirmSpaceDownRef.current = false
    clearTransientClickSuppression()
    setConfirming(false)
    if (dismissed) {
      if (controlRef.current && !controlRef.current.disabled) {
        returnFocusRef.current = false
        controlRef.current.focus()
      } else {
        returnFocusRef.current = true
      }
    } else {
      returnFocusRef.current = false
    }
  }, [clearTransientClickSuppression])

  // Single shared pointer-release watcher for BOTH post-commit and aborted
  // pointer holds (PR 3834 R3-F1 structural cure): lifting directly on the
  // trigger (or inside its captured pre-shift `startRect`) while disabled/busy
  // or on touch ALWAYS arms COMPAT_CLICK_MS so a fast server refusal, layout
  // shift, or seat re-arm never lets a trailing compatibility click pop
  // `.confirmstep` unasked, while off-button / non-Node / cancel / blur /
  // pagehide / popstate / contextmenu releases clear suppression cleanly.
  const watchPointerRelease = useCallback((
    pointerId: number | null,
    touchId: number | null = null,
    pointerType: HeldPointerType | null = null,
    startRect: BoxRect | null = null,
  ) => {
    clearPointerWatchers()
    clearTransientClickSuppression()
    pointerReleasePendingRef.current = true
    watchedPointerIdRef.current = pointerId
    watchedTouchIdRef.current = touchId
    watchedPointerTypeRef.current = pointerType
    watchedStartRectRef.current = startRect
    const matches = (ev: PointerEvent) => {
      if (isExplicitSecondaryPointer(ev)) return false
      const evType = readPointerType(ev)
      if (pointerType !== null && evType !== null && evType !== pointerType) {
        return false
      }
      return (
        pointerId === null
        || typeof ev.pointerId !== 'number'
        || ev.pointerId === pointerId
      )
    }
    const onPointerUp = (ev: PointerEvent) => {
      if (!matches(ev)) return
      const savedStartRect = watchedStartRectRef.current
      const savedPointerType = watchedPointerTypeRef.current
      clearPointerWatchers()
      const btn = controlRef.current
      const pt = readPoint(ev)
      const onControl = btn !== null && (
        isPointerOnButton(btn, ev)
        || (
          isTargetButtonOrDisabledAncestor(btn, ev.target)
          && isPointInNonEmptyBox(savedStartRect, pt, btn.disabled ? RETARGET_FUZZ_PX : 0)
        )
      )
      if (!onControl) {
        clearTransientClickSuppression()
        return
      }
      const compat =
        btn.disabled
        || busyRef.current
        || inFlightRef.current
        || ev.pointerType === 'touch'
        || savedPointerType === 'touch'
      armTransientClickSuppression(compat ? COMPAT_CLICK_MS : undefined)
    }
    const onPointerCancel = (ev: PointerEvent) => {
      if (!matches(ev)) return
      clearPointerWatchers()
      clearTransientClickSuppression()
    }
    const onHide = () => {
      clearPointerWatchers()
      clearTransientClickSuppression()
    }
    const onTouchEnd = (ev: TouchEvent) => {
      if (isNonTouchPointerType(pointerType)) return
      if (isSecondaryTouchEvent(ev, touchId, pointerId)) return
      const savedStartRect = watchedStartRectRef.current
      clearPointerWatchers()
      const btn = controlRef.current
      const endedTouch =
        findTouchById(ev.changedTouches, touchId)
        || findTouchById(ev.changedTouches, pointerId)
        || (ev.changedTouches && ev.changedTouches.length > 0 ? ev.changedTouches[0] : null)
      const pt = endedTouch ? readPoint(endedTouch) : null
      const onControl =
        btn !== null
        && isTargetButtonOrDisabledAncestor(btn, ev.target)
        && (
          (endedTouch
            ? isEventInElementBounds(btn, endedTouch, btn.disabled ? RETARGET_FUZZ_PX : 0)
            : true)
          || isPointInNonEmptyBox(savedStartRect, pt, btn.disabled ? RETARGET_FUZZ_PX : 0)
        )
      if (!onControl) {
        clearTransientClickSuppression()
        return
      }
      armTransientClickSuppression(COMPAT_CLICK_MS)
    }
    const onTouchCancel = (ev: TouchEvent) => {
      if (isNonTouchPointerType(pointerType)) return
      if (isSecondaryTouchEvent(ev, touchId, pointerId)) return
      onHide()
    }
    const onVisibility = () => {
      if (isDocumentHidden()) onHide()
    }
    const onWindowBlur = (ev: Event) => {
      if (ev.target instanceof Node) return
      onHide()
    }
    window.addEventListener('pointerup', onPointerUp, true)
    window.addEventListener('pointercancel', onPointerCancel, true)
    window.addEventListener('touchend', onTouchEnd, true)
    window.addEventListener('touchcancel', onTouchCancel, true)
    window.addEventListener('contextmenu', onHide, true)
    window.addEventListener('pagehide', onHide, false)
    window.addEventListener('popstate', onHide, false)
    window.addEventListener('blur', onWindowBlur, false)
    document.addEventListener('visibilitychange', onVisibility, false)
    detachPointerReleaseRef.current = () => {
      window.removeEventListener('pointerup', onPointerUp, true)
      window.removeEventListener('pointercancel', onPointerCancel, true)
      window.removeEventListener('touchend', onTouchEnd, true)
      window.removeEventListener('touchcancel', onTouchCancel, true)
      window.removeEventListener('contextmenu', onHide, true)
      window.removeEventListener('pagehide', onHide, false)
      window.removeEventListener('popstate', onHide, false)
      window.removeEventListener('blur', onWindowBlur, false)
      document.removeEventListener('visibilitychange', onVisibility, false)
    }
  }, [
    clearPointerWatchers, clearTransientClickSuppression,
    armTransientClickSuppression,
  ])

  const abortActiveHold = useCallback((suppressPointerClick: boolean) => {
    if (!holdActiveRef.current) return
    const wasPointer = holdSourceRef.current === 'pointer'
    const pid = activePointerIdRef.current
    const tid = activeTouchIdRef.current
    const ptype = activePointerTypeRef.current
    const startRect = startRectRef.current
    stopHold()
    if (wasPointer && suppressPointerClick) {
      watchPointerRelease(pid, tid, ptype, startRect)
    }
  }, [stopHold, watchPointerRelease])

  const attachHoldGuards = useCallback(() => {
    detachHoldGuardsRef.current?.()
    detachHoldGuardsRef.current = null
    const abort = () => { abortActiveHold(true) }
    const checkShift = () => {
      if (!holdActiveRef.current) return
      if (rectShifted(startRectRef.current, readBoxRect(controlRef.current))) {
        abortActiveHold(true)
      }
    }
    const onPopState = () => {
      abortActiveHold(true)
      if (confirmingRef.current && !inFlightRef.current) {
        closeStep(false)
      }
    }
    const onPageHide = () => {
      stopHold()
      clearPointerWatchers()
      clearTransientClickSuppression()
      if (confirmingRef.current && !inFlightRef.current) {
        closeStep(false)
      }
    }
    const onVisibility = () => {
      if (isDocumentHidden()) onPageHide()
    }
    const matchesActivePointer = (ev: PointerEvent): boolean => {
      if (!holdActiveRef.current || holdSourceRef.current !== 'pointer') return false
      if (isExplicitSecondaryPointer(ev)) return false
      const evType = readPointerType(ev)
      if (activePointerTypeRef.current !== null && evType !== null && evType !== activePointerTypeRef.current) {
        return false
      }
      if (activePointerIdRef.current === null) return true
      return typeof ev.pointerId !== 'number' || ev.pointerId === activePointerIdRef.current
    }
    const onWindowPointerUp = (ev: PointerEvent) => {
      if (!matchesActivePointer(ev)) return
      const elapsed = clockNow() - holdStartedAtRef.current
      const startRect = startRectRef.current
      const currentRect = readBoxRect(controlRef.current)
      const pt = readPoint(ev)
      const layoutShifted = rectShifted(startRect, currentRect)
      const shifted = pointMoved(startPointRef.current, pt) || layoutShifted
      const wasTouch = ev.pointerType === 'touch' || activePointerTypeRef.current === 'touch'
      const btn = controlRef.current
      const onControl =
        isPointerOnButton(btn, ev)
        || (
          layoutShifted
          && btn !== null
          && isTargetButtonOrDisabledAncestor(btn, ev.target)
          && isPointInNonEmptyBox(startRect, pt, btn.disabled ? RETARGET_FUZZ_PX : 0)
        )
      stopHold()
      if (onControl && (shifted || elapsed >= ABORTED_HOLD_CLICK_MS)) {
        const compat =
          wasTouch
          || (btn !== null && btn.disabled)
          || busyRef.current
          || inFlightRef.current
        armTransientClickSuppression(compat ? COMPAT_CLICK_MS : undefined)
      }
    }
    const onWindowPointerCancel = (ev: PointerEvent) => {
      if (!matchesActivePointer(ev)) return
      stopHold()
      clearPointerWatchers()
      clearTransientClickSuppression()
    }
    const onWindowTouchCancel = (ev: TouchEvent) => {
      if (!holdActiveRef.current || holdSourceRef.current !== 'pointer') return
      if (isNonTouchPointerType(activePointerTypeRef.current)) return
      if (isSecondaryTouchEvent(ev, activeTouchIdRef.current, activePointerIdRef.current)) {
        return
      }
      stopHold()
      clearPointerWatchers()
      clearTransientClickSuppression()
    }
    const onWindowContextMenu = (ev: Event) => {
      if (!holdActiveRef.current) return
      const btn = controlRef.current
      const onControl = btn !== null && ev.target instanceof Node && btn.contains(ev.target)
      if (onControl) {
        abortActiveHold(true)
      } else {
        stopHold()
        clearPointerWatchers()
        clearTransientClickSuppression()
      }
    }
    const onWindowKeyUp = (ev: KeyboardEvent) => {
      if (isSpaceKey(ev) && holdActiveRef.current && holdSourceRef.current === 'key') {
        stopHold()
      }
    }
    const onWindowBlur = (ev: Event) => {
      if (ev.target instanceof Node) return
      stopHold()
      clearPointerWatchers()
      clearTransientClickSuppression()
    }
    window.addEventListener('pointerup', onWindowPointerUp, true)
    window.addEventListener('pointercancel', onWindowPointerCancel, true)
    window.addEventListener('touchcancel', onWindowTouchCancel, true)
    window.addEventListener('contextmenu', onWindowContextMenu, true)
    window.addEventListener('keyup', onWindowKeyUp, true)
    window.addEventListener('blur', onWindowBlur)
    window.addEventListener('scroll', abort, { capture: true, passive: true })
    window.addEventListener('resize', abort, { passive: true })
    window.addEventListener('popstate', onPopState)
    window.addEventListener('pagehide', onPageHide)
    document.addEventListener('visibilitychange', onVisibility)
    const vv = window.visualViewport
    if (vv) {
      vv.addEventListener('resize', abort, { passive: true })
      vv.addEventListener('scroll', abort, { passive: true })
    }
    let ro: ResizeObserver | null = null
    if (typeof ResizeObserver === 'function' && controlRef.current) {
      ro = new ResizeObserver(checkShift)
      ro.observe(controlRef.current)
    }
    detachHoldGuardsRef.current = () => {
      window.removeEventListener('pointerup', onWindowPointerUp, true)
      window.removeEventListener('pointercancel', onWindowPointerCancel, true)
      window.removeEventListener('touchcancel', onWindowTouchCancel, true)
      window.removeEventListener('contextmenu', onWindowContextMenu, true)
      window.removeEventListener('keyup', onWindowKeyUp, true)
      window.removeEventListener('blur', onWindowBlur)
      window.removeEventListener('scroll', abort, { capture: true })
      window.removeEventListener('resize', abort)
      window.removeEventListener('popstate', onPopState)
      window.removeEventListener('pagehide', onPageHide)
      document.removeEventListener('visibilitychange', onVisibility)
      if (vv) {
        vv.removeEventListener('resize', abort)
        vv.removeEventListener('scroll', abort)
      }
      ro?.disconnect()
    }
  }, [
    abortActiveHold, stopHold, clearPointerWatchers, clearTransientClickSuppression,
    armTransientClickSuppression, closeStep,
  ])

  const executeAct = useCallback(async (): Promise<boolean> => {
    if (inFlightRef.current || busyRef.current || !readyRef.current) return false
    inFlightRef.current = true
    const myFlightId = ++flightIdRef.current
    setLocalSending(true)
    try {
      return (await onCommitRef.current()) === true
    } catch {
      return false
    } finally {
      if (flightIdRef.current === myFlightId) {
        inFlightRef.current = false
        if (mountedRef.current) setLocalSending(false)
      }
    }
  }, [])

  const startHold = useCallback(
    (
      source: 'pointer' | 'key',
      pointerId: number | null,
      pointerType: HeldPointerType | null,
      pt: PointerPoint | null,
    ) => {
      if (isDocumentHidden() || !readyRef.current || busyRef.current || inFlightRef.current || holdActiveRef.current) {
        return
      }
      if (confirmingRef.current) closeStep(false)
      if (source === 'pointer') {
        clearPointerWatchers()
        clearTransientClickSuppression()
      }
      holdActiveRef.current = true
      holdSourceRef.current = source
      activePointerIdRef.current = pointerId
      activePointerTypeRef.current = source === 'pointer' ? pointerType : null
      const now = clockNow()
      if (source === 'pointer' && !isNonTouchPointerType(pointerType)) {
        const pendingFresh =
          pendingTouchIdRef.current !== null
          && now - pendingTouchAtRef.current <= 32
          && !(pt && pendingTouchPointRef.current && pointMoved(pendingTouchPointRef.current, pt))
        activeTouchIdRef.current = pendingFresh ? pendingTouchIdRef.current : null
      } else {
        activeTouchIdRef.current = null
      }
      clearPendingTouch()
      holdStartedAtRef.current = now
      const startedDraftKey = draftKeyRef.current
      holdDraftKeyRef.current = startedDraftKey
      startRectRef.current = readBoxRect(controlRef.current)
      startPointRef.current = pt
      setHolding(true)
      attachHoldGuards()
      const startedEpoch = seatEpochRef.current
      const completeHold = () => {
        const src = holdSourceRef.current
        const pid = activePointerIdRef.current
        const tid = activeTouchIdRef.current
        const ptype = activePointerTypeRef.current
        const startRect = startRectRef.current
        if (holdDraftKeyRef.current !== draftKeyRef.current
            || startedDraftKey !== draftKeyRef.current) {
          abortActiveHold(true)
          return
        }
        if (isDocumentHidden()) {
          stopHold()
          clearPointerWatchers()
          clearTransientClickSuppression()
          return
        }
        if (seatEpochRef.current !== startedEpoch
            || !readyRef.current || busyRef.current || inFlightRef.current || confirmingRef.current) {
          abortActiveHold(true)
          return
        }
        if (rectShifted(startRect, readBoxRect(controlRef.current))) {
          abortActiveHold(true)
          return
        }
        stopHold()
        if (src === 'pointer') watchPointerRelease(pid, tid, ptype, startRect)
        void executeAct()
      }
      if (timerRef.current !== null) clearTimeout(timerRef.current)
      // Two explicit `HOLD_MS` hold clocks (sign and refuse) preserve the
      // `test_console_design.py` CaseRoom floor (= 2) while sharing one
      // audited ceremony component.
      if (kind === 'sign') {
        timerRef.current = setTimeout(completeHold, HOLD_MS)
      } else {
        timerRef.current = setTimeout(completeHold, HOLD_MS)
      }
    },
    [
      kind, closeStep, clearPointerWatchers, clearTransientClickSuppression,
      clearPendingTouch, attachHoldGuards, stopHold, abortActiveHold,
      watchPointerRelease, executeAct,
    ],
  )

  const openStep = useCallback(() => {
    if (isDocumentHidden() || !readyRef.current || busyRef.current || inFlightRef.current) {
      return
    }
    if (holdActiveRef.current) {
      abortActiveHold(true)
    }
    if (confirmingRef.current) return
    confirmingRef.current = true
    openedDraftKeyRef.current = draftKeyRef.current
    staleConfirmRef.current = false
    stepPointerDownRef.current = false
    stepPointerIdRef.current = null
    stepPointerTypeRef.current = null
    stepPointerSeqRef.current += 1
    confirmSpaceDownRef.current = false
    setConfirming(true)
  }, [abortActiveHold])

  const dismissStep = useCallback((restoreFocus: boolean) => {
    if (inFlightRef.current) return
    if (!confirmingRef.current) return
    closeStep(restoreFocus)
  }, [closeStep])

  const confirmAct = useCallback(async () => {
    if (isDocumentHidden()) {
      if (confirmingRef.current && !inFlightRef.current) {
        closeStep(false)
      }
      return
    }
    if (inFlightRef.current) return
    if (busyRef.current) {
      if (confirmingRef.current) closeStep(false)
      return
    }
    if (!readyRef.current) return
    if (!confirmingRef.current
        || openedDraftKeyRef.current === null
        || openedDraftKeyRef.current !== draftKeyRef.current) {
      if (confirmingRef.current) closeStep(false)
      return
    }
    confirmSpaceDownRef.current = false
    const startFlightId = flightIdRef.current
    const accepted = await executeAct()
    if (!mountedRef.current || flightIdRef.current !== startFlightId + 1) return
    if (accepted) {
      if (confirmingRef.current) closeStep(false)
      else returnFocusRef.current = false
    } else if (confirmingRef.current) {
      const at = document.activeElement
      const stillHere = !at || at === document.body
        || (at instanceof Node && stepRef.current?.contains(at) === true)
      closeStep(stillHere)
    }
  }, [executeAct, closeStep])

  const matchesPointer = useCallback((ev: {
    pointerId?: number
    pointerType?: string
    isPrimary?: boolean
    isTrusted?: boolean
    nativeEvent?: { isTrusted?: boolean; isPrimary?: boolean }
  }): boolean => {
    if (!holdActiveRef.current || holdSourceRef.current !== 'pointer') return false
    if (isExplicitSecondaryPointer(ev)) return false
    const evType = readPointerType(ev)
    if (activePointerTypeRef.current !== null && evType !== null && evType !== activePointerTypeRef.current) {
      return false
    }
    if (activePointerIdRef.current === null) return true
    return ev.pointerId === activePointerIdRef.current
  }, [])

  // Unmount cleanup & pending-touch lifecycle guards
  useEffect(() => {
    mountedRef.current = true
    const onWindowBlur = (ev: Event) => {
      if (ev.target instanceof Node) return
      clearPendingTouch()
    }
    const onPageHide = () => {
      clearPendingTouch()
    }
    const onVisibility = () => {
      if (isDocumentHidden()) clearPendingTouch()
    }
    const onPendingTouchEnd = (ev: TouchEvent) => {
      if (
        !holdActiveRef.current
        && pendingTouchIdRef.current !== null
        && !isSecondaryTouchEvent(ev, pendingTouchIdRef.current, null)
      ) {
        clearPendingTouch()
      }
    }
    window.addEventListener('blur', onWindowBlur)
    window.addEventListener('pagehide', onPageHide)
    window.addEventListener('popstate', onPageHide)
    window.addEventListener('touchend', onPendingTouchEnd, true)
    window.addEventListener('touchcancel', onPendingTouchEnd, true)
    document.addEventListener('visibilitychange', onVisibility)
    return () => {
      mountedRef.current = false
      window.removeEventListener('blur', onWindowBlur)
      window.removeEventListener('pagehide', onPageHide)
      window.removeEventListener('popstate', onPageHide)
      window.removeEventListener('touchend', onPendingTouchEnd, true)
      window.removeEventListener('touchcancel', onPendingTouchEnd, true)
      document.removeEventListener('visibilitychange', onVisibility)
      stepPointerDownRef.current = false
      stepPointerIdRef.current = null
      stepPointerSeqRef.current += 1
      stopHold()
      clearPointerWatchers()
      clearTransientClickSuppression()
    }
  }, [clearPendingTouch, stopHold, clearPointerWatchers, clearTransientClickSuppression])

  // Confirmstep window guards (popstate, pagehide, hidden tab, window blur,
  // pointer release/cancel, touchcancel, contextmenu, outside pointer/focus,
  // Escape)
  useEffect(() => {
    if (!confirming) return
    let active = true
    const onPopState = () => {
      if (confirmingRef.current && !inFlightRef.current) {
        closeStep(false)
      }
    }
    const onPageHide = () => {
      clearPointerWatchers()
      clearTransientClickSuppression()
      if (confirmingRef.current && !inFlightRef.current) {
        closeStep(false)
      }
    }
    const onVisibility = () => {
      if (isDocumentHidden()) onPageHide()
    }
    const matchesStepPointer = (ev: Event): boolean => {
      if (ev.type === 'mouseup') return true
      const pe = ev as PointerEvent
      if (isExplicitSecondaryPointer(pe)) return false
      if (stepPointerIdRef.current !== null && typeof pe.pointerId === 'number') {
        return pe.pointerId === stepPointerIdRef.current
      }
      return true
    }
    const onPointerEnd = (ev: Event) => {
      if (!stepPointerDownRef.current) return
      if (!matchesStepPointer(ev)) return
      const stepEl = stepRef.current
      const inside = stepEl !== null
        && ev.target instanceof Node
        && stepEl.contains(ev.target)
        && isEventInElementBounds(stepEl, ev as { clientX?: number; clientY?: number }, 0)
      if (!inside) {
        stepPointerDownRef.current = false
        stepPointerIdRef.current = null
        stepPointerSeqRef.current += 1
        if (confirmingRef.current && !inFlightRef.current) {
          closeStep(false)
        }
        return
      }
      const seq = stepPointerSeqRef.current
      queueMicrotask(() => {
        if (
          !active
          || !mountedRef.current
          || !stepPointerDownRef.current
          || stepPointerSeqRef.current !== seq
        ) {
          return
        }
        stepPointerDownRef.current = false
        stepPointerIdRef.current = null
        if (confirmingRef.current && !inFlightRef.current) {
          const at = document.activeElement
          if (!at || at === document.body) {
            stepRef.current?.focus()
          }
        }
      })
    }
    const onPointerCancel = (ev: PointerEvent) => {
      if (!stepPointerDownRef.current) return
      if (!matchesStepPointer(ev)) return
      stepPointerDownRef.current = false
      stepPointerIdRef.current = null
      stepPointerSeqRef.current += 1
      if (confirmingRef.current && !inFlightRef.current) {
        closeStep(false)
      }
    }
    const onTouchCancel = (ev: Event) => {
      const stepEl = stepRef.current
      const inside = stepEl !== null
        && ev.target instanceof Node
        && stepEl.contains(ev.target)
      if (!stepPointerDownRef.current && !inside) return
      if (stepPointerDownRef.current && isNonTouchPointerType(stepPointerTypeRef.current) && !inside) {
        return
      }
      stepPointerDownRef.current = false
      stepPointerIdRef.current = null
      stepPointerTypeRef.current = null
      stepPointerSeqRef.current += 1
      if (confirmingRef.current && !inFlightRef.current) {
        closeStep(false)
      }
    }
    const onWindowContextMenu = () => {
      stepPointerDownRef.current = false
      stepPointerIdRef.current = null
      stepPointerTypeRef.current = null
      stepPointerSeqRef.current += 1
      confirmSpaceDownRef.current = false
      if (confirmingRef.current && !inFlightRef.current) {
        closeStep(false)
      }
    }
    const onWindowBlur = (ev: Event) => {
      if (ev.target instanceof Node) return
      stepPointerDownRef.current = false
      stepPointerIdRef.current = null
      stepPointerTypeRef.current = null
      confirmSpaceDownRef.current = false
      if (confirmingRef.current && !inFlightRef.current) {
        closeStep(false)
      }
    }
    const onOutsidePointerDown = (ev: Event) => {
      if (isSecondaryPointer(ev as PointerEvent)) return
      if (!confirmingRef.current || inFlightRef.current) return
      const stepEl = stepRef.current
      if (!stepEl) return
      if (ev.target instanceof Node && stepEl.contains(ev.target)) return
      stepPointerDownRef.current = false
      stepPointerIdRef.current = null
      closeStep(false)
    }
    const onOutsideFocusIn = (ev: FocusEvent) => {
      if (!confirmingRef.current || inFlightRef.current) return
      const stepEl = stepRef.current
      if (!stepEl) return
      if (ev.target instanceof Node && stepEl.contains(ev.target)) return
      stepPointerDownRef.current = false
      stepPointerIdRef.current = null
      closeStep(false)
    }
    const onWindowKeyDown = (ev: KeyboardEvent) => {
      if (
        ev.key === 'Escape'
        && confirmingRef.current
        && !inFlightRef.current
      ) {
        ev.preventDefault()
        dismissStep(true)
      }
    }
    window.addEventListener('popstate', onPopState)
    window.addEventListener('pagehide', onPageHide)
    window.addEventListener('pointerup', onPointerEnd, true)
    window.addEventListener('mouseup', onPointerEnd, true)
    window.addEventListener('pointercancel', onPointerCancel, true)
    window.addEventListener('touchcancel', onTouchCancel, true)
    window.addEventListener('contextmenu', onWindowContextMenu, true)
    window.addEventListener('blur', onWindowBlur)
    window.addEventListener('pointerdown', onOutsidePointerDown, true)
    window.addEventListener('focusin', onOutsideFocusIn, true)
    window.addEventListener('keydown', onWindowKeyDown, true)
    document.addEventListener('visibilitychange', onVisibility)
    return () => {
      active = false
      window.removeEventListener('popstate', onPopState)
      window.removeEventListener('pagehide', onPageHide)
      window.removeEventListener('pointerup', onPointerEnd, true)
      window.removeEventListener('mouseup', onPointerEnd, true)
      window.removeEventListener('pointercancel', onPointerCancel, true)
      window.removeEventListener('touchcancel', onTouchCancel, true)
      window.removeEventListener('contextmenu', onWindowContextMenu, true)
      window.removeEventListener('blur', onWindowBlur)
      window.removeEventListener('pointerdown', onOutsidePointerDown, true)
      window.removeEventListener('focusin', onOutsideFocusIn, true)
      window.removeEventListener('keydown', onWindowKeyDown, true)
      document.removeEventListener('visibilitychange', onVisibility)
    }
  }, [confirming, clearPointerWatchers, clearTransientClickSuppression, closeStep, dismissStep])

  // seatEpoch transition (direct SEAT_A -> SEAT_B, SEAT_A -> null -> SEAT_A, ABA)
  const handledSeatEpochRef = useRef(seatEpoch)
  const lastDraftRef = useRef(draftKey)
  useLayoutEffect(() => {
    if (handledSeatEpochRef.current === seatEpoch) return
    handledSeatEpochRef.current = seatEpoch
    lastDraftRef.current = draftKey
    const wasPointerHold = holdActiveRef.current && holdSourceRef.current === 'pointer'
    const hadWatchedPointer = pointerReleasePendingRef.current
    const pid = wasPointerHold ? activePointerIdRef.current : watchedPointerIdRef.current
    const tid = wasPointerHold ? activeTouchIdRef.current : watchedTouchIdRef.current
    const ptype = wasPointerHold ? activePointerTypeRef.current : watchedPointerTypeRef.current
    const startRect = wasPointerHold ? startRectRef.current : watchedStartRectRef.current
    const hadActiveSuppression =
      suppressNextClickRef.current
      && (suppressClickUntilRef.current === 0 || clockNow() < suppressClickUntilRef.current)
    stopHold()
    if (wasPointerHold || hadWatchedPointer) {
      watchPointerRelease(pid, tid, ptype, startRect)
    } else {
      clearPointerWatchers()
      if (!hadActiveSuppression) clearTransientClickSuppression()
    }
    inFlightRef.current = false
    flightIdRef.current += 1
    setLocalSending(false)
    confirmingRef.current = false
    openedDraftKeyRef.current = null
    staleConfirmRef.current = false
    stepPointerDownRef.current = false
    stepPointerIdRef.current = null
    stepPointerTypeRef.current = null
    stepPointerSeqRef.current += 1
    confirmSpaceDownRef.current = false
    returnFocusRef.current = false
    setConfirming(false)
  }, [
    seatEpoch, draftKey, stopHold, watchPointerRelease,
    clearPointerWatchers, clearTransientClickSuppression,
  ])

  // Draft or notice-target mutation closes open .confirmstep and aborts active hold
  // synchronously before paint / subsequent user events.
  useLayoutEffect(() => {
    if (lastDraftRef.current === draftKey) return
    lastDraftRef.current = draftKey
    returnFocusRef.current = false
    clearPendingTouch()
    if (holdActiveRef.current) abortActiveHold(true)
    if (!inFlightRef.current) {
      if (confirmingRef.current) closeStep(false)
    } else if (confirmingRef.current) {
      staleConfirmRef.current = true
    }
  }, [draftKey, clearPendingTouch, abortActiveHold, closeStep])

  // Disarmed / busy state synchronization
  useLayoutEffect(() => {
    if (busy) {
      clearPendingTouch()
      if (holdActiveRef.current) abortActiveHold(true)
      if (!inFlightRef.current && confirmingRef.current) closeStep(false)
      return
    }
    if (!ready) {
      returnFocusRef.current = false
      clearPendingTouch()
      if (holdActiveRef.current) abortActiveHold(true)
      if (!inFlightRef.current && confirmingRef.current) closeStep(false)
    } else if (staleConfirmRef.current && !inFlightRef.current && confirmingRef.current) {
      closeStep(false)
    }
  }, [ready, busy, clearPendingTouch, abortActiveHold, closeStep])

  // Focus group container on open (NEVER auto-focus Confirm)
  useEffect(() => {
    if (confirming) stepRef.current?.focus()
  }, [confirming])

  // Deferred focus return to trigger button once re-enabled after dismissal/refusal
  useEffect(() => {
    if (!returnFocusRef.current || confirming || busy || !ready) return
    returnFocusRef.current = false
    const at = document.activeElement
    if (at && at !== document.body && at !== controlRef.current) return
    controlRef.current?.focus()
  }, [ready, confirming, busy])

  return (
    <div className="actrow">
      <button
        type="button"
        ref={controlRef}
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready || busy}
        aria-describedby={weightId}
        // POINTER-HOLD OR SPACE-HOLD (§7.5) PLUS ISSUE 961 TWO SEPARATE
        // PRESSES: Enter or a short click opens `.confirmstep` without
        // committing until Confirm is pressed.
        onPointerDown={(ev) => {
          const secondary = isSecondaryPointer(ev)
          if (secondary
              || (typeof ev.button === 'number' && ev.button !== 0)
              || ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) {
            if (!holdActiveRef.current && pendingTouchIdRef.current !== null) {
              const pt = readPoint(ev)
              if (
                !secondary
                || !pt
                || !pendingTouchPointRef.current
                || !pointMoved(pendingTouchPointRef.current, pt)
              ) {
                clearPendingTouch()
              }
            }
            return
          }
          startHold(
            'pointer',
            typeof ev.pointerId === 'number' ? ev.pointerId : null,
            readPointerType(ev),
            readPoint(ev),
          )
        }}
        onPointerMove={(ev) => {
          if (!matchesPointer(ev)) return
          if (pointMoved(startPointRef.current, readPoint(ev))
              || rectShifted(startRectRef.current, readBoxRect(controlRef.current))) {
            abortActiveHold(true)
          }
        }}
        onPointerUp={(ev) => {
          if (!matchesPointer(ev)) return
          const elapsed = clockNow() - holdStartedAtRef.current
          const startRect = startRectRef.current
          const currentRect = readBoxRect(controlRef.current)
          const pt = readPoint(ev)
          const layoutShifted = rectShifted(startRect, currentRect)
          const shifted = pointMoved(startPointRef.current, pt) || layoutShifted
          const wasTouch = ev.pointerType === 'touch' || activePointerTypeRef.current === 'touch'
          const btn = controlRef.current
          const onControl =
            isPointerOnButton(btn, ev.nativeEvent)
            || (
              layoutShifted
              && btn !== null
              && isTargetButtonOrDisabledAncestor(btn, ev.nativeEvent.target)
              && isPointInNonEmptyBox(startRect, pt, btn.disabled ? RETARGET_FUZZ_PX : 0)
            )
          stopHold()
          if (onControl && (shifted || elapsed >= ABORTED_HOLD_CLICK_MS)) {
            const compat =
              wasTouch
              || (btn !== null && btn.disabled)
              || busyRef.current
              || inFlightRef.current
            armTransientClickSuppression(compat ? COMPAT_CLICK_MS : undefined)
          }
        }}
        onPointerLeave={(ev) => {
          if (!matchesPointer(ev)) return
          abortActiveHold(true)
        }}
        onPointerCancel={(ev) => {
          if (!matchesPointer(ev)) return
          stopHold()
          clearPointerWatchers()
          clearTransientClickSuppression()
        }}
        onTouchStart={(ev) => {
          const touch =
            ev.changedTouches && ev.changedTouches.length > 0
              ? ev.changedTouches[0]
              : ev.touches && ev.touches.length > 0
                ? ev.touches[0]
                : null
          const tid = touch && typeof touch.identifier === 'number' ? touch.identifier : null
          if (tid === null) return
          if (holdActiveRef.current) {
            if (
              holdSourceRef.current !== 'pointer'
              || isNonTouchPointerType(activePointerTypeRef.current)
              || activeTouchIdRef.current !== null
            ) {
              return
            }
            if (clockNow() - holdStartedAtRef.current > 16) return
            if (ev.targetTouches && ev.targetTouches.length > 1) return
            if (hasOtherTouchOnControlOrStart(ev.touches, tid, controlRef.current, startPointRef.current)) {
              return
            }
            if (
              activePointerIdRef.current !== null
              && findTouchById(ev.touches, activePointerIdRef.current) !== null
              && tid !== activePointerIdRef.current
            ) {
              return
            }
            const touchPt = touch ? readPoint(touch) : null
            if (startPointRef.current !== null && touchPt !== null && pointMoved(startPointRef.current, touchPt)) {
              return
            }
            activeTouchIdRef.current = tid
          } else {
            const watchedTouchActive =
              pointerReleasePendingRef.current
              && (
                isNonTouchPointerType(watchedPointerTypeRef.current)
                || (watchedTouchIdRef.current !== null && findTouchById(ev.touches, watchedTouchIdRef.current) !== null)
                || (watchedPointerIdRef.current !== null && findTouchById(ev.touches, watchedPointerIdRef.current) !== null)
              )
            if (
              !watchedTouchActive
              && readyRef.current
              && !busyRef.current
              && !inFlightRef.current
              && !isDocumentHidden()
            ) {
              const pendingStillActive =
                pendingTouchIdRef.current !== null
                && (!ev.touches || ev.touches.length === 0 || findTouchById(ev.touches, pendingTouchIdRef.current) !== null)
              if (!pendingStillActive) {
                const touchPt = touch ? readPoint(touch) : null
                const multiOnControl =
                  (ev.targetTouches && ev.targetTouches.length > 1)
                  || hasOtherTouchOnControlOrStart(ev.touches, tid, controlRef.current, touchPt)
                if (multiOnControl) {
                  clearPendingTouch()
                } else {
                  pendingTouchIdRef.current = tid
                  pendingTouchAtRef.current = clockNow()
                  pendingTouchPointRef.current = touchPt
                }
              }
            }
          }
        }}
        onTouchMove={(ev) => {
          if (!holdActiveRef.current || holdSourceRef.current !== 'pointer') return
          if (isNonTouchPointerType(activePointerTypeRef.current)) return
          const touch =
            findTouchById(ev.touches, activeTouchIdRef.current)
            || findTouchById(ev.changedTouches, activeTouchIdRef.current)
            || findTouchById(ev.touches, activePointerIdRef.current)
            || findTouchById(ev.changedTouches, activePointerIdRef.current)
            || (
              activeTouchIdRef.current === null
              && ev.touches
              && ev.touches.length === 1
                ? ev.touches[0]
                : null
            )
          if (pointMoved(startPointRef.current, touch ? readPoint(touch) : null)
              || rectShifted(startRectRef.current, readBoxRect(controlRef.current))) {
            abortActiveHold(true)
          }
        }}
        onTouchEnd={(ev) => {
          if (!holdActiveRef.current || holdSourceRef.current !== 'pointer') {
            if (
              !holdActiveRef.current
              && pendingTouchIdRef.current !== null
              && !isSecondaryTouchEvent(ev, pendingTouchIdRef.current, null)
            ) {
              clearPendingTouch()
            }
            return
          }
          if (isNonTouchPointerType(activePointerTypeRef.current)) return
          if (isSecondaryTouchEvent(ev, activeTouchIdRef.current, activePointerIdRef.current)) {
            return
          }
          const endedTouch =
            findTouchById(ev.changedTouches, activeTouchIdRef.current)
            || findTouchById(ev.changedTouches, activePointerIdRef.current)
            || (ev.changedTouches && ev.changedTouches.length > 0 ? ev.changedTouches[0] : null)
          const startRect = startRectRef.current
          const currentRect = readBoxRect(controlRef.current)
          const pt = endedTouch ? readPoint(endedTouch) : null
          const layoutShifted = rectShifted(startRect, currentRect)
          const shifted = pointMoved(startPointRef.current, pt) || layoutShifted
          const btn = controlRef.current
          const onControl =
            btn !== null
            && (
              (endedTouch ? isEventInElementBounds(btn, endedTouch, 0) : true)
              || (layoutShifted && isPointInNonEmptyBox(startRect, pt, btn.disabled ? RETARGET_FUZZ_PX : 0))
            )
          const elapsed = clockNow() - holdStartedAtRef.current
          stopHold()
          if (onControl && (shifted || elapsed >= ABORTED_HOLD_CLICK_MS)) {
            armTransientClickSuppression(COMPAT_CLICK_MS)
          }
        }}
        onTouchCancel={(ev) => {
          if (!holdActiveRef.current || holdSourceRef.current !== 'pointer') {
            if (
              !holdActiveRef.current
              && pendingTouchIdRef.current !== null
              && !isSecondaryTouchEvent(ev, pendingTouchIdRef.current, null)
            ) {
              clearPendingTouch()
            }
            return
          }
          if (isNonTouchPointerType(activePointerTypeRef.current)) return
          if (isSecondaryTouchEvent(ev, activeTouchIdRef.current, activePointerIdRef.current)) {
            return
          }
          stopHold()
          clearPointerWatchers()
          clearTransientClickSuppression()
        }}
        onContextMenu={() => {
          if (holdActiveRef.current) abortActiveHold(true)
        }}
        onClick={(ev) => {
          if (ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return
          if (pointerReleasePendingRef.current) {
            clearPointerWatchers()
            clearTransientClickSuppression()
            return
          }
          if (suppressNextClickRef.current) {
            const until = suppressClickUntilRef.current
            const expired = until > 0 && clockNow() >= until
            clearTransientClickSuppression()
            if (!expired) return
          }
          openStep()
        }}
        onKeyDown={(ev) => {
          if (!isActKey(ev)) return
          ev.preventDefault()
          if (ev.repeat || ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) {
            return
          }
          if (isEnterKey(ev)) openStep()
          else startHold('key', null, null, null)
        }}
        onKeyUp={(ev) => {
          if (!isActKey(ev)) return
          ev.preventDefault()
          if (isSpaceKey(ev) && holdActiveRef.current && holdSourceRef.current === 'key') {
            stopHold()
          }
        }}
        onBlur={() => {
          if (holdActiveRef.current) abortActiveHold(true)
        }}
      >
        {isSign && (
          <>
            {/* HIS, DRAWN — and the `& send` drop is deliberate: this
                panel signs and the worker sends.
                A43 hold:sign · L500 · A43-RAT 2026-08-15 */}
            Hold to sign
            {/* §5.1's `.fill small` — the accountability line, never
                optional, and it names the signer the SERVER will record.
                HIS, DRAWN, AND ROUND 1 LEFT IT UNTOUCHED.
                A43 act:sign.small · L304 · A43-RAT 2026-08-15 */}
            <small>
              signs {seat.display_name} · reason required · sealed
            </small>
          </>
        )}
        {isRefuse && (
          <>
            {/* A43 hold:refuse · A43-RAT 2026-08-15 */}
            Hold to refuse
            {/* §5.1's `.fill small` — the accountability line, never
                optional, naming the human the SERVER will record. **ROUND
                1's UNIFICATION:** this read `refuses as {name}` until the
                sitting ruled the class — *"refuses Dean Rivera" reads as
                refusing the person*, which is why the build had reached for
                `as`; the ruled shape is `<past-participle> by {name}`.
                A43 act:refuse.small · A43-RAT 2026-08-15 */}
            <small>
              refused by {seat.display_name} · reason required · sealed
            </small>
          </>
        )}
        {/* THE INK RING. `data-safety-motion` is §11-A10's hook: the
            reduced-motion block does not reach it, so the 900ms stands for
            the operator who most needs the deliberation. */}
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      {children}
      {confirming && (
        // DRAFT — not seated (Founder Ruling F5): routine confirmation
        // chrome for issue 961 ("Two separate presses").
        <div
          id={stepId}
          role="group"
          aria-labelledby={confirmId}
          aria-describedby={weightId}
          tabIndex={-1}
          ref={stepRef}
          className="confirmstep"
          onPointerDown={(ev) => {
            if (isExplicitSecondaryPointer(ev)
                || (typeof ev.button === 'number' && ev.button !== 0)
                || ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) {
              return
            }
            if (stepPointerDownRef.current
                && stepPointerIdRef.current !== null
                && typeof ev.pointerId === 'number'
                && ev.pointerId !== stepPointerIdRef.current) {
              return
            }
            stepPointerSeqRef.current += 1
            stepPointerDownRef.current = true
            stepPointerIdRef.current = typeof ev.pointerId === 'number' ? ev.pointerId : null
            stepPointerTypeRef.current = readPointerType(ev)
          }}
          onMouseDown={(ev) => {
            if ((typeof ev.button === 'number' && ev.button !== 0)
                || ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) {
              return
            }
            stepPointerSeqRef.current += 1
            stepPointerDownRef.current = true
          }}
          onContextMenu={() => {
            stepPointerDownRef.current = false
            stepPointerIdRef.current = null
            stepPointerTypeRef.current = null
            stepPointerSeqRef.current += 1
            confirmSpaceDownRef.current = false
            if (confirmingRef.current && !inFlightRef.current) {
              closeStep(false)
            }
          }}
          onKeyDown={(ev) => {
            if (ev.key === 'Escape') {
              ev.preventDefault()
              dismissStep(true)
            }
          }}
          onBlur={(ev) => {
            const next = ev.relatedTarget
            if (!(next instanceof HTMLElement) || next.id !== confirmId) {
              confirmSpaceDownRef.current = false
            }
            if (inFlightRef.current) return
            if (!next && stepPointerDownRef.current) return
            if (!(next instanceof Node) || !stepRef.current?.contains(next)) {
              closeStep(false)
            }
          }}
        >
          {isSign && (
            <small>
              signs {seat.display_name} · reason required · sealed
            </small>
          )}
          {isRefuse && (
            <small>
              refused by {seat.display_name} · reason required · sealed
            </small>
          )}{' '}
          <button
            type="button"
            id={confirmId}
            className="fill"
            aria-describedby={weightId}
            disabled={!ready || busy}
            onKeyDown={(ev) => {
              if (ev.key === 'Tab') {
                confirmSpaceDownRef.current = false
                return
              }
              if (!isActKey(ev)) return
              if (ev.repeat || ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) {
                ev.preventDefault()
                return
              }
              if (isSpaceKey(ev)) {
                confirmSpaceDownRef.current = true
              }
            }}
            onKeyUp={(ev) => {
              if (!isActKey(ev)) return
              if (ev.repeat || ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) {
                if (isSpaceKey(ev)) confirmSpaceDownRef.current = false
                ev.preventDefault()
                return
              }
              if (isSpaceKey(ev)) {
                if (!confirmSpaceDownRef.current) {
                  ev.preventDefault()
                  return
                }
                confirmSpaceDownRef.current = false
              }
            }}
            onClick={(ev) => {
              stepPointerDownRef.current = false
              stepPointerIdRef.current = null
              stepPointerTypeRef.current = null
              confirmSpaceDownRef.current = false
              if (ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) {
                ev.preventDefault()
                return
              }
              void confirmAct()
            }}
          >
            {isSign && <>Confirm: sign</>}
            {isRefuse && <>Confirm: refuse</>}
          </button>{' '}
          <button
            type="button"
            className="quiet"
            disabled={localSending}
            onClick={() => {
              stepPointerDownRef.current = false
              stepPointerIdRef.current = null
              stepPointerTypeRef.current = null
              confirmSpaceDownRef.current = false
              dismissStep(true)
            }}
          >
            Cancel
          </button>
        </div>
      )}
    </div>
  )
}

/** The states a notice may be signed from — `record_approval`'s own CAS
 *  (`compose.py`): an approval MOVES a draft or a re-touched
 *  `pending_approval`. Anything already in flight (approved, dispatching,
 *  active) or ended shows NO signature affordance: re-signing would record a
 *  ceremony that did not happen, and the server refuses it 409 regardless. */
const APPROVABLE = ['draft', 'pending_approval']

/** Whether `<SignPanel>` should mount for this notice (issue 2369).
 *  `POST /api/console/notices/{id}/approve` unconditionally refuses 409 on
 *  `harm_correction` notices and on resting drafts whose card/slot state
 *  forbids approval (`OFF_SPAN`, `(active, protect_complete)`, reopened
 *  ordinary drafts, discharged audience slots). Mounting `<SignPanel>` over
 *  those states would arm "N phones will ring" over a guaranteed 409.
 *  When `approvable === false` solely because there is no sealed assessment
 *  or no lawful words, `<SignPanel>` still renders its ratified diagnostic
 *  without arming Hold-to-Sign (`canArm` below). */
function canOfferSign(n: CardNotice): boolean {
  if (!APPROVABLE.includes(n.state)) return false
  if (n.unapprovable_reason === 'no_approval_authority') return false
  if (n.harm_correction) return false
  if (n.recipient_count !== null && n.recipient_count <= 0) return false
  if (n.approvable === false) {
    return (n.unapprovable_reason === 'no_sealed_assessment' && n.recipient_count === null)
      || (n.unapprovable_reason === 'unwordable' && n.words.body === null)
  }
  return true
}

function canOfferRefuse(n: CardNotice): boolean {
  return REFUSABLE.includes(n.state)
    && n.unapprovable_reason !== 'no_approval_authority'
}

function authorityNotice(n: CardNotice): string | null {
  if (
    APPROVABLE.includes(n.state)
    && n.unapprovable_reason === 'no_approval_authority'
    && typeof n.approvable_detail === 'string'
    && n.approvable_detail.length > 0
  ) {
    return n.approvable_detail
  }
  return null
}

/** **THE ACT PANEL — §5.6's `.fill` + hold, and §5.2's action-row LAW.**
 *
 *  The law it exists to keep: *"every send act states its human consequence in
 *  the action row, in people, beside the button"* — not a count in a table, a
 *  sentence about phones ringing (L306: "143 phones will ring. The hold is the
 *  weight."). The number is the REAL `recipient_count` of the snapshot this
 *  approval will bind; it is never invented, and where the read cannot state
 *  it the panel offers no signature at all rather than a consequence-free act.
 *
 *  **YOU APPROVE WHAT YOU ARE LOOKING AT.** The panel sits under the notice's
 *  own triad and delivery evidence in the case-room — the shown-evidence-binds-
 *  audience law made a UI truth, and the count it prints is the count the
 *  server binds (one derivation, `compose.NEWEST_SNAPSHOT`).
 *
 *  **THE NAMED HUMAN IS THE SESSION'S.** The panel shows who will sign and
 *  sends only a reason; the approver rides the signed cookie and there is no
 *  field here that could name one. Signed out, there is no button — DON'T 11,
 *  and §5.9's law in the founder's own caption: *"asking is free; acting signs
 *  your name."* */
function SignPanel(
  { n, seat, onSigned, onRefresh }:
  {
    n: CardNotice
    seat: Seat | null
    onSigned: () => void
    onRefresh?: () => void
  },
) {
  const drafts = useContext(Drafts)
  const [reason, setReason] = useDraft(`sign:${n.notice_id}`)
  const answer = useAct(setReason)
  // in flight is the seat's, not this mount's (issue 941, slice 0), keyed
  // by the address the fetch below posts to. The fetch keeps its address
  // written in place: the completion walk's census and its attack read
  // this call as it is spelled there.
  const [sending, once] = useInFlight(`/api/console/notices/${n.notice_id}/approve`)
  const [refused, setRefused] = useRefusal(`/api/console/notices/${n.notice_id}/approve`)

  const seatKey = seat ? seat.handle : null
  const seatEpochRef = useRef(0)
  const prevSeatKeyRef = useRef<string | null>(seatKey)
  if (prevSeatKeyRef.current !== seatKey) {
    prevSeatKeyRef.current = seatKey
    seatEpochRef.current += 1
  }
  const seatEpoch = seatEpochRef.current

  const ready = hasVisibleCharacter(reason) && !sending

  async function sign(): Promise<boolean> {
    const capturedEpoch = seatEpochRef.current
    const capturedSeatKey = prevSeatKeyRef.current
    const capturedDrafts = drafts
    setRefused(null)
    let res: Response | null = null
    try {
      // THE BODY CARRIES THE REASON AND (DD-033, issue 493) THE REVIEWED DIGEST.
      // There is no approver field here and the server FORBIDS one
      // (`ApproveIn`, extra=forbid) — the name comes from the session or the
      // request is refused.
      const payload = typeof n.rendering_hash === 'string' && n.rendering_hash.length > 0
        ? { reason, rendering_hash: n.rendering_hash }
        : { reason }
      const raw = await fetch(`/api/console/notices/${n.notice_id}/approve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      if (raw.ok) {
        if (prevSeatKeyRef.current !== null && prevSeatKeyRef.current !== capturedSeatKey) {
          if (capturedDrafts) {
            capturedDrafts.set(`sign:${n.notice_id}`, '')
            onSigned()
          }
          return false
        }
        answer(raw)
        onSigned()
        return true
      }
      if (seatEpochRef.current !== capturedEpoch) return false
      const r = answer(raw)
      res = r
      const body = await r.json().catch(() => null)
      if (seatEpochRef.current !== capturedEpoch) return false
      // DD-033 (issue 493): on a 409 conflict (such as changed draft words or
      // audience since review), re-read the notice in place while keeping
      // the server's own refusal sentence visible.
      if (r.status === 409 && seatEpochRef.current === capturedEpoch) onRefresh?.()
      const detail = typeof body?.detail === 'string'
        ? body.detail
        : body?.detail !== null
          && typeof body?.detail === 'object'
          && !Array.isArray(body.detail)
          && typeof (body.detail as { message?: unknown }).message === 'string'
          ? (body.detail as { message: string }).message
          : null
      // The server's own sentence, never narrowed (§7.3: mark + reason).
      // The FALLBACK only — reached when a response carries no string
      // `detail`: none at all, or a validation 422's LIST (the typeof line
      // above). A43 §2.4 ruled the family as ONE CLASS; this instance owed
      // only its cite, and the A44 seating pays it.
      // A44 sign:fallback · A44-RAT 2026-08-16
      throw new Error(detail || `the approval was refused (${r.status})`)
    } catch (e) {
      if (seatEpochRef.current === capturedEpoch) {
        setRefused((e as Error).message, authEpochOf(res))
      }
      return false
    }
  }

  const commit = async (): Promise<boolean> => {
    let ok = false
    await once(async () => {
      ok = await sign()
    })
    return ok
  }

  // A notice whose lineage carries no sealed assessment has no consequence to
  // state, so §5.2's law cannot be kept and no signature is offered. The
  // server refuses the same case (409, "no sealed assessment … to bind").
  // Likewise never arm Hold-to-Sign over an unwordable, zero-recipient,
  // harm-correction, or server-marked unapprovable notice (issue 2369).
  const people = n.recipient_count
  const canArm = people !== null && people > 0 && n.words.body !== null
    && !n.harm_correction && n.approvable !== false

  return (
    <div className="theact">
      {/* §5.3 — the kicker names the state AND its cost. Amber: a signature
          owed is a thing waiting on a human (Voice 2, attention not alarm).

          **ONE HOME, AND THIS ROW IS A ROUTING RATHER THAN A WORDING** (A44
          row 2, `A44-RAT 2026-08-16`). This kicker hard-coded *Awaiting
          signature* while its sibling ten lines up (`Kicker`) asked the
          lexicon — and `APPROVABLE` renders this panel on BOTH `draft` and
          `pending_approval`, so on a draft the room said two different things
          about one state, ten pixels apart: the card's kicker read *drafted,
          unsigned* and this one read *AWAITING SIGNATURE*. Both sentences are
          his; neither is wrong; **a second home is how the two-voices drift
          starts**, which is A43 row 2's own rationale, and it was live here.

          **HIS WORDS DO NOT CHANGE — THE SLOT CHANGES WHERE IT GETS THEM.**
          The state leg asks the one home like its sibling; the URGENCY leg
          stays RAW (his A35 ruling on the whole axis); `harm correction`
          is unchanged. **DECLARED BEFORE HE RULED, AND HE RULED IT:** on a
          `pending_approval` notice nothing moves (the map answers *awaiting
          signature*, L295/L339/L465, the same words) — on a `draft` notice
          this kicker now renders *drafted, unsigned* (`A35-RAT 2026-08-14`).
          That is the one rendered word this sitting moves, and it moves so
          that one state has one sentence.
          A44 sign:kicker · L295 · A44-RAT 2026-08-16 */}
      <div className="kicker notekick attn">
        {sentence(`notice_state:${n.state}`) ?? n.state}
        {n.urgency ? ` · ${n.urgency}` : ''}
        {n.harm_correction ? ' · harm correction' : ''}
      </div>
      {/* A44 sign:title · A44-RAT 2026-08-16 */}
      <h4>Approve this notice</h4>

      {/* **§5.3's DRAFT WELL — THE PART OF "YOU APPROVE WHAT YOU ARE LOOKING
          AT" THE SURFACE COULD NOT KEEP** (§11-A44's F-D: *"§5.3's fixed
          order is kicker → title → DRAFT WELL → terms → action row, AND
          THERE IS NO DRAFT WELL"*). It sits exactly there, in that order,
          which is where the locked candidate draws it (L297, and again at
          L390 inside the act panel of the second screen).

          **IT RENDERS NO SENTENCE OF ITS OWN, and that is the law rather
          than the layout.** The only text inside it is the notice's own
          body: this component holds one expression container and two
          typographic quotes, and every word inside comes off the wire. The
          founder's ratified template supplies what a member reads; the one
          clause that is not his is the operator's typed instruction, which a
          NAMED HUMAN wrote. Nothing here composes prose, and nothing here
          re-renders — where an approval exists the read hands back the
          SIGNED bytes (source `signed_artifact`) and this well shows them
          unchanged.

          The quotes are §5.3's own — *"in typographic quotes … the machine's
          proposed words, visibly not yet the operator's"* — and they are
          drawn INSIDE the well at L297. */}
      {n.words.body !== null ? (
        <div className="well draftwell">“{n.words.body}”</div>
      ) : (
        // NEVER A SILENT BLANK. A notice whose words will not render is a
        // notice nobody can sign — `record_approval` renders at the
        // signature and refuses the same case — so the reason is carried
        // here, in the SERVER's own sentence, in the amber the panel already
        // uses for a limit the machine is admitting (Voice 3). No sentence
        // of this surface's own: `.terms b.warn` is the existing atom and
        // the words are the raiser's.
        <p className="terms"><b className="warn">{n.words.refusal}</b></p>
      )}

      {/* §5.3's TERMS — the send's truth before the button, and an explicit
          statement of the parts this seat cannot state rather than a silently
          abbreviated row (§5.6's withheld law; flagged §11). */}
      <p className="terms">
        {people === null ? (
          // The sentence that WITHHOLDS the button and says why, rather than
          // offering a consequence-free signature.
          // A44 sign:noassessment · A44-RAT 2026-08-16
          <b className="warn">
            no sealed assessment in this notice’s lineage — the consequence
            cannot be stated, so this notice cannot be signed here
          </b>
        ) : (
          // The drawing says `residents` (L393) because it is drawn for one
          // hall on one campus; this row renders for every notice, and *the
          // bound audience* is the precise thing `recipient_count` counts —
          // the snapshot the approval BINDS, never everyone who might be
          // told. Ruled as built; §11-A28's cap question is untouched by it.
          // A44 sign:terms · A44-RAT 2026-08-16
          <>
            <b>{people}</b>
            {people === 1 ? ' person' : ' people'} in the bound audience ·
            {n.expiry ? ` valid until ${clock(n.expiry)}` : ' no expiry set yet'}
          </>
        )}
      </p>
      {/* The two legs this seat cannot serve, said out loud instead of
          abbreviating the row in silence. The cap question itself stays
          §11-A28's.
          A44 sign:termsmeta · A44-RAT 2026-08-16 */}
      <p className="termsmeta">
        cap · channel order withheld from this read — not yet on the wire
      </p>

      {canArm && (seat ? (
        <>
          {/* A43 ask:sign · A43-RAT 2026-08-15 */}
          <label className="reasonlabel" htmlFor={`why-${n.notice_id}`}>
            Why this notice, in your words
          </label>
          <input
            id={`why-${n.notice_id}`}
            className="reasonin"
            value={reason}
            disabled={sending}
            onChange={(e) => { setRefused(null); setReason(e.target.value) }}
          />
          <ActCeremony
            kind="sign"
            seat={seat}
            ready={ready}
            sending={sending}
            seatEpoch={seatEpoch}
            draftKey={JSON.stringify([seatKey || '', reason, noticeTargetKey(n)])}
            weightId={`weight-${n.notice_id}`}
            stepId={`confirmstep-sign-${n.notice_id}`}
            confirmId={`confirm-sign-${n.notice_id}`}
            onCommit={commit}
          >
            {/* §5.2's LAW, in the weight-note's voice. **HIS, DRAWN, BOTH
                HALVES** — L306 verbatim, and the single most important
                sentence on the calm screen. It needed no ruling at all; it
                needed this cite, and it takes `L306` ALONE: a `RAT` cite over
                a drawn sentence would be the build granting itself an
                authority it does not need (the sheet's §5.1).
                A44 sign:wnote · L306 */}
            <p className="wnote" id={`weight-${n.notice_id}`}>
              <b>{people} {people === 1 ? 'phone' : 'phones'} will ring.</b>{' '}
              The hold is the weight.
              {/* Voice 3 — what the number IS. A to-be-reached audience is not
                  a delivery: nothing here claims anyone was reached, let alone
                  read (§5.6a, DON'T 4).
                  A44 sign:wmeta · A44-RAT 2026-08-16 */}
              <span className="wmeta">
                a to-be-reached count — the audience this signature binds,
                never a delivery
              </span>
            </p>
          </ActCeremony>
          {refused && (
            <p className="refused" role="status">{refused}</p>
          )}
        </>
      ) : (
        // DON'T 11 / §5.9 — no name, no act. The room's offer when nobody is
        // at the seat is the sign-in the shell already renders.
        // A43 noseat:sign · L280 · A43-RAT 2026-08-15
        <p className="unsigned">
          Asking is free; acting signs your name. Sign in to approve this
          notice.
        </p>
      ))}
    </div>
  )
}

/** The states a notice may be REFUSED from — `lifecycle.py`'s `_ACTS`, which
 *  quotes the statespec verbatim: since **D-081** (founder, 2026-08-14 —
 *  *"WIDEN REFUSE TO MATCH SIGN"*) `notice_reject_{j}` is
 *  `_has(j, Notice.DRAFT, Notice.PENDING_APPROVAL)`, the identical guard to
 *  its B-4 twin `notice_withdraw_{j}`. **THE TWO LISTS ARE NOW THE SAME LIST
 *  AND THAT IS THE RULING**: the machine drafts, so refusing to sign a
 *  MACHINE's draft is precisely what "the approver declines" means, and this
 *  surface's second exit finally reaches the state a live beat produces
 *  (`assess_and_draft`) rather than one whose only non-test writer has no
 *  caller.
 *
 *  They stay two constants, not one, because they are two acts' CAS and the
 *  next ruling may move one without the other — DESIGN.md L567 binds this
 *  surface to whatever the schema says today (*"the surface must not offer a
 *  path that the schema will refuse"*), and **the edges are still the
 *  statespec's, never this surface's**. Widening either here without the
 *  edge buys a button that answers 409. */
const REFUSABLE = ['draft', 'pending_approval']

/** **THE OTHER EXIT — the named human's NO, with the signature's own weight**
 *  (founder ruling D-078, THE SIXTH COUNCIL 2026-08-14: *"refusal is signing's
 *  EQUAL: same 900ms hold weight, typed reason REQUIRED, sealed to the chain
 *  as the named human's NO"*).
 *
 *  Until this panel the seat had ONE exit. `reject_notice` was written at D6
 *  and called by nothing, the ratification sitting gave the state a sentence
 *  (*refused signature*) no path could reach, and an approver who would not
 *  sign could only leave the notice sitting — a refusal nobody could read,
 *  appeal or count.
 *
 *  **IT INVENTS NO FACE.** Every atom is `SignPanel`'s — `.theact`, the reason
 *  well, the action row, the `.fill` + its `small`, the 900ms ink ring, the
 *  weight-note, the amber refusal line. `refuseact` is the one class it adds
 *  and it is deliberately UNSTYLED (C5-8's `qqueued` precedent): a class with
 *  no rule cannot fork the grammar, and its witnesses need a handle. So the
 *  ceremony is EQUAL structurally rather than by assertion — the ring's
 *  duration, its `data-safety-motion` exemption and the disabled-until-typed
 *  gate are the same rules, not copies of them.
 *
 *  **ITS REASON IS ITS OWN.** Two panels, two inputs, and the signature's
 *  half-typed words can never become the sentence sealed as why the notice was
 *  refused — the record would then explain a refusal with an approval's
 *  reason.
 *
 *  **AND IT CLAIMS NO DELIVERY** (DON'T 4, on this exit). The reason is sealed
 *  into the chain, where the covenant owes it; NOTHING in the product tells
 *  the drafter. The weight-note says exactly that and no more. */
function RefusePanel(
  { n, seat, onRefused }:
  { n: CardNotice; seat: Seat | null; onRefused: () => void },
) {
  const drafts = useContext(Drafts)
  const [reason, setReason] = useDraft(`reject:${n.notice_id}`)
  const answer = useAct(setReason)
  // in flight is the seat's, not this mount's (issue 941, slice 0), keyed
  // by the address the fetch below posts to, written in place as above
  const [sending, once] = useInFlight(`/api/console/notices/${n.notice_id}/reject`)
  const [refused, setRefused] = useRefusal(`/api/console/notices/${n.notice_id}/reject`)

  const seatKey = seat ? seat.handle : null
  const seatEpochRef = useRef(0)
  const prevSeatKeyRef = useRef<string | null>(seatKey)
  if (prevSeatKeyRef.current !== seatKey) {
    prevSeatKeyRef.current = seatKey
    seatEpochRef.current += 1
  }
  const seatEpoch = seatEpochRef.current

  const ready = hasVisibleCharacter(reason) && !sending

  async function refuse(): Promise<boolean> {
    const capturedEpoch = seatEpochRef.current
    const capturedSeatKey = prevSeatKeyRef.current
    const capturedDrafts = drafts
    setRefused(null)
    let res: Response | null = null
    try {
      const raw = await fetch(`/api/console/notices/${n.notice_id}/reject`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        // A REASON AND NOTHING ELSE. There is no refuser field here and the
        // server FORBIDS one (`RejectIn`, extra=forbid) — the name comes from
        // the session or the request is refused.
        body: JSON.stringify({ reason }),
      })
      if (raw.ok) {
        if (prevSeatKeyRef.current !== null && prevSeatKeyRef.current !== capturedSeatKey) {
          if (capturedDrafts) {
            capturedDrafts.set(`reject:${n.notice_id}`, '')
            onRefused()
          }
          return false
        }
        answer(raw)
        onRefused()
        return true
      }
      if (seatEpochRef.current !== capturedEpoch) return false
      const r = answer(raw)
      res = r
      const body = await r.json().catch(() => null)
      if (seatEpochRef.current !== capturedEpoch) return false
      const detail = typeof body?.detail === 'string'
        ? body.detail
        : body?.detail !== null
          && typeof body?.detail === 'object'
          && !Array.isArray(body.detail)
          && typeof (body.detail as { message?: unknown }).message === 'string'
          ? (body.detail as { message: string }).message
          : null
      // The server's own sentence, never narrowed (§7.3: mark + reason) — a
      // 409 telling this operator that the notice was signed while they
      // typed is the most useful thing this surface can say.
      // The FALLBACK only — reached when a response carries no string
      // `detail`: none at all (a proxy page, a 502), or a validation 422's
      // LIST (the typeof line above). Ruled as one class with its five
      // siblings.  A43 refuse:fallback · A43-RAT 2026-08-15
      throw new Error(detail || `the refusal was refused (${r.status})`)
    } catch (e) {
      if (seatEpochRef.current === capturedEpoch) {
        setRefused((e as Error).message, authEpochOf(res))
      }
      return false
    }
  }

  const commit = async (): Promise<boolean> => {
    let ok = false
    await once(async () => {
      ok = await refuse()
    })
    return ok
  }

  return (
    <div className="theact refuseact">
      {/* A43 refuse:title · A43-RAT 2026-08-15 */}
      <h4>Refuse this notice</h4>
      {/* §5.3's TERMS on this exit, carrying the one thing only it can
          carry — PERMANENCE. **ROUND 2's CUT:** this row also read *Nobody
          is reached* until the sitting struck the clause; the panel said it
          twice, fifty pixels apart, and §5.2 puts the consequence in the
          weight-note beside the button, which keeps it. Stated for every
          notice regardless: this panel is never gated on `recipient_count`,
          because a notice the machine cannot count is exactly one a human
          must still be able to refuse.
          A43 refuse:terms · A43-RAT 2026-08-15 */}
      <p className="terms">
        A refusal ends this notice. It can never be signed or sent afterwards.
      </p>
      {seat ? (
        <>
          {/* A43 ask:refuse · A43-RAT 2026-08-15 */}
          <label className="reasonlabel" htmlFor={`no-${n.notice_id}`}>
            Why you are refusing, in your words
          </label>
          <input
            id={`no-${n.notice_id}`}
            className="reasonin"
            value={reason}
            disabled={sending}
            onChange={(e) => { setRefused(null); setReason(e.target.value) }}
          />
          <ActCeremony
            kind="refuse"
            seat={seat}
            ready={ready}
            sending={sending}
            seatEpoch={seatEpoch}
            draftKey={JSON.stringify([seatKey || '', reason, noticeTargetKey(n)])}
            weightId={`weight-no-${n.notice_id}`}
            stepId={`confirmstep-refuse-${n.notice_id}`}
            confirmId={`confirm-refuse-${n.notice_id}`}
            onCommit={commit}
          >
            {/* §5.2's LAW in the weight-note's voice, and Voice 3 under it
                admitting what the act does NOT do. */}
            {/* A43 refuse:wnote · L306 · A43-RAT 2026-08-15 */}
            <p className="wnote" id={`weight-no-${n.notice_id}`}>
              <b>Nobody is reached, and this notice ends here.</b>{' '}
              The hold is the weight.
              {/* A43 refuse:wmeta · A43-RAT 2026-08-15 */}
              <span className="wmeta">
                your reason is sealed on the record under your name — nothing
                carries it to the drafter
              </span>
            </p>
          </ActCeremony>
          {refused && (
            // §7.3 / DON'T 2 — amber ATTENTION carrying the server's sentence,
            // never alarm, and the notice STAYS: a refused refusal must leave
            // it exactly where it was, still awaiting a human.
            <p className="refused" role="status">{refused}</p>
          )}
        </>
      ) : (
        // DON'T 11 / §5.9 — no name, no act. Saying no is signing your name
        // too, which is the whole of D-078.
        // A43 noseat:refuse · L280 · A43-RAT 2026-08-15
        <p className="unsigned">
          Asking is free; acting signs your name. Sign in to refuse this
          notice.
        </p>
      )}
    </div>
  )
}

export function CaseRoom(
  { cardId, seat = null }: { cardId: string; seat?: Seat | null },
) {
  const read = useConsoleRead()
  const [data, setData] = useState<CardNotices | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  // A RE-READ AFTER THE SIGNATURE, not a local state patch: the triad the
  // surface then shows (the named approver, the reason, the time) is the
  // RECORD's, read back from the wire. A component that painted "approved by
  // you" from its own memory would be showing a claim rather than the seal.
  const [signed, reload] = useActed(`caseroom:${cardId}`)
  const liveCardRef = useRef<string | null>(cardId)
  const refreshGenRef = useRef(0)
  useEffect(() => {
    liveCardRef.current = cardId
    return () => {
      liveCardRef.current = null
      refreshGenRef.current += 1
    }
  }, [cardId])
  // DD-033 (issue 493): re-read the card's notices in place after a 409 sign
  // refusal without clearing `data` to null (which would unmount SignPanel).
  // Monotonic `refreshGenRef` drops out-of-order older responses on the same
  // card so a stale `rendering_hash` never overwrites a fresher read.
  const refreshInPlace = useCallback(() => {
    const expected = cardId
    const gen = ++refreshGenRef.current
    read(`/api/console/cards/${cardId}/notices`)
      .then(async (r) => (r.ok ? r.json() : null))
      .then((d) => {
        if (liveCardRef.current === expected && refreshGenRef.current === gen && d) {
          setData(d as CardNotices)
        }
      })
      .catch(() => {})
  }, [cardId, read])

  useEffect(() => {
    let live = true
    const gen = ++refreshGenRef.current
    setData(null)
    setRefused(null)
    read(`/api/console/cards/${cardId}/notices`)
      .then(async (r) => {
        if (r.ok) return r.json()
        // THE REFUSAL CARRIES THE SERVER'S OWN REASON, and the API's refusal
        // is deliberately FLAT (no enumeration oracle) — this surface must
        // not narrow it (§7.3: mark + reason, never a silent drop).
        const body = await r.json().catch(() => null)
        const detail = typeof body?.detail === 'string' ? body.detail : null
        // A44 case:readfail · A44-RAT 2026-08-16
        throw new Error(detail || `the read failed (${r.status})`)
      })
      // A 200 that parses to a FALSY body answered nothing — the same case
      // the rail and the ledger meet, admitted rather than left sitting blank.
      .then((d) => {
        if (!live || refreshGenRef.current !== gen) return
        if (d) setData(d as CardNotices)
        // A44 case:norecord · A44-RAT 2026-08-16
        else setRefused('the read answered with no record')
      })
      .catch((e: Error) => {
        if (live && refreshGenRef.current === gen) setRefused(e.message)
      })
    return () => { live = false }
  }, [cardId, signed, read])

  // LOADING IS NOTHING (§7.2, DON'T 10) — the shell is painted and this
  // column materializes when the read lands. No spinner, no skeleton.
  if (!data && !refused) return null

  return (
    <section className="caseroom" data-card-id={cardId}>
      <p className="caseroom-card mono">{cardId}</p>
      {refused && (
        // A QUIET MARK AND A REASON — never alarm (§7.3). A refused read is
        // the system behaving; the alarm register belongs to breakage alone.
        // **ITS FACE IS FLAGGED, NOT RULED (F-C).** `.who` is the LEDGER's
        // atom and the sheet scopes the rule `.console .lentry .who`, so
        // inside `.caseroom` NO rule applies and this renders at full `--ink`
        // body weight — louder than every sibling failure state on the
        // console. The WORDS are ruled; the face goes to a design pass.
        // A44 case:nocase · A44-RAT 2026-08-16
        <div className="who">
          <b>✕ no case</b>
          {` — ${refused}`}
        </div>
      )}

      {data && data.notices.length === 0 && (
        // §7.1 — a card with no notice is a calm sentence, not a zero-state
        // card. (The API flat-refuses this today; handled for a future
        // authenticated edge that may answer empty.)
        // Face flagged with the one above (F-C): a bare `<p>` inherits
        // `.console`'s body ink, so this is louder than its own twin
        // `.esccalm` one surface over.
        // A44 case:nonotice · A44-RAT 2026-08-16
        <p>No notice has been drafted on this card yet.</p>
      )}

      {data && data.notices.map((n) => (
        <article className="card casenote" key={n.notice_id}>
          <Kicker n={n} />
          {/* A44 case:h3 · A44-RAT 2026-08-16 */}
          <h3>Notice</h3>
          <Triad n={n} />
          <Delivery n={n} />
          {n.confession && <ConfessionLine c={n.confession} />}
          {/* THE ACT SITS BELOW THE EVIDENCE, and only on a notice that can
              lawfully be signed. An approved / withdrawn / dispatched / active
              notice — or a resting draft `compose.record_approval()` refuses
              409 (issue 2369) — shows NO signature affordance. */}
          {canOfferSign(n) && (
            <SignPanel
              n={n}
              seat={seat}
              onSigned={reload}
              onRefresh={refreshInPlace}
            />
          )}
          {/* THE SECOND EXIT, BELOW THE FIRST (D-078). §5.6's gravity folds
              down and a refusal is the heavier act — it ENDS the notice. It
              reloads through the same `reload`: the state the surface then
              shows is the RECORD's answer, read back from the wire, never a
              local patch claiming a refusal that may not have landed. */}
          {canOfferRefuse(n) && (
            <RefusePanel n={n} seat={seat} onRefused={reload} />
          )}
          {authorityNotice(n) && (
            <p className="wmeta" role="status" aria-live="polite" tabIndex={0}>
              {authorityNotice(n)}
            </p>
          )}
        </article>
      ))}
    </section>
  )
}
