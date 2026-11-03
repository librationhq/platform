import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react'

import { hasVisibleCharacter } from './reason'

// THE APPEAL LANE — what this campus has not answered, read from
// `GET /api/console/appeals`, each row carrying its one act. The server's order
// is the law's (`appeal.py::open_appeals`, a live hold first) and is never
// re-sorted. The read never says who asked, so neither can this lane. Mounted
// below the dispatcher lane; that placement is flagged for his lock.
//
// DERIVED, NOT DRAWN (ruling 147; C5-8's standard): the Escalations grammar and
// the house hold (§7.5), the mark first in the section, a strike rebuilds it.
// The native `<select>` of the four raw words is a control his drawing lacks:
// flagged for his lock. State, concerns and the holder stay raw and mono.
//
// `record_expired` alone cites a policy; the store answers 409 to one on any
// other outcome, so no other outcome sends the key. No read lists the policies,
// so it is typed and the store's sentence answers a wrong one verbatim.
//
// `should_have_been` HAS A NEXT ACT AND NO SCREEN FOR IT. The result says so
// and promises nothing.

/** `appeal.py::open_appeals`. Never who asked: the read does not carry it. */
export type Appeal = {
  appeal_id: string
  card_id: string
  state: string
  held_by: string | null
  concerns: unknown
  opened_at: string
  overlay: string
}

/** WHO IS AT THE SEAT — a label only; `answered_by` is the session's witnessed
 *  operator, and the body forbids a name. */
export type Seat = { handle: string; display_name: string }

/** THE HOLD'S DURATION (§7.5), the same number as `--dur-hold-sign` and every
 *  sibling's; `test_console_design.py` holds them all equal. */
export const HOLD_MS = 900

/** 0004's `answer_class`, in its order. */
const OUTCOMES = ['covered', 'should_have_been', 'correctly_not_covered', 'record_expired']

/** §5.8's live overlays (`open_appeals` leads with these). */
const LIVE_OVERLAYS = ['engaged', 'contact_attempted']

/** The siblings' elapsed age, body-identical. Kept local, the house's own
 *  convention. */
function age(iso: string): string {
  const opened = new Date(iso).getTime()
  if (Number.isNaN(opened)) return ''
  const mins = Math.max(0, Math.floor((Date.now() - opened) / 60000))
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  return `${Math.floor(hours / 24)}d`
}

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

function AnswerAct(
  { appealId, seat, onCommit, onAnswered, onUnknown }:
  { appealId: string; seat: Seat; onCommit: () => void
    onAnswered: (by: string, word: string) => void; onUnknown: () => void },
) {
  const [outcome, setOutcome] = useState('')
  const [policy, setPolicy] = useState('')
  const [reason, setReason] = useState('')
  const [sending, setSending] = useState(false)
  const [refused, setRefused] = useState<string | null>(null)
  const [policyRefused, setPolicyRefused] = useState(false)
  const refusedRef = useRef<HTMLParagraphElement>(null)
  useEffect(() => { if (refused) refusedRef.current?.focus() }, [refused])

  const expired = outcome === 'record_expired'
  const ready = outcome !== '' && hasVisibleCharacter(reason)
    && (!expired || hasVisibleCharacter(policy)) && !sending

  async function commit() {
    setSending(true)
    setRefused(null)
    setPolicyRefused(false)
    onCommit()
    let r: Response
    try {
      r = await fetch(`/api/console/appeals/${appealId}/answer`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        // `AppealAnswerIn`'s fields, as typed. A policy on any other outcome
        // is a 409, so it rides only on `record_expired`.
        body: JSON.stringify(expired ? { outcome, reason, policy } : { outcome, reason }),
      })
    } catch {
      onUnknown()
      setSending(false)
      return
    }
    try {
      if (!r.ok) {
        const parsed = await r.json().catch(() => null)
        // A control character's 422 has a LIST, not a sentence.
        const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
        throw new Error(detail || `the act was refused (${r.status})`)
      }
      const answered = await r.json().catch(() => null)
      if (typeof answered?.answered_by !== 'string' || typeof answered?.outcome !== 'string') {
        onUnknown()
      } else {
        onAnswered(answered.answered_by, answered.outcome)
      }
    } catch (err) {
      setRefused((err as Error).message)
      if (expired && r.status === 409) setPolicyRefused(true)
    } finally {
      setSending(false)
    }
  }

  const weight = `answer-weight-${appealId}`
  const refusedId = `answer-refused-${appealId}`
  return (
    <>
      <label className="reasonlabel" htmlFor={`answer-outcome-${appealId}`}>Outcome</label>
      <select
        id={`answer-outcome-${appealId}`} className="reasonin mono"
        value={outcome} required disabled={sending}
        onChange={(ev) => setOutcome(ev.target.value)}
      >
        <option value="">choose</option>
        {OUTCOMES.map((o) => <option key={o} value={o}>{o}</option>)}
      </select>
      {expired && (
        <>
          <label className="reasonlabel" htmlFor={`answer-policy-${appealId}`}>
            The retention policy it expired under
          </label>
          <input
            id={`answer-policy-${appealId}`} className="reasonin"
            value={policy} maxLength={200} required disabled={sending}
            aria-invalid={policyRefused}
            aria-describedby={policyRefused ? refusedId : undefined}
            onChange={(ev) => { setPolicy(ev.target.value); setPolicyRefused(false) }}
          />
        </>
      )}
      <label className="reasonlabel" htmlFor={`answer-reason-${appealId}`}>
        Why this is the answer, in your words
      </label>
      <input
        id={`answer-reason-${appealId}`} className="reasonin"
        value={reason} maxLength={2000} required disabled={sending}
        onChange={(ev) => setReason(ev.target.value)}
      />
      <HoldToSign
        ready={ready}
        label="Hold to answer this appeal"
        small={`answered by ${seat.display_name} · reason required · sealed`}
        weightId={weight}
        onCommit={commit}
      >
        <p className="wnote" id={weight}>
          <b>The person who asked reads this outcome's own sentence. Your typed reason stays on the record.</b>
          {' '}<span className="exportnote">DRAFT — not seated</span>{' '}
          The hold is the weight.
        </p>
      </HoldToSign>
      <p className="refused" role="status" tabIndex={-1} id={refusedId} ref={refusedRef}>{refused}</p>
    </>
  )
}

function Row(
  { a, seat, onCommit, onAnswered, onUnknown }:
  { a: Appeal; seat: Seat | null; onCommit: () => void
    onAnswered: (by: string, word: string) => void; onUnknown: () => void },
) {
  const [open, setOpen] = useState(false)
  const live = LIVE_OVERLAYS.includes(a.overlay)
  const who = `appeal-who-${a.appeal_id}`
  const why = `appeal-why-${a.appeal_id}`
  return (
    <div className="card esccard">
      <div className={live ? 'esc high' : 'esc'}>
        <div className="esckick">
          <span className="mono">{a.state}</span>
          {a.overlay !== 'none' && <> · overlay: <span className="mono">{a.overlay}</span></>}
        </div>
        <div className="escwho" id={who}>
          {a.held_by ? <>held by <span className="mono">{a.held_by}</span></> : 'held by no one'}
        </div>
        <div className="escwhy mono" id={why}>{JSON.stringify(a.concerns)}</div>
        <div className="escmeta">waiting <span className="mono">{age(a.opened_at)}</span></div>
        <div className="escact">
          <a className="quiet" href={`/console?card=${a.card_id}`} aria-describedby={`${who} ${why}`}>
            Open the case-room
          </a>
          {!seat && (
            <p className="unsigned">
              Asking is free; acting signs your name. Sign in to answer this appeal.
            </p>
          )}
          {seat && (
            <>
              {' '}
              <button
                type="button"
                className="quiet"
                aria-expanded={open}
                aria-describedby={`${who} ${why}`}
                onClick={() => setOpen(!open)}
              >
                Answer this appeal
              </button>
              {open && (
                <AnswerAct
                  appealId={a.appeal_id}
                  seat={seat}
                  onCommit={onCommit}
                  onAnswered={onAnswered}
                  onUnknown={onUnknown}
                />
              )}
            </>
          )}
        </div>
      </div>
    </div>
  )
}

function valid(d: unknown): d is { appeals: Appeal[] } {
  const p = d as { appeals: Appeal[] }
  return Boolean(p) && Array.isArray(p.appeals) && p.appeals.every(
    (a) => a && typeof a.appeal_id === 'string' && typeof a.card_id === 'string'
      && typeof a.state === 'string' && typeof a.overlay === 'string'
      && typeof a.opened_at === 'string')
}

async function readAppeals(): Promise<Appeal[]> {
  const r = await fetch('/api/console/appeals').catch(() => null)
  if (!r) throw new Error('the read did not arrive')
  if (r.status === 401) {
    throw new Error('no operator is signed in — an appeal answers only to a witnessed seat')
  }
  if (!r.ok) {
    const parsed = await r.json().catch(() => null)
    const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
    throw new Error(detail || `the read failed (${r.status})`)
  }
  const d = await r.json().catch(() => null)
  if (!valid(d)) throw new Error('the read answered with no record')
  return d.appeals
}

export function Appeals({ seat = null }: { seat?: Seat | null } = {}) {
  const [appeals, setAppeals] = useState<Appeal[] | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  // A RE-READ AFTER EVERY ACT: the row leaves because the record says so.
  const [acted, setActed] = useState(0)
  const [committed, setCommitted] = useState(false)
  const [said, setSaid] = useState<string | null>(null)
  const saidRef = useRef<HTMLParagraphElement>(null)
  useEffect(() => { if (said) saidRef.current?.focus() }, [said])

  useEffect(() => {
    let live = true
    readAppeals()
      .then((d) => {
        if (!live) return
        setRefused(null)
        setAppeals(d)
      })
      .catch((e: Error) => { if (live) setRefused(e.message) })
    return () => { live = false }
  }, [acted])

  const onCommit = useCallback(() => {
    setCommitted(true)
    setSaid(null)
  }, [])
  const onAnswered = useCallback((by: string, word: string) => {
    setSaid(word === 'should_have_been'
      ? `Answered by ${by}: ${word}. Its correction is this seat's next act, and that act has no screen yet.`
      : `Answered by ${by}: ${word}.`)
    setActed((n) => n + 1)
  }, [])
  const onUnknown = useCallback(() => {
    setSaid("The act's answer did not arrive. It may have landed; the appeals are read again.")
    setActed((n) => n + 1)
  }, [])

  if (appeals === null && refused === null) return null // LOADING IS NOTHING (§7.2)

  const head = (
    <>
      <p className="exportnote">DRAFT, not locked</p>
      {committed && (
        <p className="esccalm" role="status" aria-live="polite" tabIndex={-1} ref={saidRef}>
          {said}
        </p>
      )}
    </>
  )
  if (refused !== null || appeals === null) {
    return (
      <section className="appeals" aria-label="Appeals waiting for an answer">
        {head}
        {/* §7.3 / DON'T 2: amber attention carrying the sentence, never the calm. */}
        <p className="escrefused" role="status">
          <b>the appeals could not be read</b> — {refused}
        </p>
      </section>
    )
  }
  if (appeals.length === 0) {
    return (
      <section className="appeals" aria-label="Appeals waiting for an answer">
        {head}
        <p className="esccalm">no appeals waiting</p>
      </section>
    )
  }
  return (
    <section className="appeals" aria-label="Appeals waiting for an answer">
      {head}
      {appeals.map((a) => (
        <Row
          key={a.appeal_id}
          a={a}
          seat={seat}
          onCommit={onCommit}
          onAnswered={onAnswered}
          onUnknown={onUnknown}
        />
      ))}
    </section>
  )
}
