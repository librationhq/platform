import { isActionRefusal } from './actionResponse'
import { useCallback, useEffect, useId, useLayoutEffect, useRef, useState } from 'react'
import {validSeat, GUARDED_ADMISSION} from './consoleSession'
import type {SessionBoundary} from './consoleSession'
import { ReviewConfirm } from './ReviewConfirm'
import type { ConfirmationResult } from './ReviewConfirm'

import { sentence } from './lexicon'
import { hasVisibleCharacter } from './reason'

// THE LAST INCH — the OPEN restore-reach tasks a named human must work
// (safety fork #2). An unreached HIGH-NEED person landing LOUDLY on the
// operator's seat, read from `GET /api/console/escalations`
// (`console/escalation_read.py`). Nothing here is a fixture and nothing is
// guessed; every field arrives on the wire from the record the machine wrote.
//
// **NOT A PRETENDED NOC** (canon §8.4: "honest visibility, never a pretended
// NOC"). There is no pager behind this and none is faked — ~~no paging
// channel exists in the repo~~ THE PAGE LANE LANDED 2026-08-28 (paging.py,
// the seam), and the same night his "Both, staged" ruling wired the
// high-need class to it (arm 3 + 0121: the on-call paged at ANY hour —
// the 4AM-council lift, 2026-08-29 — content-minimal; the named-human
// leg staged, ⚑ on sheets/PAGE_LANE.md).
// This surface is the DAYLIGHT watcher and the at-any-hour identity
// surface: a seam-channel page says someone high-need is unreached; this
// screen is where a human sees who.
// The screen says *unreached*; a reader must never take an open task — or
// a page — for someone having been reached.
//
// R4a introduced the named contact claim. R6 replaces its former timed
// activation with server-reviewed context and distinct native confirmation.
// The previous timer implementation remains in version history.
//
// **WHAT THE CEREMONY RECORDS IS A CLAIM, AND THE SURFACE SAYS SO.** No wire
// proves a knock on a door. The operator asserts they reached this person, in
// their own words, with their name on it — presumed, never confirmed (§5.6a,
// DON'T 4), and the weight-note under the button says exactly that rather
// than letting a closed task read as a delivery.
//
// **NO SESSION, NO ACT** (DON'T 11 / §5.9, the approve panel's own law). The
// READ is gated too (R3), so a signed-out browser never reaches a row at all;
// the branch stands anyway because the seat can go while the page is open,
// and a queue that offered an unsigned act would be offering a walk nobody
// could be held to.
//
// **IT NAMES THE PERSON, deliberately, AND THAT IS WHY THE READ IS GATED.**
// A last-inch task is "a task for a named human, never a dashboard number
// nobody works" (§7.3, CONSOLE_VISION.md job 6), and a human cannot work the
// last inch without knowing WHO. The member ref is the only person-data here,
// and it is the machine voice (§3.1, mono). DESIGN.md §11-A26 flagged the
// placement and the founder ruled it 2026-08-12 (R3): the surface STAYS on
// this seat, and `GET /api/console/escalations` alone among the console reads
// answers only to a witnessed session. So a 401 is an ORDINARY answer here —
// handled below as an amber admission, never the calm and never a blank.

/** The wire contract, mirroring `console/escalation_read.py`'s models — typed
 *  so a field the read renames breaks this file rather than blanking the
 *  surface (the fixture-honesty rule `CaseRoom.tsx`/`Ledger.tsx` state). */
export type Escalation = {
  /** WHAT THE RESOLVE ACT IS PERFORMED AGAINST. The row is keyed for React
   *  by (notice, member) — a rendering identity — but the act's identity is
   *  the TASK: the same person unreached again on the same notice is a NEW
   *  task, and the human must close the one they are looking at. */
  task_id: string
  member_ref: string
  notice_id: string
  reason: string
  high_need: boolean
  opened_at: string
  notice_owner_ref: string | null
  notice_urgency: string | null
  notice_harm_correction: boolean | null
  notice_state: string | null
}
export type OpenEscalations = { escalations: Escalation[] }

/** THE ELAPSED AGE — how long this person has waited on the last inch, which
 *  is `opened_at`'s OWN meaning (`escalation_read.py`: "the age a human reads
 *  as how long has this person been waiting"). A bare HH:MM clock is a lie on
 *  a standing seat-scoped queue: a 3-day-old task renders "14:00" and reads
 *  like a time TODAY, so a days-long wait looks minutes old. The age is
 *  computed at render from the REAL recorded `opened_at` — not a fixture and
 *  not invented, a true elapsed since a mark the machine wrote — and coarse on
 *  purpose (largest unit only).
 *
 *  ~~"at day/hour granularity it is right whether read now or five minutes on,
 *  so this surface needs no live tick"~~ — RETIRED 2026-08-21 (the re-door's
 *  escalation R-5), kept rather than deleted because the sentence covered two
 *  of the three rungs and read as if it covered all of them. The rung under an
 *  hour is MINUTES: a `7m` row read five minutes later still says `7m`. What
 *  survives measurement is that the drift is BOUNDED rather than absent —
 *  under an hour it is at most how long this seat has been left open, above it
 *  the coarse unit really does absorb the wait, and no act on this surface is
 *  decided by the number. Whether the minute rung ticks is a drawing decision
 *  and his; docketed, not taken here. Kept local,
 *  the `CaseRoom.tsx`/`Ledger.tsx` precedent (reaching into another's helper is
 *  the coupling the house declines). */
function age(iso: string): string {
  const opened = new Date(iso).getTime()
  if (Number.isNaN(opened)) return ''
  const mins = Math.max(0, Math.floor((Date.now() - opened) / 60000))
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  return `${Math.floor(hours / 24)}d`
}

/** WHO IS AT THE SEAT — the server's own answer (`session/whoami`), passed
 *  down rather than re-fetched: the masthead already asked. Structurally
 *  identical to `CaseRoom.tsx`'s `Seat` and deliberately NOT imported from
 *  it — reaching into a sibling component for a type is the coupling the
 *  house declines (the same call `age()`/`clock()` make one helper over).
 *  All five whoami fields bind the reviewed actor. The resolver recorded
 *  by the server still comes from the witnessed cookie, never this object. */
export type Seat = {
  operator_id: string
  handle: string
  display_name: string
  tenant_id: string
  seat: string
}

/** Server-issued review for this one act. The HMAC stays opaque to the UI;
 * server verification supplies the exact task/context/reason/actor binding. */
type ContactReview = Readonly<{
  task: Readonly<Escalation>
  actor: Readonly<Seat>
  reason: string
  commitment: string
}>
type ContactProposal = Readonly<{
  task: Readonly<Escalation>
  actor: Readonly<Seat>
  reason: string
}>

const REVIEW_UNAVAILABLE = 'The review is unavailable.' // Q2 W6
// Candidate truthful limitation/status copy; two D10 classifications owed.
const CLOSE_UNKNOWN = 'The close request’s outcome is unknown. Check the task’s recorded outcome before taking another action.'
// Routine change/status wording candidate; review its classification with R6.
const REVIEW_CHANGED = 'The proposal changed. Return to editing and review it again.'
const TASK_CHANGED = 'The contact task changed. Reload the last inch before reviewing it again.'
const PRIOR_ATTEMPT = 'A previous request in this campus session still needs its recorded outcome checked.'
// Existing A44 esc:401 admission, shared by all three authenticated routes.
const SESSION_REQUIRED = 'no operator is signed in — the last inch names '
  + 'an unreached person, so it answers only to a witnessed seat'

type ContactAttempt = {
  owner: string
  review: ContactReview
  kind: 'pending' | 'completed' | 'uncertain'
  message: string
  promise: Promise<ConfirmationResult>
}
type RunAttempt = (review: ContactReview, owner: string,
  send: () => Promise<ConfirmationResult>) => Promise<ConfirmationResult>
const attemptKey = (tenant: string, task: string) => `${tenant}:${task}`

function copyTask(e: Escalation): Readonly<Escalation> {
  return Object.freeze({ task_id: e.task_id, member_ref: e.member_ref,
    notice_id: e.notice_id, reason: e.reason, high_need: e.high_need,
    opened_at: e.opened_at, notice_owner_ref: e.notice_owner_ref,
    notice_urgency: e.notice_urgency,
    notice_harm_correction: e.notice_harm_correction, notice_state: e.notice_state })
}
function copyActor(s: Seat): Readonly<Seat> {
  return Object.freeze({ operator_id: s.operator_id, handle: s.handle,
    display_name: s.display_name, tenant_id: s.tenant_id, seat: s.seat })
}
function actorValues(s: Seat) {
  return [s.operator_id, s.handle, s.display_name, s.tenant_id, s.seat]
}
function taskValues(e: Escalation) {
  return [e.task_id, e.member_ref, e.notice_id, e.reason, e.high_need,
    e.opened_at, e.notice_owner_ref, e.notice_urgency,
    e.notice_harm_correction, e.notice_state]
}
function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}
function exactKeys(value: Record<string, unknown>, keys: readonly string[]) {
  return Object.keys(value).length === keys.length
    && keys.every((key) => Object.hasOwn(value, key))
}
function isRecordedTime(value: unknown): value is string {
  if (typeof value !== 'string') return false
  // Python datetime's aware ISO wire: Gregorian year 1–9999, ordinary
  // seconds (no leap-second or 24:00 normalization), at most six fractional
  // digits, and a numeric offset strictly below 24 hours; Z is also accepted.
  // Date.parse silently carries Feb 30 into March, so it cannot validate this.
  const parts = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,6}))?(Z|[+-](\d{2}):(\d{2}))$/.exec(value)
  if (!parts || parts[0].length !== value.length) return false
  const [year, month, day, hour, minute, second] = [1, 2, 3, 4, 5, 6]
    .map((index) => Number(parts[index]))
  if (year < 1 || month < 1 || month > 12 || day < 1
    || hour > 23 || minute > 59 || second > 59) return false
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0)
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
  if (day > days[month - 1]) return false
  return parts[8] === 'Z' || (Number(parts[9]) < 24 && Number(parts[10]) < 60)
}
function readContactReview(body: unknown, proposal: ContactProposal): ContactReview {
  if (!isRecord(body) || !exactKeys(body, ['task', 'actor', 'reason', 'commitment'])
    || !isRecord(body.task) || !isRecord(body.actor)) throw new Error(REVIEW_UNAVAILABLE)
  const t = body.task, a = body.actor
  const strings = ['task_id', 'member_ref', 'notice_id', 'reason', 'opened_at']
  const nullableStrings = ['notice_owner_ref', 'notice_urgency', 'notice_state']
  if (!exactKeys(t, [...strings, ...nullableStrings, 'high_need', 'notice_harm_correction'])
    || !strings.every((k) => typeof t[k] === 'string' && t[k] !== '')
    || !nullableStrings.every((k) => t[k] === null || typeof t[k] === 'string')
    || typeof t.high_need !== 'boolean'
    || !(t.notice_harm_correction === null || typeof t.notice_harm_correction === 'boolean')
    || !isRecordedTime(t.opened_at)
    || t.task_id !== proposal.task.task_id
    || !exactKeys(a, ['operator_id', 'handle', 'display_name', 'tenant_id', 'seat'])
    || !Object.values(a).every((v) => typeof v === 'string' && v !== '')
    || actorValues(a as Seat).some((v, i) => v !== actorValues(proposal.actor)[i])
    || body.reason !== proposal.reason || !hasVisibleCharacter(body.reason as string)
    || typeof body.commitment !== 'string' || !/^[0-9a-f]{64}$/.test(body.commitment)) {
    throw new Error(REVIEW_UNAVAILABLE)
  }
  if (taskValues(t as Escalation).some((v, i) => v !== taskValues(proposal.task)[i])) {
    throw new Error(TASK_CHANGED)
  }
  return Object.freeze({ task: copyTask(t as Escalation), actor: copyActor(a as Seat),
    reason: body.reason as string, commitment: body.commitment })
}

/** This first R6 adapter prepares a server review, then uses a native final
 * button. It records a person's contact claim; it cannot prove contact. */
export function ResolveAct(
  { e, seat, onResolved, attempt, runAttempt, onSessionRefused }:
  { e: Escalation; seat: Seat | null; onResolved: (actorName: string) => void
    attempt?: ContactAttempt; runAttempt?: RunAttempt; onSessionRefused?: () => void },
) {
  const [reason, setReason] = useState('')
  const reasonInput = useRef<HTMLInputElement>(null)
  const owner = useId()
  if (!seat) {
    return <p className="unsigned">
      Asking is free; acting signs your name. Sign in to close this last inch.
    </p>
  }
  // A sibling's successful close can recreate this row while its original
  // request is pending or uncertain. Its parent-held attempt still governs.
  if (attempt && (attempt.owner !== owner
    || actorValues(attempt.review.actor).some((value, i) => value !== actorValues(seat)[i]))) {
    return <p className="refused" role="status">{
      actorValues(attempt.review.actor).every((value, i) => value === actorValues(seat)[i])
        ? attempt.message : PRIOR_ATTEMPT
    }</p>
  }
  const proposal: ContactProposal = Object.freeze({
    task: copyTask(e), actor: copyActor(seat), reason: reason.trim(),
  })
  // Explicit action-specific scalars only. This detects observed UI changes;
  // it is neither an authorization token nor the server commitment.
  const revision = JSON.stringify([taskValues(e), actorValues(seat), reason])

  async function prepareReview(p: ContactProposal): Promise<ContactReview> {
    const response = await fetch(`/api/console/escalations/${p.task.task_id}/resolve-review`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ reason: p.reason }),
    })
    if (response.status === 401) onSessionRefused?.()
    const body: unknown = await response.json().catch(() => null)
    if (!response.ok) throw new Error(isRecord(body) && typeof body.detail === 'string'
      ? body.detail : REVIEW_UNAVAILABLE)
    return readContactReview(body, p)
  }

  async function send(review: ContactReview): Promise<ConfirmationResult> {
    // If transport, a malformed result, or a server fault leaves the outcome
    // unknown, do not retry. An absent row in the open queue would not prove
    // this operator's request succeeded either.
    let response: Response
    try {
      response = await fetch(`/api/console/escalations/${review.task.task_id}/resolve`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reason: review.reason, review_commitment: review.commitment }),
      })
    } catch {
      return { kind: 'uncertain', message: CLOSE_UNKNOWN }
    }
    if (!response.ok) {
      if (response.status === 401) onSessionRefused?.()
      if (![401, 404, 409, 422].includes(response.status)) {
        return { kind: 'uncertain', message: CLOSE_UNKNOWN }
      }
      const body: unknown = await response.json().catch(() => null)
      if (!isActionRefusal(response.status, body)) return { kind: 'uncertain', message: CLOSE_UNKNOWN }
      // Existing A44 fallback applies only to a verified application refusal.
      return { kind: 'refused', message: typeof body.detail === 'string'
        ? body.detail : `the close was refused (${response.status})` }
    }
    const body: unknown = await response.json().catch(() => null)
    if (!isRecord(body)
      || !exactKeys(body, ['task_id', 'notice_id', 'member_ref', 'reason', 'high_need', 'resolved_by', 'resolved_at'])
      || body.task_id !== review.task.task_id || body.notice_id !== review.task.notice_id
      || body.member_ref !== review.task.member_ref || body.reason !== review.task.reason
      || body.high_need !== review.task.high_need || body.resolved_by !== review.actor.handle
      || !isRecordedTime(body.resolved_at)) {
      return { kind: 'uncertain', message: CLOSE_UNKNOWN }
    }
    onResolved(review.actor.display_name)
    // The parent rereads actual records; no local row removal or delivery seal.
    return { kind: 'completed', message: 'The record is being reloaded.' }
  }

  function commit(review: ContactReview) {
    return runAttempt ? runAttempt(review, owner, () => send(review)) : send(review)
  }

  return <div className="escact">
    <ReviewConfirm proposal={proposal} revision={revision}
      ready={hasVisibleCharacter(reason)} openLabel="Review contact claim"
      confirmLabel="Close this contact task" prepareReview={prepareReview}
      editFocusRef={reasonInput} onConfirm={commit} onCancel={() => setReason('')}
      changedMessage={REVIEW_CHANGED} uncertainMessage={CLOSE_UNKNOWN}
      preparingMessage="The contact-task review is being prepared."
      pendingMessage="The close request is in progress."
      confirmDetails={(review) => <>closed by {review.actor.display_name} · reason required</>}
      editing={<>
        {/* A43 ask:close · A43-RAT 2026-08-15 */}
        <label className="reasonlabel" htmlFor={`walk-${e.task_id}`}>
          How you reached them, in your words
        </label>
        <input ref={reasonInput} id={`walk-${e.task_id}`} className="reasonin" value={reason}
          onChange={(ev) => setReason(ev.target.value)} />
      </>}
      renderReview={(review) => <>
        <dl className="contactreview">
          <dt>Person</dt><dd>{review.task.member_ref}</dd>
          <dt>Contact task</dt><dd className="mono">{review.task.task_id}</dd>
          <dt>Notice</dt><dd className="mono">{review.task.notice_id}</dd>
          <dt>Opened</dt><dd>{review.task.opened_at}</dd>
          <dt>Why they are unreached</dt>
          <dd>{sentence(`reason:${review.task.reason}`) ?? review.task.reason}</dd>
          <dt>High need</dt><dd>{review.task.high_need ? 'Yes' : 'No'}</dd>
          <dt>Notice owner</dt><dd>{review.task.notice_owner_ref ?? 'Not available'}</dd>
          <dt>Notice urgency</dt><dd>{review.task.notice_urgency ?? 'Not available'}</dd>
          <dt>Harm correction</dt><dd>{review.task.notice_harm_correction === null
            ? 'Not available' : review.task.notice_harm_correction ? 'Yes' : 'No'}</dd>
          <dt>Notice state</dt><dd>{review.task.notice_state === null ? 'Not available'
            : sentence(`state:${review.task.notice_state}`) ?? review.task.notice_state}</dd>
          <dt>Acting operator</dt>
          <dd>{review.actor.display_name} · {review.actor.handle}</dd>
          <dt>Seat</dt><dd>{review.actor.seat}</dd>
          <dt>How you reached them, in your words</dt><dd>{review.reason}</dd>
        </dl>
        {/* Existing A44 consequence and evidence limit. Q6 explicitly removes
            “The hold is the weight.” No preemptive sealed-success label. */}
        <p className="wnote">
          <b>One person comes off the last inch.</b>
          <span className="wmeta">
            your claim to have reached them — never a delivery the wire proved
          </span>
        </p>
      </>}
    />
  </div>
}

/** One task — a person a named human is owed. Ordinary is quiet ink; HIGH-NEED
 *  earns the amber attention register (§2.3/§7.3: attention, never alarm — a
 *  person the machine did not reach is the gravest ATTENTION, but nothing
 *  broke, so it is amber and never red, DON'T 2/7). */
function EscRow(
  { e, seat, onResolved, attempt, runAttempt, onSessionRefused }:
  { e: Escalation; seat: Seat | null; onResolved: (actorName: string) => void
    attempt?: ContactAttempt; runAttempt: RunAttempt; onSessionRefused: () => void },
) {
  const loud = e.high_need
  return (
    <div className={`esc${loud ? ' high' : ''}`}>
      {/* the machine's classification — amber when high-need earns it, struct
          when ordinary. THE LOUD SIGNAL, and it is gated on the wire's
          `high_need` boolean, never on taste — the same guarantee he ratified
          on this atom's quarantine twin.
          A44 esc:kick · A44-RAT 2026-08-16 */}
      <div className="esckick">
        {loud ? 'high need · unreached' : 'unreached'}
      </div>
      {/* the WHO — the member ref, machine identity (mono), the row's
          headline. The one piece of person-data on this seat. */}
      <div className="escwho">{e.member_ref}</div>
      {/* THE WHY — the human voice, and the words live in `lexicon.ts` now
          (R8: one home). DON'T 5 says the reason is never bare, and this
          surface is the one that exists because a real person was not
          reached — but the candidate never DREW it (§11-A26), so its two
          sentences were the only BUILD-AUTHORED entries in the lexicon —
          **and the founder RATIFIED both at the sitting of 2026-08-14
          (`A35-RAT`), so nothing here is build-authored any more.** **The
          third reason was bare and this arc is what found it:** 0094 widened
          0091's CHECK with `channel_failed` and nothing ever gave it words,
          so a
          dead-channel task renders the column's own term. Raw is the safe
          direction and inventing a third sentence is not this build's to do
          — it is §11-A35's loudest row, and the totality guard is now what
          makes the next widening impossible to miss. */}
      <div className="escwhy">{sentence(`reason:${e.reason}`) ?? e.reason}</div>
      {/* the notice it belongs to — the accountable owner, its class, its age.
          `harm_correction` is load-bearing: this unreached person is a HARMED
          person owed a confession. Context shown honestly, `None` said plainly,
          never faked.
          **FOUR FRAGMENTS, NAMED AS ONE IN THE DOCKET AND RULED AS FOUR**
          (A44 row 24, `A44-RAT 2026-08-16`) — the same collapse A43 found in
          §11-A42. *waiting* is the true verb: `opened_at` is how long this
          person has waited, not when a report arrived. */}
      <div className="escmeta">
        {e.notice_owner_ref ? (
          // A44 escmeta:owner · A44-RAT 2026-08-16
          <>notice owned by <span className="mono">{e.notice_owner_ref}</span></>
        ) : (
          // A44 escmeta:nocontext · A44-RAT 2026-08-16
          <>this notice’s context is not readable from this seat</>
        )}
        {/* A44 escmeta:harm · A44-RAT 2026-08-16 */}
        {e.notice_harm_correction
          && ' · a harm correction: this person is owed an apology'}
        {e.notice_urgency && (
          <> {'·'} <span className="mono">{e.notice_urgency}</span></>
        )}
        {/* A44 escmeta:waiting · A44-RAT 2026-08-16 */}
        {' · waiting '}
        <span className="mono">{age(e.opened_at)}</span>
      </div>
      {/* THE ACT SITS BELOW THE EVIDENCE — the case-room's own order: the
          human closes what they are looking at, and the who/why/context are
          directly above the button that ends it. */}
      <ResolveAct e={e} seat={seat} onResolved={onResolved}
        attempt={attempt} runAttempt={runAttempt} onSessionRefused={onSessionRefused} />
    </div>
  )
}

type ContactLane = {
  identity: string
  scope: object
  data: OpenEscalations | null
  refused: string | null
  qualified: boolean
  revoked: boolean
  focusRefusal: boolean
  closed: number
  closedBy: string | null
  completion: string | null
}
function emptyLane(identity: string): ContactLane {
  return {identity, scope:{}, data:null, refused:null, qualified:false, revoked:false, focusRefusal:false,
    closed:0, closedBy:null, completion:null}
}

export function Escalations({ seat: suppliedSeat = null, sessionVersion = 0, onUnauthorized }: { seat?: Seat | null } & SessionBoundary = {}) {
  const seat = validSeat(suppliedSeat) ? suppliedSeat : null
  const identity = JSON.stringify([seat ? actorValues(seat) : null, sessionVersion])
  const [lane, setLane] = useState(() => emptyLane(identity))
  // Reset during render so no cached person row is painted under a changed
  // identity. A fresh scope also distinguishes leaving and returning to the
  // same identity: old reads and callbacks cannot populate the new visit.
  if (lane.identity !== identity) setLane(emptyLane(identity))
  const {scope, closed, closedBy} = lane
  const current = lane.identity === identity
  const data = current ? lane.data : null
  const refused = current ? lane.refused : null
  const completion = current && lane.qualified ? lane.completion : null
  const liveScope = useRef(scope), alive = useRef(true)
  liveScope.current = scope
  const surface = useRef<HTMLElement>(null), removedFocus = useRef<Element | null>(null)
  useEffect(() => {alive.current = true; return () => {alive.current = false}}, [])
  const onSessionRefused = useCallback((_focus = true) => {
    if (!alive.current || liveScope.current !== scope) return
    liveScope.current = {}
    removedFocus.current = surface.current?.contains(document.activeElement) ? document.activeElement : null
    // A fresh revoked scope invalidates pending reads as well as cached rows.
    // Only an observed identity visit may start another read; a late action
    // result cannot silently restore this refused visit's access.
    setLane(previous => previous.scope !== scope ? previous : {
      ...emptyLane(previous.identity), revoked:true, refused:SESSION_REQUIRED, focusRefusal:true,
    })
    onUnauthorized?.()
  }, [scope, onUnauthorized])
  const attempts = useRef(new Map<string, ContactAttempt>())
  const [, redrawAttempts] = useState(0)
  const runAttempt = useCallback<RunAttempt>((review, owner, send) => {
    const key = attemptKey(review.actor.tenant_id, review.task.task_id)
    const existing = attempts.current.get(key)
    if (existing) return existing.promise
    // Store before invoking the request. The promise is shared by any later
    // activation; React rendering or row unmount cannot open a second send.
    const promise = Promise.resolve().then(send)
      .catch((): ConfirmationResult => ({kind:'uncertain', message:CLOSE_UNKNOWN}))
      .then(result => {
        if (result.kind === 'refused') attempts.current.delete(key)
        else {
          entry.kind = result.kind
          entry.message = result.kind === 'completed'
            ? `The contact task was closed by ${review.actor.display_name}.`
            : result.message
        }
        redrawAttempts(n => n + 1)
        return result
      })
    const entry: ContactAttempt = {owner, review, promise, kind:'pending',
      message:'The close request is in progress.'}
    attempts.current.set(key, entry)
    redrawAttempts(n => n + 1)
    return promise
  }, [])
  // A successful read qualifies retained context for this visit. A subsequent
  // outage does not erase an unresolved act, but a 401 or identity change
  // redacts it. Another operator gets a neutral limitation, not private review
  // context. None of those display changes releases the same-campus latch.
  const detachedAttempts = [...attempts.current.values()].filter(attempt =>
    current && lane.qualified && seat?.tenant_id === attempt.review.actor.tenant_id
    && attempt.kind !== 'completed'
    && !data?.escalations.some(e => e.task_id === attempt.review.task.task_id))
  const unresolved = [...attempts.current.values()].some(attempt =>
    seat?.tenant_id === attempt.review.actor.tenant_id && attempt.kind !== 'completed')
  // A RE-READ AFTER THE CLOSE, not a local state patch (the `CaseRoom.tsx`
  // precedent): the queue the surface then shows is the RECORD's answer to
  // "who is still unreached", read back from the wire. A component that
  // removed the row from its own memory would be showing a claim about the
  // last inch instead of the last inch.
  const completionNode = useRef<HTMLParagraphElement>(null)
  const refusalNode = useRef<HTMLParagraphElement>(null)
  useLayoutEffect(() => {
    const prior = removedFocus.current; removedFocus.current = null
    if (lane.focusRefusal && prior && !prior.isConnected && document.activeElement === document.body) refusalNode.current?.focus()
  }, [scope, lane.focusRefusal])
  const onResolved = useCallback((actorName: string) => {
    // Candidate truthful result/status copy; two D10 classifications owed.
    setLane(previous => previous.scope !== scope ? previous : {...previous,
      closedBy:actorName, closed:previous.closed + 1,
      completion:`The contact task was closed by ${actorName}. Reloading the last inch.`})
  }, [scope])
  useEffect(() => {
    if (closed > 0) completionNode.current?.focus()
  }, [closed, scope])

  useEffect(() => {
    if (lane.revoked || !seat) return
    let live = true
    // Cleared before the re-read so a close that lands and a re-read that
    // then FAILS cannot render the old queue beside an admission that it
    // could not be read — the surface would be showing a list it no longer
    // has grounds for (the `CaseRoom.tsx` precedent). On first mount both
    // are already null and this is a no-op.
    const update = (change: Partial<ContactLane>) => setLane(previous =>
      previous.scope === scope ? {...previous, ...change} : previous)
    update({data:null, refused:null})
    fetch('/api/console/escalations')
      .then(async (r) => {
        if (r.ok) return r.json().catch(() => null)
        // R3 (founder, 2026-08-12) — this read sits behind `require_operator`
        // because it NAMES a person, so 401 is an expected answer here and it
        // means something specific: not that the read broke, but that this
        // browser has no witnessed seat. Said in the surface's OWN words
        // rather than echoing the guard's flat server sentence, because what
        // a reader must know is what to DO. It rides the amber admission
        // branch below (§7.3 / DON'T 2) exactly like every other failed
        // read — NEVER the calm "no one unreached", which would report an
        // unreadable queue as the best possible news.
        // A44 esc:401 · A44-RAT 2026-08-16
        if (r.status === 401) {
          if (live) onSessionRefused(false)
          throw new Error(SESSION_REQUIRED)
        }
        const body = await r.json().catch(() => null)
        // A44 esc:readfail · A44-RAT 2026-08-16
        throw new Error(body?.detail || `the read failed (${r.status})`)
      })
      // A 200 must carry the contract's array. A body that parses but is NOT
      // that shape — a falsy body, a proxy/cache page, any 200 that did not
      // come from this API — answered nothing in the contract, and `r.ok` is
      // true for all of them. Admit it (the rail/ledger/case-room's own
      // falsy-body branch, widened to the wrong shape) rather than crash on
      // `.length`: a silent blank, or worse a thrown render, is DON'T 6 on the
      // one surface whose whole job is to not hide an unreached person.
      .then((d) => {
        if (!live) return
        if (d && Array.isArray((d as OpenEscalations).escalations)) {
          update({data:d as OpenEscalations, qualified:true,
            ...(closedBy ? {completion:`The contact task was closed by ${closedBy}. The last inch has been reloaded.`} : {})})
        } else {
          // Replaces the A44 absence wording; this D10 candidate asserts only verification failure.
          update({refused:sentence('read:unverified')!,
            ...(closedBy ? {completion:`The contact task was closed by ${closedBy}. The last inch could not be reloaded.`} : {})})
        }
      })
      .catch((err: Error) => { if (live) {
        update({refused:err.message,
          ...(closedBy ? {completion:`The contact task was closed by ${closedBy}. The last inch could not be reloaded.`} : {})})
      } })
    return () => { live = false }
  }, [closed, closedBy, scope, lane.revoked, onSessionRefused])

  // LOADING IS NOTHING (§7.2, DON'T 10) — the shell is painted and this
  // materializes when the read lands. No spinner, no skeleton.
  if (!seat) return <section className="escalations" ref={surface} aria-label="Unreached — the last inch"><p className="escrefused" role="status"><b>the last inch could not be read from this seat</b>{` — ${GUARDED_ADMISSION}`}</p></section>

  if (!data && !refused && !completion && detachedAttempts.length === 0) return null

  return (
    // THIS SURFACE'S NAME TO A SCREEN-READER USER, and until the A44 sitting
    // it was in NO register at all and not even on §11-A43's docket — the
    // same miss A43 found on the quarantine card, one surface over. Its twin
    // `quarantine:aria` got his cite last night; this one gets it now.
    // A44 esc:aria · A44-RAT 2026-08-16
    <section ref={surface} className="escalations" aria-label="Unreached — the last inch">
      {completion && <p className="escactstatus" ref={completionNode}
        role="status" tabIndex={-1}>{completion}</p>}
      {detachedAttempts.map(attempt => <p className="refused" role="status"
        key={attemptKey(attempt.review.actor.tenant_id, attempt.review.task.task_id)}>
        {seat && actorValues(attempt.review.actor).every((value, i) => value === actorValues(seat)[i])
          ? <><span className="mono">{attempt.review.task.member_ref}</span>{': '}{attempt.message}</>
          : PRIOR_ATTEMPT}
      </p>)}
      {refused && (
        // §7.3 / DON'T 2 — an amber admission (Voice 3 limit), NEVER the calm
        // "no one unreached" and NEVER alarm. A surface that showed calm
        // because the read failed would be the false-calm the covenant
        // refuses (posture.py's own law: a limit is admitted, not smoothed).
        // The amber LEAD was the second docket miss: A43 found the same
        // collapse in §11-A42, where a read-failure's sentence was folded
        // into a name.
        // A44 esc:unreadable · A44-RAT 2026-08-16
        <p className="escrefused" role="status" ref={refusalNode} tabIndex={-1}>
          <b>the last inch could not be read from this seat</b>
          {` — ${refused}`}
        </p>
      )}

      {data && data.escalations.length === 0 && !unresolved && (
        // §7.1 — THE BEST STATE. No one unreached is a calm sentence, near-dark,
        // never a zero-state card. Only ever shown on a read that ANSWERED
        // (the refusal branch above owns a failed read), so a calm here is a
        // true calm.
        // A44 esc:calm · A44-RAT 2026-08-16
        <p className="esccalm">
          No one is unreached — every notice’s audience has been
          reached, or its last inch is already worked.
        </p>
      )}

      {data && data.escalations.length > 0 && (
        <div className="card esccard">
          {/* the count carries its basis (DON'T 5) — never a bare number.
              A44 esc:count · A44-RAT 2026-08-16 */}
          <div className="escwhat">
            {`${data.escalations.length} unreached · a named human is owed`}
          </div>
          {data.escalations.map((e) => (
            <EscRow key={`${e.notice_id}-${e.member_ref}`} e={e}
                    seat={seat} onResolved={onResolved} runAttempt={runAttempt}
                    onSessionRefused={onSessionRefused}
                    attempt={seat ? attempts.current.get(attemptKey(seat.tenant_id, e.task_id)) : undefined} />
          ))}
        </div>
      )}
    </section>
  )
}
