import { useCallback, useEffect, useRef, useState } from 'react'

import { TriageActs, type Session } from './Triage'

/** Screen 2 · STORM — the operator queue, drawn whole.
 *
 *  LOCKED by the founder 2026-08-11 ("Locked — build it") and landed
 *  R-4 (2026-08-28, the residue arc): `GET /api/console/queue` — §10's
 *  read, BUILT server-side since 0015→0038 and fetched by nothing until
 *  this screen — drawn in the law's own order (`spine.triage_rank`; this
 *  surface never re-sorts: "a queue that reorders itself without saying
 *  why is not something a person can trust at 2 AM").
 *
 *  **IN THE ESCALATIONS GRAMMAR, BY C5-8's OWN STANDARD** (the R-4
 *  door's F2): the quarantine's precedent is the law here — "reusing the
 *  last-inch surface's exact shape, inventing no visual language he did
 *  not draw." A first cut minted a q* dialect no stylesheet rule knew;
 *  this one declares rows `.esc`/`.esc.high`, kicker `.esckick`,
 *  headline `.escwho`, body `.escwhy`, meta `.escmeta`, calm `.esccalm`,
 *  admission `.escrefused` — one rule per atom, the amber-never-alarm
 *  guard inheriting by construction. The ONE styled class this screen
 *  adds is `.stormbrief`, which is not invention but the drawn storm
 *  brief itself (DESIGN.md L116: `--fs-act`, max 720px) given the rule
 *  the drawing already specified.
 *
 *  ~~READ-ONLY, deliberately: the acts a row invites (ratify, not-campus,
 *  handoff) have their API doors; their SURFACES are the act
 *  ceremonies' own arc. Drawing the queue and drawing the acts are
 *  different rights.~~ — CORRECTED 2026-11-03 (operator-screens-1, ruling
 *  147): a row now carries the region in `Triage.tsx`, ratify and the
 *  case-room door. Its other acts have their API doors and no surface yet.
 *  This file gains no human string for it; the words live there, and the
 *  result reaches the region below through `announce`.
 *
 *  LOADING IS NOTHING (§7.2, DON'T 10 — the siblings' own law;
 *  ~~an explicit loading state is DESIGN.md A5b's open flag, HIS call,
 *  and a first cut silently took the flagged-open side with
 *  "reading…"~~ — RETIRED 2026-08-29 (the 4AM council): A5b is CLOSED,
 *  ruled loading-is-nothing on his own §7.2, and this screen already
 *  shipped the ruled side. Struck rather than deleted — the old words
 *  are kept for the reason they were right while the flag stood.)
 *
 *  **⚑ FLAGGED, NOT SMUGGLED (§11-A42, the quarantine's precedent):
 *  every HUMAN sentence on this screen is mine, listed for his hand:**
 *  the calm ("no cards waiting"), the brief's sentence
 *  ("N cards waiting for a person…"), the shield line
 *  ("content withheld — elevated shield"), the shred line ("the member
 *  erased their words"), the floor sentence ("floored — §5.1a lifted this card"), the stale word
 *  ("stale escalation open"), the overlay word ("overlay: …"), and the
 *  report-count word ("N reports"), and the amber LEAD ("the queue could
 *  not be read") — the brief's FORM is Voice 1's drawn grammar with the
 *  needs clause; only its words are mine. Chrome, not
 *  wire words; they say what happened to the RECORD, never what any
 *  person was or was not told.
 */

type Backlog = {
  waiting: number
  waiting_tripwire: number
  oldest_enqueued_at: string | null
  waiting_deferred: number
}

type QueueRow = {
  card_id: string
  base: string
  resolve: string
  protect: string
  overlay: string
  stale_pending: boolean
  report_id: string
  source_channel: string
  verification_tier: string
  intake_priority: string
  intake_rank: number
  received_at: string
  occurred_at: string | null
  content_withheld: boolean
  content_text: string | null
  assist_state: string
  floored: boolean
  card_created_at: string
  content_shredded: boolean
  report_count: number
}

type QueuePage = {
  rows: QueueRow[]
  total: number
  backlog: Backlog
  assist_banner: string | null
}

/** THE ELAPSED AGE — the siblings' helper, body-identical (NaN → '',
 *  clamped at 0, LARGEST UNIT ONLY — the coarse rung is deliberate and
 *  its refinement is docketed and his; `Escalations.tsx:82-91` carries
 *  the whole argument). Kept local, the `CaseRoom.tsx`/`Ledger.tsx`
 *  precedent: reaching into another's helper is the coupling the house
 *  declines. */
function age(iso: string): string {
  const opened = new Date(iso).getTime()
  if (Number.isNaN(opened)) return ''
  const mins = Math.max(0, Math.floor((Date.now() - opened) / 60000))
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  return `${Math.floor(hours / 24)}d`
}

/** What the operator reads where the member's words would be. Three
 *  DIFFERENT FACTS, rendered as themselves — and shredded outranks
 *  withheld when both are true (0029 exists precisely because the shred
 *  signal was being lost behind the shield): the member's own act is
 *  the fact the operator must not misread. */
function words(r: QueueRow): string | null {
  if (r.content_shredded) return 'the member erased their words'
  if (r.content_withheld) return 'content withheld — elevated shield'
  // the wire's own word, raw — no fallback operator composed here
  // (the lexicon tooth's law: an orphan sentence has no entry and no
  // way onto his sheet; the tooth reads RAW BYTES, so even quoting the
  // operator in this comment trips it — the second gate RED of this
  // arc was exactly that). By 0004's NOT NULL + the view's CASE, text
  // is null only on the two flags handled above; if that contract ever
  // breaks, JSX renders null as NOTHING — an honest blank line inside
  // the row, never an invented word.
  return r.content_text
}

function Row(
  { r, session, onCommit, announce, onActed }:
  { r: QueueRow; session: Session; onCommit: () => void
    announce: (said: string) => void; onActed: () => void },
) {
  const who = `row-who-${r.card_id}`
  const why = `row-why-${r.card_id}`
  // The seat's identity triple (`SessionRead`'s): a changed seat drops a draft.
  const seat = JSON.stringify(session.at === 'in'
    ? [session.who.tenant_id, session.who.operator_id, session.who.handle] : null)
  return (
    // `.card.esccard` is the PROVEN GROUND (the R-4 re-door's B1): the
    // esc atoms' contrast pairs are ledgered on `--raised`, and a bare
    // row on the section's `--field` deployed `--struct-text` on a
    // ground no ledger declares — §11-A9's exact class. ONE CARD PER
    // CASE is §5.4's drawn form (each case its own card) — NOT the
    // siblings' composition, which is one section card holding all
    // rows; the door's pass-3 held the per-case form lawful and this
    // comment names the true precedent rather than borrowing theirs.
    <div className="card esccard">
      <div className={r.floored ? 'esc high' : 'esc'}>
      <div className="esckick">
        {/* §5.1a's floor, with its WHY on screen — the queue must say
            when the law reordered it; `.high` carries the warn voice. */}
        {r.floored ? 'floored — §5.1a lifted this card · ' : ''}
        {r.intake_priority}
        {r.overlay !== 'none' ? ` · overlay: ${r.overlay}` : ''}
        {r.stale_pending ? ' · stale escalation open' : ''}
      </div>
      {/* the machine's own composed line — §3.1's machine voice slot:
          where the card stands and what the mind actually did for it
          (a card it never read and one it classified are different
          facts). */}
      <div className="escwho" id={who}>{r.base} · {r.assist_state}</div>
      <div className="escwhy" id={why}>{words(r)}</div>
      <div className="escmeta">
        <span className="mono">{r.source_channel}</span>
        {r.report_count > 1 && (
          <>
            {' · '}
            {/* a lone report and a pattern of six are different desks */}
            <span className="mono">{r.report_count} reports</span>
          </>
        )}
        {' · '}
        <span className="mono">{age(r.received_at)}</span>
      </div>
      <TriageActs
        key={seat}
        cardId={r.card_id}
        base={r.base}
        session={session}
        describedBy={`${who} ${why}`}
        onCommit={onCommit}
        announce={announce}
        onActed={onActed}
      />
      </div>
    </div>
  )
}

/** The storm brief — the drawn summary slot (L116), in VOICE 1's own
 *  law (the R-4 re-door's B2: the voice "narrates in whole sentences
 *  and never lists when it can say", and the clause naming what needs
 *  the human takes the drawn needs register — L117). A first cut
 *  shipped a dot-list and flagged its words while setting aside its
 *  grammar. The arithmetic still tells the WHOLE truth: total waiting,
 *  how many this page shows, and the intake backlog behind the cards
 *  (a LOWER bound by the server's own law — queue.py: "the operator
 *  saw a queue of N with no way to learn that M more were behind
 *  it"). */
function Brief({ d }: { d: QueuePage }) {
  const shown = d.rows.length < d.total
    ? `, ${d.rows.length} shown on this page`
    : ''
  const b = d.backlog
  const held = b.waiting_deferred > 0
    ? `, ${b.waiting_deferred} of them damper-held`
    : ''
  const trip = b.waiting_tripwire > 0
    ? ` (${b.waiting_tripwire} tripwire-tier)`
    : ''
  const backlog = b.waiting > 0
    ? ` — and ${b.waiting} more submission${b.waiting === 1 ? '' : 's'}`
      + `${trip} wait${b.waiting === 1 ? 's' : ''} behind it${held}`
    : ''
  return (
    <p className="stormbrief">
      <span className="needs">
        {d.total} card{d.total === 1 ? '' : 's'} waiting for a person
      </span>
      {shown}
      {backlog}.
    </p>
  )
}

export function Storm({ session = { at: 'loading' } }: { session?: Session } = {}) {
  const [data, setData] = useState<QueuePage | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  // A RE-READ AFTER EVERY ACT, never a local patch. The previous page stays
  // until the new one lands; `session` is no dependency of the read (PR-34).
  const [acted, setActed] = useState(0)
  const onActed = useCallback(() => setActed((n) => n + 1), [])
  // THE RESULT REGION: mounted from the first commit on, empty, in every branch
  // below, so its text is a change inside an existing live region. Focus moves
  // to it, and the re-read cannot take it away.
  const [committed, setCommitted] = useState(false)
  const [said, setSaid] = useState<string | null>(null)
  const saidRef = useRef<HTMLParagraphElement>(null)
  useEffect(() => { if (said) saidRef.current?.focus() }, [said])
  const onCommit = useCallback(() => {
    setCommitted(true)
    setSaid(null)
  }, [])

  useEffect(() => {
    let live = true
    fetch('/api/console/queue')
      .then(async (r) => {
        if (r.ok) return r.json()
        const body = await r.json().catch(() => null)
        const detail = typeof body?.detail === 'string' ? body.detail : null
        throw new Error(detail || `the read failed (${r.status})`)
      })
      .then((d) => {
        if (!live) return
        // A 200 that is not the contract's shape answered nothing —
        // the pin covers the WHOLE page contract (rows AND total AND
        // backlog), because a partial body rendered confidently is the
        // "shorter truth told confidently" queue.py names.
        const p = d as QueuePage
        if (p && Array.isArray(p.rows) && typeof p.total === 'number'
            && p.backlog && typeof p.backlog.waiting === 'number') {
          setRefused(null)
          setData(p)
        } else {
          setRefused('the read answered with no record')
        }
      })
      .catch((e: Error) => {
        if (live) setRefused(e.message)
      })
    return () => {
      live = false
    }
  }, [acted])

  const result = committed && (
    <p className="esccalm" role="status" aria-live="polite" tabIndex={-1} ref={saidRef}>
      {said}
    </p>
  )

  if (refused)
    return (
      // §7.3 / DON'T 2 — amber ATTENTION carrying the server's
      // sentence, never the calm: an unreadable queue reported as "no
      // cards waiting" would be the best possible news about a surface
      // that broke.
      <section className="storm" aria-label="The queue — Screen 2, storm">
        {result}
        <p className="escrefused" role="status">
          <b>the queue could not be read</b> — {refused}
        </p>
      </section>
    )
  if (data === null) return null // LOADING IS NOTHING (§7.2, DON'T 10)
  if (data.rows.length === 0 && data.backlog.waiting === 0
      && !data.assist_banner)
    return (
      // the TRUE calm — only a successful read of an empty queue AND an
      // empty intake backlog may say it.
      <section className="storm" aria-label="The queue — Screen 2, storm">
        {result}
        <p className="esccalm">no cards waiting</p>
      </section>
    )
  return (
    <section className="storm" aria-label="The queue — Screen 2, storm">
      {result}
      {data.assist_banner && (
        // §5.8's named banner, the server's CONSTANT verbatim — "so the
        // surface and the record say the same words." The attention
        // register, reused not forked.
        <p className="escrefused" role="status">{data.assist_banner}</p>
      )}
      <Brief d={data} />
      {data.rows.map((r) => (
        <Row
          key={r.card_id}
          r={r}
          session={session}
          onCommit={onCommit}
          announce={setSaid}
          onActed={onActed}
        />
      ))}
    </section>
  )
}
