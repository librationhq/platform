import { useCallback, useEffect, useRef, useState } from 'react'

import { hasVisibleCharacter } from './reason'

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
/** Ruling 118 (door 4613 A1): a notice holding a card whose protection
 *  reached nobody from resting — `holds.py`'s `RestHold`. Not rendered yet
 *  (its sentences are his to seat); read only so the calm cannot speak over
 *  it. */
export type RestHold = { notice_id: string; state: string; reason: string }
/** A correction hold (U11i; TERM-1) — `holds.py`'s `CorrectionHold`. The
 *  read also serves the notice id and a count; this surface reads the
 *  machine word and whether a correction stands behind it, to say the hold's
 *  STAGE in a DRAFT line (round 3) and to keep a card going back to triage
 *  (`returns_to_triage`) silent. */
export type CorrectionHold = {
  reason: string
  correction_event_id?: string | null
  // TERM-1 round 6: the confession a reach-stage hold stands on, which the
  // last-inch act posts against; the read serves it (ids, never a person)
  notice_id?: string | null
  people?: number
}
/** THE STAGE A CORRECTION HOLD STANDS IN (TERM-1 round 3; doors 5060 A1 and
 *  5061 A4), from `notify/correction.py::RETURN_HOLDS`' own comments: the
 *  confession not yet ended (with a correction behind it — an id-less
 *  `awaiting_confession` is a reopen nobody has corrected yet), or ended
 *  with a harmed person not yet reached or walked to. `reopen_not_sealed`
 *  and `returns_to_triage` are neither, and say nothing. */
const CONFESSION_STAGE = new Set(
  ['awaiting_confession', 'correction_not_sealed'])
const REACH_STAGE = new Set(['last_inch_open', 'unreached', 'never_sent',
  'no_last_inch'])
/** ROUND 4 (door 5084 B1, B2): two words no stage line is true of. A
 *  correction the record cannot read (`correction_unreadable`: quarantined,
 *  or a harmed list that is not a list) no confession can clear, and a
 *  confession whose harmed set cannot be read (`reach_unreadable`) names no
 *  person to reach. They take the stage-neutral line, the 409's own clause.
 *  (Round 5, door 5060 r4 A3: for a harmed field that is not a list, the
 *  record cannot say the correction names anyone at all. The noun "harm"
 *  follows the read's conservative classing, which holds such a row as a
 *  harm correction (`notify/correction.py::correction_holds`' docstring,
 *  `correction.py:337-339`, and its `CASE … ELSE true` arms);
 *  `issue_correction` always writes a list, so only a row that writer did
 *  not produce has this shape.) */
const UNSTAGED = new Set(['correction_unreadable', 'reach_unreadable'])
// 2026-10-13, TERM-1 round 7 (door 5084 r4 A6): "names no person to reach"
// above is stale for a TIED `reach_unreadable` since round 6 — its
// correction's own harmed list is the set, and the read counts those
// people. The neutral line still fits both: the record cannot say who was
// reached, so it says only that the correction is not yet made right.
/** ROUND 6 (item 42, decided by the hand under ruling 265): the three words
 *  whose people the machine never tasks, each given its performer — a seat
 *  opens their last inch (`POST /notices/{id}/last-inch/{word}`) and walks
 *  each person on the escalations surface. `last_inch_open` and `unreached`
 *  already have one (the escalations resolve; the sweep's clock). */
const LAST_INCH = new Set(['never_sent', 'no_last_inch', 'reach_unreadable'])
// 2026-10-13, round 7 (door 5084 r4 B1): the store now seals only a reason
// 0094 rules and that is true of the person, and refuses otherwise — for
// these words' usual shapes it refuses until the founder rules the reason
// vocabulary, and the refusal renders in the row.
// 2026-10-13, round 8: he ruled (ruling 273). Every task the act opens is
// sealed `opened_on_request` (0129), so the store no longer refuses these
// words' shapes; the line above is true of the hours between.
/** ROUND 7 (door 5084 r4 B2): which hold each act row answers, so two rows
 *  differ. Build-authored, DRAFT under ruling 259's class 3, rendered only
 *  inside the marked row. ponytail: two confessions holding the SAME word
 *  still read alike; a per-confession label waits on a word for one. */
const LAST_INCH_WHICH: Record<string, string> = {
  never_sent: 'For the people whose notice was withdrawn before it was sent.',
  no_last_inch: 'For the people with no delivery of this notice on record.',
  reach_unreadable: 'For the people the correction names; the record cannot '
    + 'say whether they were reached.',
}
/** The ride-back ask (2026-09-30; the founder's rulings 134–137) — the
 *  card's newest ask in raw row codes, `holds.py`'s `RideBackHold`. Not
 *  rendered (no sentence for it is seated); read only so the calm cannot
 *  speak over an ask that holds the card. */
export type RideBackHold = {
  ask_id: string
  state: string
  answer: string | null
  why: string | null
  unsent_until: string | null
  window_ends_at: string | null
}
export type CardHolds = {
  card_id: string
  overlay: string
  live_overlays: string[]
  unserved: AudienceHold[]
  in_flight: NoticeHold[]
  open_tasks: TaskHold[]
  // The read's fifth and sixth lists (U11i; ruling 118), always served
  // (`holds.py`'s defaults are `[]`). Each silences the calm when it holds;
  // since TERM-1 the fifth is SAID in one DRAFT line (below), and the sixth
  // is not rendered.
  correction_holds: CorrectionHold[]
  rest_holds: RestHold[]
  // The seventh (2026-09-30), always served (`holds.py`'s default is
  // `[]`); optional here only so a read from before it still types.
  ride_back?: RideBackHold[]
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

/** THE CEREMONY, SHARED BY THIS LANE'S FOUR ACTS — §7.5 exactly, the
 *  `SignPanel` / `ResolveAct` / `Dispatch.tsx` precedent: pointer-hold or
 *  Space-hold and NEVER Enter, an early release committing nothing, the
 *  900ms ink ring on the fill face, the `.fill small` accountability line
 *  naming the human, the weight-note beside it. One local component so a
 *  second dialect of the hold is impossible on this surface. */
function HoldToSign(
  { ready, label, small, weightId, onCommit, children }:
  { ready: boolean; label: string; small: string; weightId: string
    onCommit: () => void; children: React.ReactNode },
) {
  const [holding, setHolding] = useState(false)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    setHolding(false)
  }, [])
  useEffect(() => stop, [stop])
  const commit = () => {
    stop()
    onCommit()
  }
  function start() {
    if (!ready || timer.current !== null) return
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
  }
  return (
    <div className="actrow">
      <button
        type="button"
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready}
        aria-describedby={weightId}
        // POINTER-HOLD OR SPACE-HOLD, NEVER ENTER (§7.5's keyboard law): an
        // act on the record must not land on a keypress that happens to be
        // where the focus was. Enter is swallowed.
        onPointerDown={start}
        onPointerUp={stop}
        onPointerLeave={stop}
        onPointerCancel={stop}
        onKeyDown={(ev) => {
          if (ev.key === 'Enter') ev.preventDefault()
          if (ev.key === ' ' && !ev.repeat) { ev.preventDefault(); start() }
        }}
        onKeyUp={(ev) => { if (ev.key === ' ') stop() }}
        onBlur={stop}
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
    </div>
  )
}

/** One act's POST, the siblings' wire shape: the server's own `detail`
 *  surfaced whole (§7.3 — never narrowed), a machine fallback only when a
 *  response carries no sentence at all (⚑ build-authored fallbacks). */
async function post(url: string, body: unknown, fallback: string) {
  const r = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!r.ok) {
    const parsed = await r.json().catch(() => null)
    // A validation 422's detail is a LIST, not a sentence — only a string
    // detail is the server's own words; anything else earns the fallback.
    const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
    throw new Error(detail || `${fallback} (${r.status})`)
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
  { id, url, well, label, small, lead, meta, seat, onActed }:
  { id: string; url: string; well: string; label: string; small: string
    lead: React.ReactNode; meta: string; seat: Seat
    onActed: () => void },
) {
  const [reason, setReason] = useState('')
  const [sending, setSending] = useState(false)
  const [refused, setRefused] = useState<string | null>(null)
  const ready = hasVisibleCharacter(reason) && !sending
  async function commit() {
    setSending(true)
    setRefused(null)
    try {
      // The reason is the body's ONE fact — the human is the session's
      // witnessed operator, and every one of these bodies FORBIDS extras.
      await post(url, { reason }, 'the act was refused')
      onActed()
    } catch (err) {
      setRefused((err as Error).message)
    } finally {
      setSending(false)
    }
  }
  return (
    <div className="escact">
      {/* ⚑ the reason well's question, the A43 ask-class shape. */}
      <label className="reasonlabel" htmlFor={`hold-${id}`}>{well}</label>
      <input
        id={`hold-${id}`}
        className="reasonin"
        value={reason}
        disabled={sending}
        onChange={(ev) => setReason(ev.target.value)}
      />
      <HoldToSign
        ready={ready}
        label={label}
        small={`${small} by ${seat.display_name} · reason required · sealed`}
        weightId={`weight-${id}`}
        onCommit={commit}
      >
        <p className="wnote" id={`weight-${id}`}>
          <b>{lead}</b>{' '}
          The hold is the weight.
          <span className="wmeta">{meta}</span>
        </p>
      </HoldToSign>
      {refused && (
        // §7.3 / DON'T 2 — amber ATTENTION carrying the server's sentence,
        // never alarm, and the row STAYS OPEN: a refused act must leave the
        // hold exactly where it was.
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

/** HOLD 1 · THE EMERGENCY OVERLAY (§5.8, M5a's ruling ④). The machine's
 *  half advances `engaged` to `contact attempted` when the deflection is
 *  actually rendered to the person; THIS is the human's half — a named
 *  operator acknowledging the person reached the emergency channel. From
 *  `engaged` there is no human act at all and the row says so instead of
 *  offering a ceremony `confirm_handoff`'s CAS would refuse. */
function OverlayRow(
  { cardId, overlay, seat, onActed }:
  { cardId: string; overlay: string; seat: Seat | null; onActed: () => void },
) {
  const releasable = overlay === RELEASABLE_OVERLAY
  return (
    <div className="esc high">
      {/* ⚑ */}
      <div className="esckick">emergency overlay · the hold is live</div>
      <div className="escwho">{overlay}</div>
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
        {releasable
          ? 'the deflection was rendered — a named human confirms the '
            + 'person reached the emergency channel'
          : 'the deflection has not been rendered to the person yet. '
            + 'Nothing here can confirm a handoff that has not been '
            + 'attempted; this row will offer its act once the member '
            + 'surface records the attempt.'}
      </div>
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
  return (
    <div className="esc">
      {/* ⚑ */}
      <div className="esckick">
        {live
          ? 'obligation · a notice is standing to these people'
          : 'obligation · a notice is still owed'}
      </div>
      <div className="escwho">{`audience ${a.audience_idx}`}</div>
      {/* ⚑ */}
      <div className="escmeta">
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

/** HOLD 3 · THE LIVE NOTICE (§5.9: an in-flight notice blocks the quiet
 *  exits). Only `notice_active` has a human ending here; the other two
 *  in-flight states are answered elsewhere and the row says which. */
function NoticeRow(
  { n, seat, onActed }:
  { n: NoticeHold; seat: Seat | null; onActed: () => void },
) {
  const resolvable = n.state === RESOLVABLE_NOTICE
  return (
    <div className="esc">
      {/* ⚑ */}
      <div className="esckick">notice · still in flight</div>
      <div className="escwho">{n.state}</div>
      <div className="escmeta">
        <span className="mono">{n.notice_id}</span>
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
      </div>
      {resolvable && (seat
        ? (
          <ReleaseAct
            id={`notice-${n.notice_id}`}
            url={`/api/console/notices/${n.notice_id}/resolve`}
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

/** HOLD 4 · THE OPEN CLOCK (floor 4, 0115's `stale_blocks_terminals`). The
 *  sweep noticed silence on this card and a named human must answer it — a
 *  quiet veto may not be buried by closing the card over it. */
function TaskRow(
  { t, seat, onActed }:
  { t: TaskHold; seat: Seat | null; onActed: () => void },
) {
  return (
    <div className="esc">
      {/* ⚑ */}
      <div className="esckick">escalation · the clock noticed silence</div>
      <div className="escwho">{t.kind}</div>
      <div className="escmeta">
        <span className="mono">{t.task_id}</span>
        {' · open '}
        <span className="mono">{age(t.opened_at)}</span>
      </div>
      {seat
        ? (
          <ReleaseAct
            id={`task-${t.task_id}`}
            url={`/api/console/stale/${t.task_id}/resolve`}
            well="What you did about the silence, in your words"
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

export function Holds(
  { cardId, seat = null }: { cardId: string; seat?: Seat | null },
) {
  const [data, setData] = useState<CardHolds | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  // A RE-READ AFTER EVERY ACT, not a local state patch (the siblings'
  // precedent): what the surface then shows is the RECORD's answer to what
  // still holds, read back from the wire.
  const [acted, setActed] = useState(0)
  const onActed = useCallback(() => setActed((n) => n + 1), [])

  useEffect(() => {
    let live = true
    // Cleared before the re-read so an act that lands and a re-read that
    // then FAILS cannot render the old holds beside an admission that they
    // could not be read.
    setData(null)
    setRefused(null)
    fetch(`/api/console/cards/${cardId}/holds`)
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
        const h = got as CardHolds
        if (h && typeof h.overlay === 'string'
            && Array.isArray(h.live_overlays)
            && Array.isArray(h.unserved) && Array.isArray(h.in_flight)
            && Array.isArray(h.open_tasks)
            && Array.isArray(h.correction_holds)
            // each item is read (`reason`, TERM-1), so each item is checked
            // (door 5060 A6): a non-object is admitted amber, never thrown
            && h.correction_holds.every((c) => c !== null
              && typeof c === 'object' && typeof c.reason === 'string')
            && Array.isArray(h.rest_holds)
            && (h.ride_back === undefined || Array.isArray(h.ride_back))) {
          setData(h)
        } else {
          // ⚑
          setRefused('the read answered with no record')
        }
      })
      .catch((err: Error) => { if (live) setRefused(err.message) })
    return () => { live = false }
  }, [cardId, acted])

  // LOADING IS NOTHING (§7.2, DON'T 10) — the shell is painted and this
  // materializes when the read lands. No spinner, no skeleton.
  if (!data && !refused) return null

  // THE OVERLAY IS A HOLD ONLY WHEN THE STATESPEC SAYS SO, and the read
  // carries that set so this file keeps no copy of `OVERLAY_LIVE`.
  const overlayHolds = data !== null
    && data.live_overlays.includes(data.overlay)
  // AND NOTHING HOLDS ITS REST OR ITS RETURN (door 4613 A1): a card the
  // terminal organ holds at `rest` (ruling 118), or a reopened card whose
  // return is held, reads four clauses clear. This surface renders the rest
  // list not at all — its sentences are his to seat — so it stays SILENT
  // there, never calm; the correction list it says in DRAFT lines, by the
  // stage each hold stands in (TERM-1, below).
  const clear = data !== null && !overlayHolds
    && data.unserved.length === 0 && data.in_flight.length === 0
    && data.open_tasks.length === 0
    && data.rest_holds.length === 0
    && data.correction_holds.length === 0
    // AND NO RIDE-BACK ASK (2026-09-30): an ask holds the card's
    // attestation, and its words are unseated — silent, never calm.
    && !data.ride_back?.length
  // TERM-1 round 3: the stage each correction hold stands in.
  const confessing = data !== null && data.correction_holds.some(
    (h) => CONFESSION_STAGE.has(h.reason)
      && (h.reason !== 'awaiting_confession' || !!h.correction_event_id))
  const reaching = data !== null
    && data.correction_holds.some((h) => REACH_STAGE.has(h.reason))
  const unstaged = data !== null
    && data.correction_holds.some((h) => UNSTAGED.has(h.reason))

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
                      seat={seat} onActed={onActed} />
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
            <NoticeRow key={n.notice_id} n={n} seat={seat}
                       onActed={onActed} />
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

      {/* TERM-1 (2026-10-12; doors 5060 and 5061 A4): since TERM-1 the
          terminal organ holds a card on a correction nobody has confessed,
          on any base, and this panel was silent there — never calm, never
          saying why. A line now says it, by STAGE (round 3): the
          confession not yet ended, or a harmed person not yet reached, or
          (round 4, door 5084 B1/B2) neither stage true — no id, no person,
          no count. ~~in this screen's own kicker face~~ **In the sibling
          rows' face (round 4, door 5084 A1): a human sentence is never
          uppercased (DESIGN.md §3.2, §3.1 L5), so each line is a
          `div.escmeta` in an `.esc` row and the mark a `p.exportnote`, as
          `Ledger.tsx` wears it.** ~~Each is build-authored and DRAFT under
          ruling 147 until he locks or strikes it~~ **The founder LOCKED the
          three lines as rendered (ruling 267, 2026-10-13), so they carry no
          DRAFT mark; they are carried for his paste into the sentences
          sheet in `exchange/SHEET-DRAFTS.md` (the sheet is his and is not
          edited here).** A card going back to triage, or
          reopened with no correction yet, says nothing: silent, never
          calm. */}
      {(confessing || reaching || unstaged) && (
        <div className="card esccard">
          <div className="esc">
            {confessing && (
              <div className="escmeta">
                A harm correction on this card waits for its confession.
              </div>
            )}
            {reaching && (
              <div className="escmeta">
                A harm correction on this card waits for a person to be
                reached.
              </div>
            )}
            {unstaged && (
              <div className="escmeta">
                A harm correction on this card is not yet made right.
              </div>
            )}
          </div>
          {/* ROUND 6 — THE LAST INCH, OPENED BY A SEAT (item 42; ruling
              265). One act per reach-stage hold the machine never tasks,
              on its confession's notice. Its words are build-authored and
              DRAFT under ruling 259's class 3, so its row carries the mark;
              the three seated lines above do not (ruling 267). */}
          {/* ROUND 7: rows only where someone stands behind the hold
              (door 5084 r4 A5) — an untied `reach_unreadable` counts 0
              and the store would refuse the act. (Round 8: `||`, never
              the nullish operator — on a console surface that operator
              is a lexicon fallback, `test_console_lexicon`'s one-home
              law.) */}
          {data !== null && data.correction_holds
            .filter((h) => LAST_INCH.has(h.reason) && !!h.notice_id
                    && (h.people || 0) > 0)
            .map((h) => (
              <div className="esc" key={`${h.notice_id}-${h.reason}`}>
                <div className="escmeta">{LAST_INCH_WHICH[h.reason]}</div>
                {seat
                  ? (
                    <ReleaseAct
                      id={`lastinch-${h.notice_id}-${h.reason}`}
                      url={`/api/console/notices/${h.notice_id}`
                           + `/last-inch/${h.reason}`}
                      well="Why you will walk to these people, in your words"
                      label="Hold to open the last inch"
                      small="opened"
                      lead="Opens one task for each person this hold stands on."
                      meta="the record keeps your name and your sentence"
                      seat={seat}
                      onActed={onActed}
                    />
                  )
                  : <Unsigned act="open the last inch" />}
                <p className="exportnote">DRAFT, not locked</p>
              </div>
            ))}
        </div>
      )}
    </section>
  )
}
