import { useCallback, useEffect, useRef, useState } from 'react'

import { sentence } from './lexicon'
import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, useAct, useActed, useConsoleRead, useDraft, useInFlight,
  useRefusal,
} from './session'
import { visibleOrFallback } from './visibleText'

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
// **AND SINCE R4a IT CARRIES THE ACT — a named human CLOSES the last inch.**
// This note used to say "a read, and only a read… this surface takes no acts
// and offers no path to one", and that is false as of the resolve slice: each
// row now carries the hold-to-sign ceremony (§7.5, the `CaseRoom.tsx`
// `SignPanel` precedent, EXACTLY — 900ms, a typed reason, Space-hold or
// pointer-hold and never Enter, an early release committing nothing, the
// duration surviving reduced motion because it is deliberation), posting to
// `POST /api/console/escalations/{task_id}/resolve`.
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
 *  It is a LABEL ONLY: the resolver the server records comes from the signed
 *  cookie, and nothing in this file can name one. */
export type Seat = { handle: string; display_name: string }

/** THE HOLD'S DURATION (§7.5, L500-503) — the SAME number as
 *  `--dur-hold-sign` in `console-tokens.css` and as `CaseRoom.tsx`'s
 *  `HOLD_MS`. Declared locally rather than imported for the reason above,
 *  and it CANNOT drift: `test_console_design.py::
 *  test_the_CLOCK_THAT_COMMITS_matches_the_ring_it_draws` collects EVERY
 *  `const HOLD_MS` in every console component and holds them all equal to the
 *  token. **Reduced motion does not touch it** — the ring carries
 *  `data-safety-motion` (§11-A10) and this timer is plain JS. It is
 *  deliberation time, not decoration, and this is the act where the
 *  deliberation is a claim about a real person. */
export const HOLD_MS = 900

/** **THE RESOLVE ACT — a named human closes the last inch** (founder ruling
 *  R4a, 2026-08-12). The `SignPanel` ceremony, on a queue row.
 *
 *  **THE CONSEQUENCE, STATED (§5.2's action-row law).** The approve panel
 *  states it in people because a send reaches many; this act reaches ONE, and
 *  the sentence says the true thing about that one — a person comes OFF the
 *  standing queue, on this human's word. The ref itself is not repeated in
 *  the note: it is already on the row two lines up, and rendering a person's
 *  identity twice to fill a drawn slot is more of them on the seat than the
 *  act needs.
 *
 *  **AND IT NEVER CLAIMS A DELIVERY.** `restore_reach.resolved` seals that
 *  the TASK is closed. The wmeta under the button says what the act is —
 *  a human's claim to have reached them — because a closed row that read as
 *  a confirmed reach is the presumed-vs-confirmed falsehood (§5.6a, DON'T 4)
 *  on the surface that exists to stop a person being lost. */
function ResolveAct(
  { e, seat, onResolved }:
  { e: Escalation; seat: Seat | null; onResolved: () => void },
) {
  const [reason, setReason] = useDraft(`close:${e.task_id}`)
  const answer = useAct(setReason)
  const route = `/api/console/escalations/${e.task_id}/resolve`
  // in flight is the seat's, not this mount's (issue 941, slice 0)
  const [sending, once] = useInFlight(route)
  const [holding, setHolding] = useState(false)
  const [refused, setRefused] = useRefusal(route)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)

  const ready = hasVisibleCharacter(reason) && !sending
  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    setHolding(false)
  }, [])
  useEffect(() => stop, [stop])

  async function commit() {
    stop()
    await once(close)
  }

  async function close() {
    setRefused(null)
    let res: Response | null = null
    try {
      const r = answer(await fetch(
        route,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          // THE BODY CARRIES A REASON AND NOTHING ELSE. There is no resolver
          // field here and the server FORBIDS one (`ResolveIn`, extra=forbid)
          // — the name comes from the session or the request is refused.
          body: JSON.stringify({ reason }),
        },
      ))
      res = r
      if (!r.ok) {
        const body = await r.json().catch(() => null)
        try {
          const detail = typeof body?.detail === 'string'
            ? body.detail
            : body?.detail !== null
              && typeof body?.detail === 'object'
              && !Array.isArray(body.detail)
              && typeof (body.detail as { message?: unknown }).message === 'string'
              ? (body.detail as { message: string }).message
              : null
          // The server's own sentence, never narrowed (§7.3: mark + reason) —
          // a 409 telling this operator that a colleague already walked it is
          // the most useful thing this surface can say, and narrowing it to
          // "refused" would throw that away.
          // The FALLBACK only — reached when a response carries no string
          // `detail`: none at all, or a validation 422's LIST (the typeof line
          // above). A43 §2.4 ruled the family as ONE CLASS and this instance owed
          // only its cite.
          // A44 close:fallback · A44-RAT 2026-08-16
          throw new Error(detail || `the close was refused (${r.status})`)
        } catch (err) {
          throw new Error(visibleOrFallback((err as Error).message, `the close was refused (${r.status})`))
        }
      }
      onResolved()
    } catch (err) {
      setRefused((err as Error).message, authEpochOf(res))
    }
  }

  function start() {
    if (!ready || timer.current !== null) return
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
  }

  // DON'T 11 / §5.9 — no name, no act. The shell's sign-in is the room's one
  // offer when nobody is at the seat; this says so rather than showing a
  // disabled button that teases a walk nobody could be held to.
  if (!seat) {
    return (
      // DON'T 11 / §5.9's atom, ruled as a CLASS in Round 1: his drawn
      // lead clause, then one imperative naming the act being withheld.
      // A43 noseat:close · L280 · A43-RAT 2026-08-15
      <p className="unsigned">
        Asking is free; acting signs your name. Sign in to close this last
        inch.
      </p>
    )
  }

  return (
    <div className="escact">
      {/* THE REASON WELL'S QUESTION — the shape ruled as a class in Round
          1: <the true question of this act>, in your words.
          A43 ask:close · A43-RAT 2026-08-15 */}
      <label className="reasonlabel" htmlFor={`walk-${e.task_id}`}
             id={`walk-label-${e.task_id}`}>
        How you reached them, in your words
      </label>
      {/* WHOSE FOLLOW-UP THIS IS, in the accessibility tree (issue 1043). A
          screen-reader user moving by control hears its name and description,
          not the row above it, so with several rows every field and button
          read alike. Each control's NAME now begins with the person the row
          already shows (`escwho`) and its DESCRIPTION carries the notice line
          the row already shows (`escmeta`): no new words, nothing about the
          person beyond the row. The ids are keyed by the TASK, the act's own
          identity, because one notice holds many rows and one person can be
          owed on two notices. */}
      <input
        id={`walk-${e.task_id}`}
        className="reasonin"
        value={reason}
        disabled={sending}
        aria-labelledby={`esc-who-${e.task_id} walk-label-${e.task_id}`}
        aria-describedby={`esc-meta-${e.task_id}`}
        onChange={(ev) => { setRefused(null); setReason(ev.target.value) }}
      />
      <div className="actrow">
        <button
          type="button"
          id={`close-${e.task_id}`}
          className={`fill signhold${holding ? ' holding' : ''}`}
          disabled={!ready}
          aria-labelledby={`esc-who-${e.task_id} close-${e.task_id}`}
          aria-describedby={`esc-meta-${e.task_id} weight-${e.task_id}`}
          // POINTER-HOLD OR SPACE-HOLD, NEVER ENTER (§7.5's keyboard law):
          // a claim about having reached a person must not land on a keypress
          // that happens to be where the focus was. Enter is swallowed.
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
          {/* A43 hold:close · A43-RAT 2026-08-15 */}
          Hold to close the last inch
          {/* §5.1's `.fill small` — the accountability line, never optional,
              and it names the human the SERVER will record. **ROUND 1's
              UNIFICATION:** this read `closes as {name}` until the sitting
              ruled the class — his two drawn `signs` forms stand untouched,
              and the three acts he did not draw take `<past-participle> by
              {name}`.
              A43 act:close.small · A43-RAT 2026-08-15 */}
          <small>
            closed by {seat.display_name} · reason required · sealed
          </small>
          {/* THE INK RING. `data-safety-motion` is §11-A10's hook: the
              reduced-motion block does not reach it, so the 900ms stands for
              the operator who most needs the deliberation. */}
          <span className="holdring" data-safety-motion aria-hidden="true" />
        </button>
        {/* §5.2's LAW, in the weight-note's voice — the consequence beside
            the button, and what the record will and will not say.
            **§11-A31 HAS WAITED SINCE R4a AND THIS IS THE ANSWER TO HALF OF
            IT** (A44 row 20, `A44-RAT 2026-08-16`): §5.2 asks for the
            consequence IN PEOPLE, and here the people are one — a count would
            render the numeral `1` where the drawing asks for a weight. **The
            other half of A31 is a LAYOUT ruling (does the last inch's act
            earn its own act CARD) and it stays open** — a sheet of sentences
            cannot close a flag about a card. The tail is his, drawn L306.
            A44 close:wnote · L306 · A44-RAT 2026-08-16 */}
        <p className="wnote" id={`weight-${e.task_id}`}>
          <b>One person comes off the last inch.</b>{' '}
          The hold is the weight.
          {/* The one thing a closed task most invites is the claim that
              someone was reached, and this refuses it on the surface that
              exists to stop a person being lost. §11-A31's second sentence,
              ruled with the first.
              A44 close:wmeta · A44-RAT 2026-08-16 */}
          <span className="wmeta">
            your claim to have reached them — never a delivery the wire proved
          </span>
        </p>
      </div>
      {refused && (
        // §7.3 / DON'T 2 — amber ATTENTION carrying the server's sentence,
        // never alarm, and the row STAYS OPEN: a refused close must leave the
        // person exactly where they were.
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

/** One task — a person a named human is owed. Ordinary is quiet ink; HIGH-NEED
 *  earns the amber attention register (§2.3/§7.3: attention, never alarm — a
 *  person the machine did not reach is the gravest ATTENTION, but nothing
 *  broke, so it is amber and never red, DON'T 2/7). */
function EscRow(
  { e, seat, onResolved }:
  { e: Escalation; seat: Seat | null; onResolved: () => void },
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
      <div className="escwho" id={`esc-who-${e.task_id}`}>{e.member_ref}</div>
      {/* THE WHY — the human voice, and the words live in `lexicon.ts` now
          (R8: one home). DON'T 5 says the reason is never bare, and this
          surface is the one that exists because a real person was not
          reached — but the candidate never DREW it (§11-A26), so its two
          sentences were the only BUILD-AUTHORED entries in the lexicon —
          **and the founder RATIFIED both at the sitting of 2026-08-14
          (`A35-RAT`), so nothing here is build-authored any more.** The
          fifth reason (0148, EX1) carries the sentence issue 483 approves
          verbatim, and the lexicon cites `issue 483`. **The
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
      <div className="escmeta" id={`esc-meta-${e.task_id}`}>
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
      <ResolveAct e={e} seat={seat} onResolved={onResolved} />
    </div>
  )
}

export function Escalations({ seat = null }: { seat?: Seat | null } = {}) {
  const read = useConsoleRead()
  const [data, setData] = useState<OpenEscalations | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  // A RE-READ AFTER THE CLOSE, not a local state patch (the `CaseRoom.tsx`
  // precedent): the queue the surface then shows is the RECORD's answer to
  // "who is still unreached", read back from the wire. A component that
  // removed the row from its own memory would be showing a claim about the
  // last inch instead of the last inch.
  const [closed, onResolved] = useActed('escalations')

  useEffect(() => {
    let live = true
    // Cleared before the re-read so a close that lands and a re-read that
    // then FAILS cannot render the old queue beside an admission that it
    // could not be read — the surface would be showing a list it no longer
    // has grounds for (the `CaseRoom.tsx` precedent). On first mount both
    // are already null and this is a no-op.
    setData(null)
    setRefused(null)
    read('/api/console/escalations')
      .then(async (r) => {
        if (r.ok) return r.json()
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
          throw new Error('no operator is signed in — the last inch names '
            + 'an unreached person, so it answers only to a witnessed seat')
        }
        const body = await r.json().catch(() => null)
        try {
          const detail = typeof body?.detail === 'string' ? body.detail : null
          // A44 esc:readfail · A44-RAT 2026-08-16
          throw new Error(detail || `the read failed (${r.status})`)
        } catch (err) {
          throw new Error(visibleOrFallback((err as Error).message, `the read failed (${r.status})`))
        }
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
          setData(d as OpenEscalations)
        } else {
          // A44 esc:norecord · A44-RAT 2026-08-16
          setRefused('the read answered with no record')
        }
      })
      .catch((err: Error) => { if (live) setRefused(err.message) })
    return () => { live = false }
  }, [closed, read])

  // LOADING IS NOTHING (§7.2, DON'T 10) — the shell is painted and this
  // materializes when the read lands. No spinner, no skeleton.
  if (!data && !refused) return null

  return (
    // THIS SURFACE'S NAME TO A SCREEN-READER USER, and until the A44 sitting
    // it was in NO register at all and not even on §11-A43's docket — the
    // same miss A43 found on the quarantine card, one surface over. Its twin
    // `quarantine:aria` got his cite last night; this one gets it now.
    // A44 esc:aria · A44-RAT 2026-08-16
    <section className="escalations" aria-label="Unreached — the last inch">
      {refused && (
        // §7.3 / DON'T 2 — an amber admission (Voice 3 limit), NEVER the calm
        // "no one unreached" and NEVER alarm. A surface that showed calm
        // because the read failed would be the false-calm the covenant
        // refuses (posture.py's own law: a limit is admitted, not smoothed).
        // The amber LEAD was the second docket miss: A43 found the same
        // collapse in §11-A42, where a read-failure's sentence was folded
        // into a name.
        // A44 esc:unreadable · A44-RAT 2026-08-16
        <p className="escrefused" role="status">
          <b>the last inch could not be read from this seat</b>
          {` — ${refused}`}
        </p>
      )}

      {data && data.escalations.length === 0 && (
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
                    seat={seat} onResolved={onResolved} />
          ))}
        </div>
      )}
    </section>
  )
}
