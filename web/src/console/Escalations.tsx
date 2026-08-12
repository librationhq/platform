import { useEffect, useState } from 'react'

// THE LAST INCH — the OPEN restore-reach tasks a named human must work
// (safety fork #2). An unreached HIGH-NEED person landing LOUDLY on the
// operator's seat, read from `GET /api/console/escalations`
// (`console/escalation_read.py`). Nothing here is a fixture and nothing is
// guessed; every field arrives on the wire from the record the machine wrote.
//
// **NOT A PRETENDED NOC** (canon §8.4: "honest visibility, never a pretended
// NOC"). There is no pager behind this and none is faked — `restore_reach.py`
// set `high_need = true` because no paging channel exists in the repo, and
// this surface is the honest T0 act: the mark made undeniable on the console.
// The screen says *unreached*; a reader must never take an open task for
// someone having been told.
//
// **A READ, AND ONLY A READ.** Working a task — resolving it, marking a person
// reached by hand — is an ACT (it sets `restore_reach_tasks.resolved_at`), a
// named human's deed, and it belongs behind `require_operator` in the next arc
// (`console_api.py`'s withdraw route is the precedent). This surface takes no
// acts and offers no path to one.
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
 *  purpose (largest unit only): at day/hour granularity it is right whether
 *  read now or five minutes on, so this surface needs no live tick. Kept local,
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

/** DON'T 5 — the reason is never bare. The two words 0091's CHECK admits, each
 *  as a human sentence; a word this surface does not know is shown raw rather
 *  than invented (the safe direction for an unknown — never a fabricated
 *  reason on a safety task). */
function why(reason: string): string {
  if (reason === 'unreached_timeout')
    return 'the channel window ran out and the machine could not confirm '
      + 'reaching them — the last inch is a human’s to walk.'
  if (reason === 'endpoint_suppressed')
    return 'their endpoint is suppressed, and they are still owed this '
      + 'notice on another handle — the obligation survives the suppression.'
  return reason
}

/** One task — a person a named human is owed. Ordinary is quiet ink; HIGH-NEED
 *  earns the amber attention register (§2.3/§7.3: attention, never alarm — a
 *  person the machine did not reach is the gravest ATTENTION, but nothing
 *  broke, so it is amber and never red, DON'T 2/7). */
function EscRow({ e }: { e: Escalation }) {
  const loud = e.high_need
  return (
    <div className={`esc${loud ? ' high' : ''}`}>
      {/* the machine's classification — amber when high-need earns it, struct
          when ordinary. THE LOUD SIGNAL, and it is gated on the wire's
          `high_need` boolean, never on taste. */}
      <div className="esckick">
        {loud ? 'high need · unreached' : 'unreached'}
      </div>
      {/* the WHO — the member ref, machine identity (mono), the row's
          headline. The one piece of person-data on this seat. */}
      <div className="escwho">{e.member_ref}</div>
      {/* the WHY — the human voice. */}
      <div className="escwhy">{why(e.reason)}</div>
      {/* the notice it belongs to — the accountable owner, its class, its age.
          `harm_correction` is load-bearing: this unreached person is a HARMED
          person owed a confession. Context shown honestly, `None` said plainly,
          never faked. */}
      <div className="escmeta">
        {e.notice_owner_ref ? (
          <>notice owned by <span className="mono">{e.notice_owner_ref}</span></>
        ) : (
          <>this notice’s context is not readable from this seat</>
        )}
        {e.notice_harm_correction
          && ' · a harm correction: this person is owed an apology'}
        {e.notice_urgency && (
          <> {'·'} <span className="mono">{e.notice_urgency}</span></>
        )}
        {' · waiting '}
        <span className="mono">{age(e.opened_at)}</span>
      </div>
    </div>
  )
}

export function Escalations() {
  const [data, setData] = useState<OpenEscalations | null>(null)
  const [refused, setRefused] = useState<string | null>(null)

  useEffect(() => {
    let live = true
    fetch('/api/console/escalations')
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
        if (r.status === 401) {
          throw new Error('no operator is signed in — the last inch names '
            + 'an unreached person, so it answers only to a witnessed seat')
        }
        const body = await r.json().catch(() => null)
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
          setData(d as OpenEscalations)
        } else {
          setRefused('the read answered with no record')
        }
      })
      .catch((err: Error) => { if (live) setRefused(err.message) })
    return () => { live = false }
  }, [])

  // LOADING IS NOTHING (§7.2, DON'T 10) — the shell is painted and this
  // materializes when the read lands. No spinner, no skeleton.
  if (!data && !refused) return null

  return (
    <section className="escalations" aria-label="Unreached — the last inch">
      {refused && (
        // §7.3 / DON'T 2 — an amber admission (Voice 3 limit), NEVER the calm
        // "no one unreached" and NEVER alarm. A surface that showed calm
        // because the read failed would be the false-calm the covenant
        // refuses (posture.py's own law: a limit is admitted, not smoothed).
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
        <p className="esccalm">
          No one is unreached — every notice’s audience has been
          reached, or its last inch is already worked.
        </p>
      )}

      {data && data.escalations.length > 0 && (
        <div className="card esccard">
          {/* the count carries its basis (DON'T 5) — never a bare number. */}
          <div className="escwhat">
            {`${data.escalations.length} unreached · a named human is owed`}
          </div>
          {data.escalations.map((e) => (
            <EscRow key={`${e.notice_id}-${e.member_ref}`} e={e} />
          ))}
        </div>
      )}
    </section>
  )
}
