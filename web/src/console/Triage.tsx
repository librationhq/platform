import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react'

import { hasVisibleCharacter } from './reason'

// RATIFY, ON THE QUEUE ROW — the act a card the mind could not finish is
// waiting for, in the row Storm already draws (§5.4's drawn case card carries
// its act). `Storm.tsx` gains no human string: every word of the region lives
// here, and the result reaches Storm through `announce`.
//
// DERIVED, NOT DRAWN (ruling 147; C5-8's standard): the Escalations grammar and
// the house hold (§7.5), the mark first in each row's region, a strike rebuilds
// it. The native `<select>` and `<datalist>` are controls his drawing lacks, so
// they go to his lock as controls, flagged rather than avoided.
//
// NOTHING IS PRE-SELECTED. `safety_adjacent` overrides a member's routine
// opt-out, so a default would un-reach a person (`RatifyIn`). The hold does not
// arm until each fact is a person's, and what the mind proposed is offered in
// a list a person picks from: selecting is their act, and nothing is filled in.
//
// `triaged` IS TWO FACTS. The queue row cannot tell ratified from not, a second
// ratification supersedes the first, and the store seals which it was. So the
// opener stays after a ratify and the face says so. The result claims no route:
// the worker's beat does that, and an unknown class or place ends in an
// exception whose act has no screen yet.
//
// THE SEAT: `session` is the shell's whole state. Loading or errored renders
// no opener and no unsigned sentence; only the mark and the door.

export type Session =
  | { at: 'loading' }
  | { at: 'in'; who: { tenant_id: string; operator_id: string; handle: string; display_name: string } }
  | { at: 'out' }
  | { at: 'error' }

/** THE HOLD'S DURATION (§7.5), the same number as `--dur-hold-sign` and every
 *  sibling's; `test_console_design.py` holds them all equal. */
export const HOLD_MS = 900

/** The two bases this act is lawful from (`statespec/model.py`'s guard).
 *  Spelled once, here, the `Holds.tsx` precedent. */
const RATIFIABLE = ['triage_review', 'triaged']

/** `RatifyIn`'s `urgency`, in U4's order. */
const URGENCIES = ['routine', 'elevated', 'urgent', 'critical']

function HoldToSign(
  { ready, label, small, weightId, onCommit, children }:
  { ready: boolean; label: string; small: string; weightId: string
    onCommit: () => void; children: ReactNode },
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
        <small>{small}</small>
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      {children}
    </div>
  )
}

type Proposal = { classes: string[]; places: string[]; said: string[]; withheld: string[] }

/** A row may hold any JSON shape (`EvidenceRow.claim` is `object | None`, and
 *  `ai_runs.output` has no object constraint), so each field is narrowed here. */
function narrow(rows: unknown[]): Proposal {
  const out: Proposal = { classes: [], places: [], said: [], withheld: [] }
  for (const raw of rows) {
    const row = raw as { step?: unknown; evidence_withheld?: unknown; claim?: unknown }
    if (!row || (row.step !== 'u2' && row.step !== 'u3')) continue
    if (row.evidence_withheld === true) {
      if (!out.withheld.includes(row.step)) out.withheld.push(row.step)
      continue
    }
    const claim = row.claim as { leaf?: unknown; candidates?: unknown } | null
    if (!claim || typeof claim !== 'object') continue
    if (row.step === 'u2' && typeof claim.leaf === 'string') {
      out.classes.push(claim.leaf)
      out.said.push(`u2 · ${claim.leaf}`)
    }
    if (row.step === 'u3' && Array.isArray(claim.candidates)) {
      for (const c of claim.candidates as Array<{ entity_ref?: unknown; rank?: unknown; score?: unknown } | null>) {
        if (c && typeof c.entity_ref === 'string') {
          out.places.push(c.entity_ref)
          out.said.push(`u3 · ${c.entity_ref} · rank ${String(c.rank)} · score ${String(c.score)}`)
        }
      }
    }
  }
  return out
}

/** `GET …/evidence`, read when the face opens. Unreadable earns an admission,
 *  and the form still works. */
async function readEvidence(url: string): Promise<Proposal> {
  const r = await fetch(url).catch(() => null)
  if (!r) throw new Error('the read did not arrive')
  if (!r.ok) {
    const parsed = await r.json().catch(() => null)
    const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
    throw new Error(detail || `the read failed (${r.status})`)
  }
  const rows = await r.json().catch(() => null)
  if (!Array.isArray(rows)) throw new Error('the read answered with no record')
  return narrow(rows)
}

/** The act's face. A refusal stays in its pre-mounted region with every typed
 *  field; a rejected fetch asks for a read, never a replay. */
function RatifyFace(
  { cardId, name, onCommit, onRatified, onUnknown }:
  { cardId: string; name: string; onCommit: () => void
    onRatified: () => void; onUnknown: () => void },
) {
  const [issueClass, setIssueClass] = useState('')
  const [place, setPlace] = useState('')
  const [urgency, setUrgency] = useState('')
  const [safety, setSafety] = useState('')
  const [reason, setReason] = useState('')
  const [sending, setSending] = useState(false)
  const [refused, setRefused] = useState<string | null>(null)
  const refusedRef = useRef<HTMLParagraphElement>(null)
  useEffect(() => { if (refused) refusedRef.current?.focus() }, [refused])

  const [mind, setMind] = useState<Proposal | null>(null)
  const [mindRefused, setMindRefused] = useState<string | null>(null)
  useEffect(() => {
    let live = true
    readEvidence(`/api/console/cards/${cardId}/evidence`)
      .then((p) => { if (live) setMind(p) })
      .catch((e: Error) => { if (live) setMindRefused(e.message) })
    return () => { live = false }
  }, [cardId])

  const ready = hasVisibleCharacter(issueClass) && hasVisibleCharacter(place)
    && urgency !== '' && safety !== '' && hasVisibleCharacter(reason) && !sending

  async function commit() {
    setSending(true)
    setRefused(null)
    onCommit()
    let r: Response
    try {
      r = await fetch(`/api/console/cards/${cardId}/ratify`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        // EXACTLY `RatifyIn`'s FIELDS, as typed, and a real boolean. The human
        // comes from the session; a name here is refused.
        body: JSON.stringify({
          issue_class: issueClass, entity_ref: place, urgency,
          safety_adjacent: safety === 'yes', reason,
        }),
      })
    } catch {
      onUnknown()
      setSending(false)
      return
    }
    try {
      if (!r.ok) {
        const parsed = await r.json().catch(() => null)
        // A validation 422's detail is a LIST, not a sentence.
        const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
        throw new Error(detail || `the act was refused (${r.status})`)
      }
      onRatified()
    } catch (err) {
      setRefused((err as Error).message)
    } finally {
      setSending(false)
    }
  }

  const weight = `ratify-weight-${cardId}`
  const safetyNote = `ratify-safety-note-${cardId}`
  const classes = `ratify-classes-${cardId}`
  const places = `ratify-places-${cardId}`
  return (
    <>
      {mindRefused && (
        <p className="escrefused" role="status">
          <b>what the mind proposed could not be read</b> — {mindRefused}
        </p>
      )}
      {mind && mind.said.length > 0 && (
        <p className="escmeta">
          the mind proposed {mind.said.map((line, i) => (
            <span key={line}>{i > 0 ? ' · ' : ''}<span className="mono">{line}</span></span>
          ))}
        </p>
      )}
      {mind && mind.withheld.length > 0 && (
        <p className="escmeta">
          <b>The mind's evidence for {mind.withheld.join(' and ')} is withheld from this seat.</b>
          {' '}<span className="exportnote">DRAFT — not seated</span>
        </p>
      )}
      {mind && mind.said.length === 0 && mind.withheld.length === 0 && (
        <p className="escmeta">No proposal from the mind is on record. Type what you judge.</p>
      )}
      <label className="reasonlabel" htmlFor={`ratify-class-${cardId}`}>Issue class</label>
      <input
        id={`ratify-class-${cardId}`} className="reasonin" list={classes}
        value={issueClass} maxLength={200} required disabled={sending}
        onChange={(ev) => setIssueClass(ev.target.value)}
      />
      <datalist id={classes}>
        {mind && mind.classes.map((c) => <option key={c} value={c} />)}
      </datalist>
      <label className="reasonlabel" htmlFor={`ratify-place-${cardId}`}>
        The one place it is about, by its ref
      </label>
      <input
        id={`ratify-place-${cardId}`} className="reasonin" list={places}
        value={place} maxLength={200} required disabled={sending}
        onChange={(ev) => setPlace(ev.target.value)}
      />
      <datalist id={places}>
        {mind && mind.places.map((p) => <option key={p} value={p} />)}
      </datalist>
      <label className="reasonlabel" htmlFor={`ratify-urgency-${cardId}`}>Urgency</label>
      <select
        id={`ratify-urgency-${cardId}`} className="reasonin mono"
        value={urgency} required disabled={sending}
        onChange={(ev) => setUrgency(ev.target.value)}
      >
        <option value="">choose</option>
        {URGENCIES.map((u) => <option key={u} value={u}>{u}</option>)}
      </select>
      <label className="reasonlabel" htmlFor={`ratify-safety-${cardId}`}>Safety-adjacent</label>
      <select
        id={`ratify-safety-${cardId}`} className="reasonin"
        value={safety} required disabled={sending} aria-describedby={safetyNote}
        onChange={(ev) => setSafety(ev.target.value)}
      >
        <option value="">choose</option>
        <option value="yes">yes</option>
        <option value="no">no</option>
      </select>
      <p className="wnote" id={safetyNote}>
        <b>Yes lets its notice reach people who opted out of routine notices.</b>
        {' '}<span className="exportnote">DRAFT — not seated</span>
      </p>
      <label className="reasonlabel" htmlFor={`ratify-reason-${cardId}`}>
        Why these claims are right, in your words
      </label>
      <input
        id={`ratify-reason-${cardId}`} className="reasonin"
        value={reason} maxLength={512} required disabled={sending}
        onChange={(ev) => setReason(ev.target.value)}
      />
      <HoldToSign
        ready={ready}
        label="Hold to ratify"
        small={`ratified by ${name} · reason required · sealed`}
        weightId={weight}
        onCommit={commit}
      >
        <p className="wnote" id={weight}>
          <b>A named person owns these claims.</b>
          {' '}<span className="exportnote">DRAFT — not seated</span>{' '}
          The hold is the weight.
          <span className="wmeta">a later ratification supersedes this one, and the record says so</span>
          <span className="wmeta">routing is the worker's beat, not this act</span>
          <span className="wmeta">
            an unknown class or place ends in <span className="mono">routing_exception</span>, whose act has no screen yet
          </span>
        </p>
      </HoldToSign>
      <p className="refused" role="status" tabIndex={-1} ref={refusedRef}>{refused}</p>
    </>
  )
}

/** One row's act region. Storm keys it on the seat's identity triple, so a
 *  changed seat drops a draft and re-reads nothing. */
export function TriageActs(
  { cardId, base, session, describedBy, onCommit, announce, onActed }:
  { cardId: string; base: string; session: Session; describedBy: string
    onCommit: () => void; announce: (said: string) => void; onActed: () => void },
) {
  const [open, setOpen] = useState(false)
  const lawful = RATIFIABLE.includes(base)
  return (
    <div className="escact">
      <p className="exportnote">DRAFT, not locked</p>
      <a className="quiet" href={`/console?card=${cardId}`} aria-describedby={describedBy}>
        Open the case-room
      </a>
      {lawful && session.at === 'out' && (
        <p className="unsigned">
          Asking is free; acting signs your name. Sign in to act on this card.
        </p>
      )}
      {lawful && session.at === 'in' && (
        <>
          {' '}
          <button
            type="button"
            className="quiet"
            aria-expanded={open}
            aria-describedby={describedBy}
            onClick={() => setOpen(!open)}
          >
            Ratify this card
          </button>
          {open && (
            <RatifyFace
              cardId={cardId}
              name={session.who.display_name}
              onCommit={onCommit}
              onRatified={() => {
                setOpen(false)
                announce(`Ratified by ${session.who.display_name}.`)
                onActed()
              }}
              onUnknown={() => {
                announce("The act's answer did not arrive. It may have landed; the queue is read again.")
                onActed()
              }}
            />
          )}
        </>
      )}
    </div>
  )
}
