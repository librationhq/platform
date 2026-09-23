import { createContext, useContext, useEffect, useLayoutEffect, useRef, useState } from 'react'

import type {SessionBoundary} from './consoleSession'
import { Entry } from './Entry'
import { sentence } from './lexicon'
import { ReviewConfirm } from './ReviewConfirm'
import { isActionRefusal } from './actionResponse'
import type { ConfirmationResult } from './ReviewConfirm'
import { actorValues, copyActor, validSeat, validReason, noticeRevision, noticeTerms,
  prepare, finalBody, completion, parseNotices, refusalBody, REFUSAL_STATUSES,
  CHANGED, UNKNOWN, SESSION_REQUIRED, PRIOR_ATTEMPT } from './noticeReview'
import type { Seat, NoticeAct, NoticeReview, Proposal } from './noticeReview'

// THE CASE-ROOM — SCREEN 3, the notice/case READ half (DESIGN.md §5.6).
//
// PILOT ARC A · phase 2b. The case read arrives from
// `GET /api/console/cards/{id}/notices` remains a public read. Approval and
// refusal each prepare an authenticated server review before a distinct native
// confirmation. Their exact reasons and named actors bind separate commitments.
// The case-scoped attempt ledger lasts only while this CaseRoom is mounted;
// cross-shell/reload reconciliation is a separate unfinished dependency. The grave
// acts beyond approval and refusal are still owed here, and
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
//  - **Suppression and failure fates** — suppression has several recorded
//    causes (◦, amber). A failed state (✕, INK) alone proves neither carrier
//    fault nor non-receipt. It has its own neutral status row, including
//    when an older server still classifies it as did_not_go.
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
  /** Absent/null on older reads; never interpreted as zero suppressed rows.
   * Future cause codes render as unavailable, never as unreviewed prose. */
  suppression_causes?: { cause: string; count: number }[] | null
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
}
export type CardNotices = { card_id: string; notices: CardNotice[] }

export type { Seat } from './noticeReview'

/** 24-hour local clock — the same shape `Ledger.tsx` uses, kept local rather
 *  than imported: a component reaching into another component's private
 *  helper is the coupling the house declines (`ConsoleShell.test.tsx`). */
function clock(iso: string | null): string {
  if (!iso) return ''
  const d = new Date(iso)
  return Number.isNaN(d.getTime()) ? '' : d.toTimeString().slice(0, 5)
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
  const attn = n.harm_correction
    || n.urgency === 'urgent' || n.urgency === 'critical'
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
function chan(channel: string): string {
  return sentence(`channel:${channel}`) ?? channel
}

/** Known cause sentences speak only for their own recorded counts. Unknown
 * codes coalesce without exposing their raw values or inventing a cause. */
function suppressionFates(d: DeliveryRung) {
  const counts = new Map<string, number>()
  for (const c of d.suppression_causes ?? [{ cause: 'unavailable', count: d.count }]) {
    const cause = sentence(`delivery-cause:${c.cause}`) === null ? 'unavailable' : c.cause
    counts.set(cause, (counts.get(cause) ?? 0) + c.count)
  }
  return [...counts].map(([cause, count]) => ({ cause, count,
    said: sentence(`delivery-cause:${cause}`) ?? d.state }))
}

/** The delivery-honesty panel (§5.6 L399-403) — a required fixture of any
 *  surface that sends. */
function Delivery({ n }: { n: CardNotice }) {
  const failures = n.deliveries.filter((d) => d.state === 'failed')
  const rungs = n.deliveries.filter((d) => d.state !== 'failed' && d.honesty !== 'did_not_go')
  const fates = n.deliveries.filter((d) => d.state !== 'failed' && d.honesty === 'did_not_go')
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
      {failures.map((d) => (
        <div className="fate gone" key={`${d.channel}-${d.state}`}>
          <b>✕</b>{' '}
          {`${d.count} ${chan(d.channel)} · ${sentence('delivery-status:failed') ?? d.state}`}
        </div>
      ))}
      {fates.flatMap((d) => {
        const held = d.state === 'endpoint_suppressed'
        // State alone establishes no texted STOP. Unknown future fates retain
        // their raw state; known failed rows use the separate status above.
        const rows = held ? suppressionFates(d)
          : [{ cause: 'state', count: d.count, said: d.state }]
        return rows.map(({ cause, count, said }) => (
          <div className={`fate ${held ? 'held' : 'gone'}`}
               key={`${d.channel}-${d.state}-${cause}`}>
            {/* DON'T 5 — never a bare mark: the reason travels with it. The
                MARK stays gated on the raw wire word: the register is the
                state's, and a sentence must never be able to move it.
                A44 delivery:fate · A44-RAT 2026-08-16 */}
            <b>{held ? '◦' : '✕'}</b>{' '}
            {`${count} ${chan(d.channel)} · `}
            {said}
          </div>
        ))
      })}
      {/* §5.6's WITHHELD variant, on the audience: the operator sees the
          fates, never the people.
          **THE NOUN IS RIGHT, AND THE REGISTER WAS THE THING BEHIND** (A44
          row 1, `A44-RAT 2026-08-16`). His drawn pair at L383-384 says
          *Reporter* — and it is drawn for the case-room's INCIDENT-EVIDENCE
          column, whose siblings are reports. This entry sits at the foot of
          the DELIVERY LADDER, whose rungs are `(channel, state) → count`, so
          what is withheld here is the people the notice was SENT TO. The
          build's sentence is supported by the aggregate result: `_DELIVERIES`
          (`console/notice_read.py`) returns no `recipient_ref`, `endpoint`,
          or `page_token`. Internal cause matching uses recipient_ref, but
          only counts and bounded cause codes leave the statement. The drawn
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

// Q6 replaces the duration requirement; the original source and its timer
// witnesses remain in the frozen input manifest. No approval/send authority
// or refusal-state expansion is introduced by this interaction.
const APPROVABLE = ['draft', 'pending_approval']
const REFUSABLE = APPROVABLE
type Visit = { identity: string; cardId: string; version: number; revoked: boolean }
type Attempt = { token: number; noticeId: string; tenantId: string; cardId: string;
  visit: Visit; act: NoticeAct; context: string; rowGeneration: number; kind: 'pending' | ConfirmationResult['kind']; message: string }
type Ledger = {
  visit: Visit; records: Attempt[]; revoke: (visit: Visit) => void;
  begin: (review: NoticeReview, act: NoticeAct) => number | null;
  finish: (token: number, outcome: ConfirmationResult, detached: boolean) => void
}
const Attempts = createContext<Ledger | null>(null)
const identityOf = (s: Seat | null) => JSON.stringify(s ? actorValues(s) : null)
function reviewContext(review: NoticeReview) {
  const n = noticeTerms(review)
  return `${review.format === 'notice-approval-action-review/v1' ? 'Notice approval' : 'Notice refusal'} · notice ${n.notice_id} · card ${n.card_id} · reviewed actor ${review.actor.display_name} (${review.actor.handle}).`
}

function DraftWords({ w }: { w: NoticeWords }) {
  return w.body !== null ? <div className="well draftwell">“{w.body}”</div>
    : <p className="terms"><b className="warn">{w.refusal}</b></p>
}
function AudienceTerms({ count, expiry }: { count: number | null; expiry: string | null }) {
  return <p className="terms">{count === null ? <b className="warn">
    no sealed assessment in this notice’s lineage — the consequence cannot be stated,
    so this notice cannot be signed here
  </b> : <><b>{count}</b>{count === 1 ? ' person' : ' people'} in the bound audience ·
    {expiry ? ` valid until ${clock(expiry)}` : ' no expiry set yet'}</>}</p>
}
function ReviewFacts({ r }: { r: NoticeReview }) {
  const n = noticeTerms(r)
  return <>
    <dl className="contactreview">
      <dt>Notice</dt><dd className="mono">{n.notice_id}</dd>
      <dt>Card</dt><dd className="mono">{n.card_id}</dd>
      <dt>State</dt><dd>{sentence(`notice_state:${n.state}`) ?? n.state}</dd>
      <dt>Notice owner</dt><dd>{n.owner_ref}</dd>
      <dt>Urgency</dt><dd>{n.urgency ?? 'None recorded'}</dd>
      <dt>Safety adjacent</dt><dd>{n.safety_adjacent ? 'Yes' : 'No'}</dd>
      <dt>Harm correction</dt><dd>{n.harm_correction ? 'Yes' : 'No'}</dd>
      <dt>Expiry</dt><dd>{n.expiry ?? 'None recorded'}</dd>
      {n.correction_event_id && <><dt>Correction event</dt><dd className="mono">{n.correction_event_id}</dd></>}
      <dt>Acting operator</dt><dd>{r.actor.display_name} ({r.actor.handle})</dd>
      <dt>Seat</dt><dd>{r.actor.seat}</dd>
      <dt>{r.format === 'notice-refusal-review/v1' ? 'Reason to be recorded' : 'Your reason'}</dt>
      <dd className="reasonin">{r.format === 'notice-refusal-review/v1' ? r.recorded_reason : r.reason}</dd>
    </dl>
    {r.format === 'notice-approval-action-review/v1' ? <>
      <DraftWords w={{ source: 'notice_columns', body: r.approval.view.rendered_body,
        refusal: null, instruction: r.approval.view.instruction }} />
      <AudienceTerms count={r.approval.view.recipient_count} expiry={r.approval.expiry} />
      <details className="terms">
        {/* COPY review:summary / attribution / limit · D10-RAT 2026-09-14 */}
        <summary>Audience summary</summary>
        <p>Notice owner: {r.approval.owner_ref}. Criteria version: {r.approval.view.criteria_version}.</p>
        <p>This view does not show restricted audience details.</p>
      </details>
      <p className="wnote"><b>{r.approval.view.recipient_count}
        {r.approval.view.recipient_count === 1 ? ' person' : ' people'} in the bound audience.</b>
        <span className="wmeta">a to-be-reached count — the audience this signature binds, never a delivery</span>
      </p>
    </> : <>
      <DraftWords w={r.words} />
      <p className="terms">A refusal ends this notice. It can never be signed or sent afterwards.</p>
      <p className="wnote"><b>Nobody is reached.</b>
        <span className="wmeta">your reason will be recorded under your name — nothing carries it to the drafter</span>
      </p>
    </>}
  </>
}

function NoticeAction({ n, cardId, seat, act, ownToken }: {
  n: CardNotice; cardId: string; seat: Seat; act: NoticeAct;
  ownToken: { current: number | null }
}) {
  const ledger = useContext(Attempts)!
  const [reason, setReason] = useState('')
  const reasonInput = useRef<HTMLInputElement>(null)
  const mounted = useRef(true)
  useEffect(() => { mounted.current = true; return () => { mounted.current = false } }, [])
  const prior = ledger.records.find(r => r.noticeId === n.notice_id)
  const blocked = !!prior && prior.kind !== 'refused'
    && (prior.token !== ownToken.current || prior.act !== act)
  const proposal: Proposal = Object.freeze({ act, cardId, noticeId: n.notice_id,
    actor: copyActor(seat), reason })
  const revision = JSON.stringify([act, cardId, noticeRevision(n), actorValues(seat), reason])
  const approving = act === 'approve'
  const ready = !blocked && validReason(reason) && (approving
    ? n.recipient_count !== null && n.words.body !== null : true)
  async function send(r: NoticeReview): Promise<ConfirmationResult> {
    let response: Response
    try {
      response = await fetch(`/api/console/notices/${noticeTerms(r).notice_id}/${act}`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(finalBody(r)),
      })
    } catch { return { kind: 'uncertain', message: UNKNOWN } }
    if (response.status === 401) ledger.revoke(ledger.visit)
    const body: unknown = await response.json().catch(() => null)
    if (!response.ok) {
      if (!REFUSAL_STATUSES.includes(response.status) || !isActionRefusal(response.status, body)) return { kind: 'uncertain', message: UNKNOWN }
      return { kind: 'refused', message: typeof body.detail === 'string' ? body.detail
        : approving ? `the approval was refused (${response.status})` : `the refusal was refused (${response.status})` }
    }
    const message = completion(body, r)
    return message ? { kind: 'completed', message } : { kind: 'uncertain', message: UNKNOWN }
  }
  async function confirm(r: NoticeReview): Promise<ConfirmationResult> {
    const token = ledger.begin(r, act)
    if (token === null) return { kind: 'uncertain', message: PRIOR_ATTEMPT }
    ownToken.current = token
    const outcome = await send(r)
    ledger.finish(token, outcome, !mounted.current)
    return { ...outcome, message: `${reviewContext(r)} ${outcome.message}` }
  }
  return <div className={`theact${approving ? '' : ' refuseact'}`}>
    <ReviewConfirm proposal={proposal} revision={revision} ready={ready}
      openLabel={approving ? 'Review notice approval' : 'Review notice refusal'}
      confirmLabel={approving ? 'Approve this notice' : 'Refuse this notice'}
      editFocusRef={reasonInput} onCancel={() => setReason('')}
      prepareReview={p => prepare(p, () => ledger.revoke(ledger.visit))}
      onConfirm={confirm} renderReview={r => <ReviewFacts r={r} />}
      confirmDetails={r => <>Acting as {r.actor.display_name} · reason required</>}
      changedMessage={CHANGED} uncertainMessage={UNKNOWN}
      preparingMessage={approving ? 'The notice approval review is being prepared.' : 'The notice refusal review is being prepared.'}
      pendingMessage={prior?.token === ownToken.current && prior.act === act
        ? `${prior.context} ${prior.message}`
        : approving ? 'The notice approval request is in progress.' : 'The notice refusal request is in progress.'}
      editing={<>
        {approving && <Kicker n={n} />}
        <h4>{approving ? 'Approve this notice' : 'Refuse this notice'}</h4>
        {approving ? <><DraftWords w={n.words} /><AudienceTerms count={n.recipient_count} expiry={n.expiry} />
          <p className="termsmeta">cap · channel order withheld from this read — not yet on the wire</p></>
          : <p className="terms">A refusal ends this notice. It can never be signed or sent afterwards.</p>}
        <label className="reasonlabel" htmlFor={`${act}-${n.notice_id}`}>
          {approving ? 'Why this notice, in your words' : 'Why you are refusing, in your words'}
        </label>
        <input ref={reasonInput} id={`${act}-${n.notice_id}`} className="reasonin" value={reason}
          disabled={!!prior && prior.kind !== 'refused'} onChange={e => setReason(e.target.value)} />
      </>} />
  </div>
}

function NoticeActions({ n, cardId, seat, statusRef }: {
  n: CardNotice; cardId: string; seat: Seat | null;
  statusRef: (token: number, node: HTMLParagraphElement | null) => void
}) {
  const ledger = useContext(Attempts)!
  const ownToken = useRef<number | null>(null)
  const prior = ledger.records.find(r => r.noticeId === n.notice_id)
  if (seat && prior && prior.kind !== 'refused' && prior.token !== ownToken.current) {
    return <p className="refused" role="status" tabIndex={-1} ref={node => statusRef(prior.token, node)}>
      {prior.visit === ledger.visit && <span className="wmeta">{prior.context}</span>}
      {prior.visit === ledger.visit ? prior.message : PRIOR_ATTEMPT}
    </p>
  }
  if (!seat) return <>
    <div className="theact"><Kicker n={n} /><h4>Approve this notice</h4>
      <DraftWords w={n.words} /><AudienceTerms count={n.recipient_count} expiry={n.expiry} />
      <p className="unsigned">Asking is free; acting signs your name. Sign in to approve this notice.</p>
    </div>
    <div className="theact refuseact"><h4>Refuse this notice</h4>
      <p className="terms">A refusal ends this notice. It can never be signed or sent afterwards.</p>
      <p className="unsigned">Asking is free; acting signs your name. Sign in to refuse this notice.</p>
    </div>
  </>
  return <><NoticeAction n={n} cardId={cardId} seat={seat} act="approve" ownToken={ownToken} />
    <NoticeAction n={n} cardId={cardId} seat={seat} act="reject" ownToken={ownToken} /></>
}

export function CaseRoom({ cardId, seat: suppliedSeat = null, sessionVersion = 0, onUnauthorized }: { cardId: string; seat?: Seat | null } & SessionBoundary) {
  const seat = validSeat(suppliedSeat) ? suppliedSeat : null
  const identity = identityOf(seat)
  const visitRef = useRef<Visit>({ identity, cardId, version: sessionVersion, revoked: false })
  if (visitRef.current.identity !== identity || visitRef.current.cardId !== cardId || visitRef.current.version !== sessionVersion) {
    visitRef.current = { identity, cardId, version: sessionVersion, revoked: false }
  }
  const visit = visitRef.current
  type Read = { visit: Visit | null; data: CardNotices | null; error: string | null; state: 'loading' | 'done' | 'failed' }
  const [read, setRead] = useState<Read>({ visit: null, data: null, error: null, state: 'loading' })
  const [generation, setGeneration] = useState(0), [records, setRecords] = useState<Attempt[]>([])
  const readVisit = useRef<Visit | null>(null), recordsRef = useRef<Attempt[]>([]), nextToken = useRef(0)
  const alive = useRef(true), focusToken = useRef<number | null>(null)
  const statusRefs = useRef(new Map<number, HTMLParagraphElement>())
  const sessionStatus = useRef<HTMLParagraphElement>(null)
  const surface = useRef<HTMLElement>(null), removedFocus = useRef<Element | null>(null)
  const materializedVisit = useRef<Visit | null>(null)
  useEffect(() => { alive.current = true; return () => { alive.current = false } }, [])
  function current(origin: Visit) { return alive.current && visitRef.current === origin }
  function publish(next: Attempt[]) { recordsRef.current = next; if (alive.current) setRecords(next) }
  function revoke(origin: Visit) {
    if (!current(origin) || origin.revoked) return
    removedFocus.current = surface.current?.contains(document.activeElement) ? document.activeElement : null
    const revoked = { ...origin, revoked: true }
    visitRef.current = revoked; readVisit.current = null; focusToken.current = null
    setRead({ visit: revoked, data: null, error: null, state: 'failed' })
    onUnauthorized?.()
    // No automatic GET requalifies an acting session. The new visit is
    // revoked; explicit public rereading remains possible below.
  }
  const activeRecords = records.filter(r => r.tenantId === seat?.tenant_id && r.cardId === cardId)
  const ledger: Ledger = { visit, records: activeRecords, revoke,
    begin(review, act) {
      const n = noticeTerms(review)
      if (!current(visit) || visit.revoked || readVisit.current !== visit
        || n.card_id !== cardId || identityOf(review.actor) !== visit.identity
        || recordsRef.current.some(r => r.tenantId === n.tenant_id && r.noticeId === n.notice_id && r.kind !== 'refused')) return null
      const token = ++nextToken.current
      // Copy only attribution from the accepted immutable review. The full
      // audience/words artifact is not retained in this parent ledger.
      const context = reviewContext(review)
      const message = act === 'approve' ? 'The notice approval request is in progress.' : 'The notice refusal request is in progress.'
      publish([...recordsRef.current.filter(r => !(r.tenantId === n.tenant_id && r.noticeId === n.notice_id)),
        { token, noticeId: n.notice_id, tenantId: n.tenant_id, cardId, visit, act, context, rowGeneration: generation, kind: 'pending', message }])
      return token
    },
    finish(token, outcome, detached) {
      const original = recordsRef.current.find(r => r.token === token && r.kind === 'pending')
      if (!alive.current || !original) return
      const foreground = current(original.visit) && !original.visit.revoked
      publish(recordsRef.current.map(r => r.token === token ? { ...r, ...outcome } : r))
      if (foreground && (outcome.kind === 'completed' || detached)) focusToken.current = token
      if (foreground && outcome.kind === 'completed') {
        setRead({ visit, data: null, error: null, state: 'loading' })
        setGeneration(n => n + 1)
      }
    },
  }
  useLayoutEffect(() => {
    const prior = removedFocus.current; removedFocus.current = null
    if (visit.revoked && prior && !prior.isConnected && document.activeElement === document.body) sessionStatus.current?.focus()
  }, [visit])
  useLayoutEffect(() => {
    if (visit.revoked || focusToken.current === null) return
    const record = recordsRef.current.find(r => r.token === focusToken.current)
    if (!record || record.visit !== visit) { focusToken.current = null; return }
    // One committed result gets one focus request. A missing target must
    // never leave a request armed for an unrelated later read.
    focusToken.current = null
    statusRefs.current.get(record.token)?.focus()
  }, [visit, records, read])
  useEffect(() => {
    if (visit.revoked && generation === 0) return
    let live = true
    // Revocation changes the visit but does not itself authorize a reread.
    if (visit.revoked && read.visit === visit && read.state === 'failed' && read.error === null) return
    setRead({ visit, data: null, error: null, state: 'loading' })
    fetch(`/api/console/cards/${cardId}/notices`).then(async response => {
      if (!live || !current(visit)) return
      if (response.status === 401) {
        if (!visit.revoked) revoke(visit)
        else setRead({ visit, data: null, error: SESSION_REQUIRED, state: 'failed' })
        return
      }
      const body: unknown = await response.json().catch(() => null)
      if (!live || !current(visit)) return
      if (!response.ok) throw new Error(refusalBody(body) && typeof body.detail === 'string'
        ? body.detail : `the read failed (${response.status})`)
      const data = parseNotices(body, cardId)
      if (!data) throw new Error(sentence('case-read:unverified')!)
      readVisit.current = visit
      setRead({ visit, data, error: null, state: 'done' })
    }).catch((error: Error) => {
      if (live && current(visit)) setRead({ visit, data: null, error: error.message, state: 'failed' })
    })
    return () => { live = false }
  }, [cardId, generation, visit])
  // Once this exact visit has committed a surface, retain its reload control
  // through subsequent reads. Initial or replaced visits still materialize only
  // when content arrives; a speculative render cannot claim that it appeared.
  useLayoutEffect(() => {
    if (surface.current) materializedVisit.current = visit
  }, [visit, read, records])
  const data = read.visit === visit ? read.data : null
  const error = read.visit === visit ? read.error : null
  const visibleRecords = !visit.revoked && readVisit.current === visit ? activeRecords : []
  function statusRef(token: number, node: HTMLParagraphElement | null) {
    if (node) statusRefs.current.set(token, node); else statusRefs.current.delete(token)
  }
  if (!data && !error && !visit.revoked && visibleRecords.length === 0 && materializedVisit.current !== visit) return null
  return <Attempts.Provider value={ledger}><section className="caseroom" ref={surface}>
    {visit.revoked && <p className="refused" role="status" tabIndex={-1} ref={sessionStatus}>{SESSION_REQUIRED}</p>}
    {/* A still-mounted action owns its local refusal. After a row remount,
        the parent owns that result while the row offers a fresh review.
        Pending/unknown/completed rows already own their retained status. */}
    {visibleRecords.filter(r => !data?.notices.some(n => n.notice_id === r.noticeId && APPROVABLE.includes(n.state))
      || r.kind === 'refused' && (r.visit !== visit || r.rowGeneration !== generation)).map(r =>
      <p key={r.token} className="refused" role="status" tabIndex={-1} ref={node => statusRef(r.token, node)}>
        {r.visit === visit && <span className="wmeta">{r.context}</span>}
        {r.visit === visit ? r.message : PRIOR_ATTEMPT}{r.visit === visit && r.kind === 'completed' ? read.state === 'loading' ? ' The case read is being refreshed.'
          : read.state === 'failed' ? ' The case read could not be refreshed.' : ' The case read was refreshed.' : ''}
      </p>)}
    {error && <div className="who" role="status"><b>✕ {sentence('case-read:unavailable')}</b>{` — ${error}`}</div>}
    <button type="button" className="ghost" aria-busy={read.visit === visit && read.state === 'loading'} onClick={() => {
      setRead({ visit, data: null, error: null, state: 'loading' }); setGeneration(n => n + 1)
    }}>Reload case</button>
    {data && data.notices.length === 0 && !activeRecords.some(r => r.kind === 'pending' || r.kind === 'uncertain')
      && <p>No notice has been drafted on this card yet.</p>}
    {data?.notices.map(n => <article className="card casenote" key={n.notice_id}>
      <Kicker n={n} /><h3>Notice</h3><Triad n={n} /><Delivery n={n} />
      {n.confession && <ConfessionLine c={n.confession} />}
      {APPROVABLE.includes(n.state) && REFUSABLE.includes(n.state) && <NoticeActions
        key={`${identity}:${cardId}:${visit.revoked}:${generation}:${n.notice_id}`}
        n={n} cardId={cardId} seat={visit.revoked ? null : seat} statusRef={statusRef} />}
    </article>)}
  </section></Attempts.Provider>
}
