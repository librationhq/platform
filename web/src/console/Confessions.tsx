import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react'

// THE CONFESSION CARD — one card for each sealed correction that names a notice
// and that no notice yet carries. Card-scoped under `?card=`, directly after the
// case-room, and it renders nothing when no act applies (§7.1), except a live
// result. A send act, so it takes the hold ceremony (DON'T 9).
//
// DERIVED, NOT DRAWN (ruling 147; C5-8's standard): the Escalations grammar, the
// mark first in the section, a strike rebuilds it. The native `datetime-local`
// is a control his drawing lacks: flagged for his lock.
//
// THE SIGNER IS NOT THE SEAT (§11-A39, his open flag; this screen does not decide
// it). The approver is the correction's `actor_ref`, off the chain; this seat
// sets the clock and nothing else. So the body carries no reason and no approver
// (`ConfessIn`), and the line and the result name both from the record.
//
// THE EXPIRY CARRIES ITS ZONE. The route compares it with an aware `now`, so a
// naive value must never leave here. It is `new Date(local).toISOString()`, with
// no default and an invalid date never arming.
//
// WHAT THE READ CANNOT TELL. The ledger read carries payload KEYS and withholds
// values (§11-A22), so a correction naming nobody harmed still gets a card and
// the store's 409 speaks. A correction staged and not folded has no entry yet.
// `notices.correction_event_id` is written by C1b with the very id the route
// took, so "no notice carries it" is the right test of a confessed correction.
// ponytail: an unarmed orphan notice (`authorize_confession_send` deliberately
// does not refuse on one) also reads as carried, and hides the card; a read
// that says whether a notice is armed would lift that.

/** `console/ledger.py::LedgerEntry`, the fields this card reads. */
type Entry = {
  event_id: string
  seq: number
  literal: string
  actor_ref: string
  payload_keys: string[]
  recorded_at: string
}

/** WHO IS AT THE SEAT — a label only: the route's `authorized_by` comes from the
 *  session, and the body names nobody. */
export type Seat = { handle: string; display_name: string }

/** THE HOLD'S DURATION (§7.5), the same number as `--dur-hold-sign` and every
 *  sibling's; `test_console_design.py` holds them all equal. */
export const HOLD_MS = 900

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

/** The zone-carrying form of a `datetime-local` value, or null. */
function zoned(local: string): string | null {
  const when = new Date(local)
  return local !== '' && !Number.isNaN(when.getTime()) ? when.toISOString() : null
}

/** The act posts no reason: the correction's own reason is the approval's, so a
 *  second box would let another sentence ride under that signature. */
function ConfessAct(
  { cardId, entry, seat, onCommit, onAuthorized, onUnknown }:
  { cardId: string; entry: Entry; seat: Seat; onCommit: () => void
    onAuthorized: (approvedBy: string, authorizedBy: string) => void
    onUnknown: () => void },
) {
  const [local, setLocal] = useState('')
  const [sending, setSending] = useState(false)
  const [refused, setRefused] = useState<string | null>(null)
  const [expiryRefused, setExpiryRefused] = useState(false)
  const refusedRef = useRef<HTMLParagraphElement>(null)
  useEffect(() => { if (refused) refusedRef.current?.focus() }, [refused])

  const expiry = zoned(local)
  const ready = expiry !== null && !sending

  async function commit() {
    setSending(true)
    setRefused(null)
    setExpiryRefused(false)
    onCommit()
    let r: Response
    try {
      r = await fetch(`/api/console/cards/${cardId}/confessions`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ correction_event_id: entry.event_id, expiry }),
      })
    } catch {
      onUnknown()
      setSending(false)
      return
    }
    try {
      if (!r.ok) {
        const parsed = await r.json().catch(() => null)
        const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
        throw new Error(detail || `the act was refused (${r.status})`)
      }
      const answered = await r.json().catch(() => null)
      if (typeof answered?.approved_by !== 'string' || typeof answered?.authorized_by !== 'string') {
        onUnknown()
      } else {
        onAuthorized(answered.approved_by, answered.authorized_by)
      }
    } catch (err) {
      setRefused((err as Error).message)
      if (r.status === 422) setExpiryRefused(true)
    } finally {
      setSending(false)
    }
  }

  const weight = `confess-weight-${entry.event_id}`
  const refusedId = `confess-refused-${entry.event_id}`
  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={`expiry-${entry.event_id}`}>
        When this apology stops being in effect
      </label>
      <input
        id={`expiry-${entry.event_id}`}
        className="reasonin"
        type="datetime-local"
        value={local}
        required
        disabled={sending}
        aria-invalid={expiryRefused}
        aria-describedby={expiryRefused ? refusedId : undefined}
        onChange={(ev) => { setLocal(ev.target.value); setExpiryRefused(false) }}
      />
      <HoldToSign
        ready={ready}
        label="Hold to authorize the confession"
        small={`signs ${entry.actor_ref} · clock set by ${seat.display_name} · sealed`}
        weightId={weight}
        onCommit={commit}
      >
        <p className="wnote" id={weight}>
          <b>Authorizes the apology to the people it named. A live STOP is not passed; that person becomes a last-inch task.</b>
          {' '}<span className="exportnote">DRAFT — not seated</span>{' '}
          The hold is the weight.
          <span className="wmeta">an authorization through the fence, never a delivery</span>
        </p>
      </HoldToSign>
      <p className="refused" role="status" tabIndex={-1} id={refusedId} ref={refusedRef}>{refused}</p>
    </div>
  )
}

function validLedger(d: unknown): d is { entries: Entry[] } {
  const p = d as { entries: Entry[] }
  return Boolean(p) && Array.isArray(p.entries) && p.entries.every(
    (e) => e && typeof e.event_id === 'string' && typeof e.literal === 'string'
      && typeof e.actor_ref === 'string' && Array.isArray(e.payload_keys))
}

type NoticeRow = { confession: { correction_event_id: string } | null }

function validNotices(d: unknown): d is { notices: NoticeRow[] } {
  const p = d as { notices: NoticeRow[] }
  return Boolean(p) && Array.isArray(p.notices) && p.notices.every((n) => n && 'confession' in n)
}

async function readJson(url: string): Promise<unknown> {
  const r = await fetch(url).catch(() => null)
  if (!r) throw new Error('the read did not arrive')
  if (r.status === 401) {
    throw new Error('no operator is signed in — a confession answers only to a witnessed seat')
  }
  if (!r.ok) {
    const parsed = await r.json().catch(() => null)
    const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
    throw new Error(detail || `the read failed (${r.status})`)
  }
  return r.json().catch(() => null)
}

/** The ledger first, and the notices only when a correction stands: the notices
 *  read is open, and sign-in must re-read no open read (PR-34). */
async function readWaiting(cardId: string): Promise<Entry[]> {
  const ledger = await readJson(`/api/console/cards/${cardId}/ledger`)
  if (!validLedger(ledger)) throw new Error('the read answered with no record')
  const corrections = ledger.entries.filter((e) => e.literal === 'correction.issued'
    && e.payload_keys.includes('corrects_notice_id'))
  if (corrections.length === 0) return []
  const notices = await readJson(`/api/console/cards/${cardId}/notices`)
  if (!validNotices(notices)) throw new Error('the read answered with no record')
  const carried = notices.notices.map((n) => n.confession && n.confession.correction_event_id)
  return corrections.filter((e) => !carried.includes(e.event_id))
}

export function Confessions({ cardId, seat = null }: { cardId: string; seat?: Seat | null }) {
  const [waiting, setWaiting] = useState<Entry[] | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  // A RE-READ AFTER EVERY ACT: the card leaves because the notice now carries it.
  const [acted, setActed] = useState(0)
  const [committed, setCommitted] = useState(false)
  const [said, setSaid] = useState<string | null>(null)
  const saidRef = useRef<HTMLParagraphElement>(null)
  useEffect(() => { if (said) saidRef.current?.focus() }, [said])

  useEffect(() => {
    let live = true
    readWaiting(cardId)
      .then((w) => {
        if (!live) return
        setRefused(null)
        setWaiting(w)
      })
      .catch((e: Error) => { if (live) setRefused(e.message) })
    return () => { live = false }
  }, [cardId, acted])

  const onCommit = useCallback(() => {
    setCommitted(true)
    setSaid(null)
  }, [])
  const onAuthorized = useCallback((approvedBy: string, authorizedBy: string) => {
    setSaid(`Confession authorized. It is signed by ${approvedBy}; the clock was set by ${authorizedBy}.`)
    setActed((n) => n + 1)
  }, [])
  const onUnknown = useCallback(() => {
    setSaid("The act's answer did not arrive. It may have landed; this card is read again.")
    setActed((n) => n + 1)
  }, [])

  // LOADING IS NOTHING (§7.2), and no act applying is nothing (§7.1).
  if (waiting === null && refused === null) return null
  if (refused === null && waiting !== null && waiting.length === 0 && !committed) return null

  return (
    <section className="confessions" aria-label="Corrections waiting for their confession">
      <p className="exportnote">DRAFT, not locked</p>
      {committed && (
        <p className="esccalm" role="status" aria-live="polite" tabIndex={-1} ref={saidRef}>
          {said}
        </p>
      )}
      {refused !== null && (
        <p className="escrefused" role="status">
          <b>this card's corrections could not be read</b> — {refused}
        </p>
      )}
      {refused === null && waiting !== null && waiting.map((e) => (
        <div className="card esccard" key={e.event_id}>
          <div className="esc">
            <div className="esckick">a correction waiting for its apology</div>
            <div className="escwho">named by <span className="mono">{e.actor_ref}</span></div>
            <div className="escwhy">
              <b>Its words, the people it names and its notice are withheld from this seat.</b>
              {' '}<span className="exportnote">DRAFT — not seated</span>
            </div>
            <div className="escmeta">
              <span className="mono">{e.literal}</span>
              {' · '}<span className="mono">{e.seq}</span>
              {' · '}<span className="mono">{e.recorded_at}</span>
            </div>
            {seat ? (
              <ConfessAct
                cardId={cardId}
                entry={e}
                seat={seat}
                onCommit={onCommit}
                onAuthorized={onAuthorized}
                onUnknown={onUnknown}
              />
            ) : (
              <p className="unsigned">
                Asking is free; acting signs your name. Sign in to authorize this confession.
              </p>
            )}
          </div>
        </div>
      ))}
    </section>
  )
}
