import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react'

import { hasVisibleCharacter } from './reason'

// THE HANDOFF LANE — the open emergency handoffs a named human may take, read
// from `GET /api/console/emergency-handoffs` and claimed through its one act.
// A handoff with no owner is a person in an emergency nobody has taken, so the
// shell mounts this above the last inch; that placement is flagged for his
// lock and not ruled here.
//
// DERIVED, NOT DRAWN (ruling 147; C5-8's standard): every atom is the
// Escalations grammar and the house hold (§7.5). It carries the mark, and a
// strike rebuilds it. Machine words stay raw and mono (§3.1): phase, owner
// status, page status, the manual reason and the times. No contact ref and no
// receipt digest is rendered, because no act here needs one.
//
// THE CLAIM IS THE ONE IDEMPOTENT ACT, AND ONLY THIS SCREEN CAN KEEP IT SO.
// `claim_handoff` keys on `request_id`: the same id with the same request
// replays and answers the episode, and the same id with another request is
// `request_conflict`. So an outcome that is unknown (no answer, or a 503) keeps
// its id and locks its reason, in the lane's memory rather than the row's: a
// failed re-read takes the row away, and the row that comes back must still be
// the same question. A new id comes only after a definite refusal, or after a
// re-read showed no owner and the operator closed the face.

/** `triage/handoff.py::_episode`, the fields this lane renders. */
export type Episode = {
  episode_id: string
  card_id: string
  phase: string
  manual_reason: string | null
  first_due_at: string
  next_due_at: string | null
  first_deadline_missed_at: string | null
  recovery_pending: boolean
  page_status: string
  owner_handle: string | null
  owner_status: string
}
type Page = { items: Episode[]; next_cursor: string | null }

/** WHO IS AT THE SEAT — a label only; the server takes the owner from the
 *  signed cookie, and the body carries no name. */
export type Seat = { handle: string; display_name: string }

/** An outcome this screen does not know. `seen` is true once a later read has
 *  answered with this row still unowned. */
type Held = { requestId: string; reason: string; seen: boolean }

/** THE HOLD'S DURATION (§7.5), the same number as `--dur-hold-sign` and every
 *  sibling's; `test_console_design.py` holds them all equal. */
export const HOLD_MS = 900

const LIST = '/api/console/emergency-handoffs?scope=open&limit=50'

/** A v4 UUID string, which `_uuid` accepts in this lowercase spelling.
 *  `crypto.randomUUID` is absent outside secure contexts. */
function mintRequestId(): string {
  const b = crypto.getRandomValues(new Uint8Array(16))
  b[6] = (b[6] & 0x0f) | 0x40
  b[8] = (b[8] & 0x3f) | 0x80
  const h = [...b].map((x) => x.toString(16).padStart(2, '0')).join('')
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`
}

/** THE REFUSAL'S WORDS. `_handoff_http` answers `detail: {code, message}`, an
 *  object, and the guard's 401 answers a string. Each is read only when it is
 *  a string, so a validation list earns the fallback and never reaches the
 *  screen as an object. */
async function refusal(r: Response, fallback: string): Promise<never> {
  const parsed = await r.json().catch(() => null)
  const spoken = typeof parsed?.detail?.message === 'string' ? parsed.detail.message : null
  if (spoken) throw new Error(spoken)
  const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
  throw new Error(detail || `${fallback} (${r.status})`)
}

function validPage(d: unknown): d is Page {
  const p = d as Page
  return Boolean(p) && Array.isArray(p.items)
    && (p.next_cursor === null || typeof p.next_cursor === 'string')
    && p.items.every((e) => e && typeof e.episode_id === 'string'
      && typeof e.card_id === 'string' && typeof e.phase === 'string'
      && typeof e.owner_status === 'string' && typeof e.page_status === 'string')
}

async function readPage(url: string): Promise<Page> {
  const r = await fetch(url).catch(() => null)
  if (!r) throw new Error('the read did not arrive')
  if (r.status === 401) {
    throw new Error('no operator is signed in — an emergency handoff answers '
      + 'only to a witnessed seat')
  }
  if (!r.ok) await refusal(r, 'the read failed')
  const d = await r.json().catch(() => null)
  if (!validPage(d)) throw new Error('the read answered with no record')
  return d
}

/** §7.5 exactly, the siblings' ceremony: pointer-hold or Space-hold and never
 *  Enter, an early release committing nothing, the 900ms ring. */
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

/** The face of the claim. A definite refusal ends its id; an unknown outcome
 *  hands the id and the reason up to the lane, and re-reads. */
function ClaimAct(
  { ep, seat, held, onCommit, onClaimed, onUnknown }:
  { ep: Episode; seat: Seat; held: Held | undefined
    onCommit: () => void; onClaimed: (e: Episode) => void
    onUnknown: (h: { requestId: string; reason: string }, said: boolean) => void },
) {
  const [reason, setReason] = useState(held ? held.reason : '')
  const [requestId, setRequestId] = useState(() => (held ? held.requestId : mintRequestId()))
  const [sending, setSending] = useState(false)
  const [refused, setRefused] = useState<string | null>(null)
  const refusedRef = useRef<HTMLParagraphElement>(null)
  useEffect(() => { if (refused) refusedRef.current?.focus() }, [refused])

  const ready = hasVisibleCharacter(reason) && !sending

  async function commit() {
    setSending(true)
    setRefused(null)
    onCommit()
    let r: Response | null = null
    try {
      r = await fetch(`/api/console/emergency-handoffs/${ep.episode_id}/claim`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        // THE BODY IS EXACTLY `reason_body`'s TWO KEYS. The owner comes from
        // the session; a name here is refused.
        body: JSON.stringify({ request_id: requestId, reason }),
      })
    } catch {
      onUnknown({ requestId, reason }, true)
      setSending(false)
      return
    }
    try {
      if (!r.ok) await refusal(r, 'the act was refused')
      const answered = await r.json().catch(() => null)
      if (typeof answered?.episode_id !== 'string') {
        // a 200 this screen cannot read is an outcome it does not know
        onUnknown({ requestId, reason }, true)
      } else {
        onClaimed(answered as Episode)
      }
    } catch (err) {
      setRefused((err as Error).message)
      // 503 is `temporarily_unavailable`: the result is not confirmed, so the
      // id stays. Every other refusal is definite, and ends this id.
      if (r.status === 503) onUnknown({ requestId, reason }, false)
      else setRequestId(mintRequestId())
    } finally {
      setSending(false)
    }
  }

  const weight = `claim-weight-${ep.episode_id}`
  return (
    <>
      <label className="reasonlabel" htmlFor={`claim-${ep.episode_id}`}>
        Why you are taking this, in your words
      </label>
      <input
        id={`claim-${ep.episode_id}`}
        className="reasonin"
        value={reason}
        maxLength={512}
        required
        readOnly={Boolean(held)}
        disabled={sending}
        onChange={(ev) => { if (!held) setReason(ev.target.value) }}
      />
      <HoldToSign
        ready={ready}
        label="Hold to claim this handoff"
        small={`claimed by ${seat.display_name} · reason required`}
        weightId={weight}
        onCommit={commit}
      >
        <p className="wnote" id={weight}>
          <b>Your name becomes this handoff's owner. It does not reach the person or confirm the handoff.</b>
          {' '}<span className="exportnote">DRAFT — not seated</span>{' '}
          The hold is the weight.
          {held && (
            <span className="wmeta">
              {held.seen
                ? 'The list shows no owner yet. Holding again repeats this claim; closing this form starts a new one.'
                : "This claim's outcome is not known, so its reason stays as typed. Holding again repeats this claim."}
            </span>
          )}
        </p>
      </HoldToSign>
      {/* MOUNTED EMPTY WITH THE FACE: a refusal is a change inside an existing
          live region, and focus moves to it (a disabled hold cannot keep it). */}
      <p className="refused" role="status" tabIndex={-1} ref={refusedRef}>{refused}</p>
    </>
  )
}

/** The row's own act region: the case-room door, the opener, the face. */
function Row(
  { ep, seat, held, onCommit, onClaimed, onUnknown, onDrop }:
  { ep: Episode; seat: Seat | null; held: Held | undefined
    onCommit: () => void; onClaimed: (e: Episode) => void
    onUnknown: (id: string, h: { requestId: string; reason: string }, said: boolean) => void
    onDrop: (id: string) => void },
) {
  const [open, setOpen] = useState(Boolean(held))
  const who = `handoff-who-${ep.episode_id}`
  const why = `handoff-why-${ep.episode_id}`
  const disabledOwner = ep.owner_status === 'disabled'
  const claimable = ep.owner_status !== 'active'
    && !(ep.phase === 'human_confirmed' && !ep.recovery_pending)
  return (
    <div className="card esccard">
      <div className={ep.owner_status !== 'active' ? 'esc high' : 'esc'}>
        <div className="esckick">
          <span className="mono">{ep.phase}</span>
          {ep.recovery_pending && <> · <span className="mono">recovery_pending</span></>}
        </div>
        <div className="escwho" id={who}>
          owner <span className="mono">
            {ep.owner_handle ? `${ep.owner_handle} · ` : ''}{ep.owner_status}
          </span>
        </div>
        <div className="escwhy" id={why}>
          {ep.manual_reason && <span className="mono">{ep.manual_reason}</span>}
          {disabledOwner && (
            <>
              {' '}<b>The owner on record is disabled; a claim here takes over.</b>
              {' '}<span className="exportnote">DRAFT — not seated</span>
            </>
          )}
        </div>
        <div className="escmeta">
          first due <span className="mono">{ep.first_due_at}</span>
          {ep.next_due_at && <> · next due <span className="mono">{ep.next_due_at}</span></>}
          {ep.first_deadline_missed_at && (
            <> · first deadline missed <span className="mono">{ep.first_deadline_missed_at}</span></>
          )}
          {' · page '}<span className="mono">{ep.page_status}</span>
        </div>
        <div className="escact">
          <a className="quiet" href={`/console?card=${ep.card_id}`}
             aria-describedby={`${who} ${why}`}>
            Open the case-room
          </a>
          {claimable && !seat && (
            <p className="unsigned">
              Asking is free; acting signs your name. Sign in to claim this handoff.
            </p>
          )}
          {claimable && seat && (
            <>
              {' '}
              <button
                type="button"
                className="quiet"
                aria-expanded={open}
                aria-describedby={`${who} ${why}`}
                onClick={() => {
                  if (open && held && held.seen) onDrop(ep.episode_id)
                  setOpen(!open)
                }}
              >
                Claim this handoff
              </button>
              {open && (
                <ClaimAct
                  ep={ep}
                  seat={seat}
                  held={held}
                  onCommit={onCommit}
                  onClaimed={(e) => { setOpen(false); onClaimed(e) }}
                  onUnknown={(h, said) => onUnknown(ep.episode_id, h, said)}
                />
              )}
            </>
          )}
        </div>
      </div>
    </div>
  )
}

export function Handoffs({ seat = null }: { seat?: Seat | null } = {}) {
  const [page, setPage] = useState<Page | null>(null)
  const [refused, setRefused] = useState<string | null>(null)
  const [moreRefused, setMoreRefused] = useState<string | null>(null)
  // A RE-READ AFTER EVERY ACT, never a local patch: the after-state on the row
  // is the record's. The previous page stays until the new one lands, so a face
  // whose outcome is unknown is not torn down by its own re-read.
  const [acted, setActed] = useState(0)
  const [committed, setCommitted] = useState(false)
  const [said, setSaid] = useState<string | null>(null)
  const [held, setHeld] = useState<Record<string, Held>>({})
  const saidRef = useRef<HTMLParagraphElement>(null)
  useEffect(() => { if (said) saidRef.current?.focus() }, [said])

  useEffect(() => {
    let live = true
    readPage(LIST)
      .then((d) => {
        if (!live) return
        setRefused(null)
        setMoreRefused(null)
        setPage(d)
        // What this read settles of an outcome the screen did not know.
        const next: Record<string, Held> = {}
        for (const [id, h] of Object.entries(held)) {
          const row = d.items.find((e) => e.episode_id === id)
          if (!row) continue
          if (row.owner_status !== 'active') next[id] = { ...h, seen: true }
          else if (seat && row.owner_handle === seat.handle) {
            setSaid(`Claimed by ${row.owner_handle}. The re-read shows it.`)
          }
        }
        setHeld(next)
      })
      .catch((e: Error) => { if (live) setRefused(e.message) })
    return () => { live = false }
    // ponytail: the read runs on `acted` alone; `held` and `seat` are the
    // values of the render that moved it.
  }, [acted]) // eslint-disable-line react-hooks/exhaustive-deps

  const onCommit = useCallback(() => {
    setCommitted(true)
    setSaid(null)
  }, [])
  const onClaimed = useCallback((e: Episode) => {
    setHeld((h) => {
      const { [e.episode_id]: _gone, ...rest } = h
      return rest
    })
    setSaid(`Claimed by ${e.owner_handle}.`)
    setActed((n) => n + 1)
  }, [])
  const onUnknown = useCallback(
    (id: string, h: { requestId: string; reason: string }, speak: boolean) => {
      setHeld((all) => ({ ...all, [id]: { ...h, seen: false } }))
      if (speak) {
        setSaid("The claim's answer did not arrive. It may have landed; the list is read again.")
      }
      setActed((n) => n + 1)
    }, [])
  const onDrop = useCallback((id: string) => {
    setHeld((h) => {
      const { [id]: _gone, ...rest } = h
      return rest
    })
  }, [])

  async function more(cursor: string) {
    setMoreRefused(null)
    try {
      const d = await readPage(`${LIST}&cursor=${encodeURIComponent(cursor)}`)
      setPage((p) => ({ items: [...(p ? p.items : []), ...d.items], next_cursor: d.next_cursor }))
    } catch (e) {
      setMoreRefused((e as Error).message)
    }
  }

  if (page === null && refused === null) return null // LOADING IS NOTHING (§7.2)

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
  if (refused !== null || page === null) {
    return (
      <section className="handoffs" aria-label="Emergency handoffs">
        {head}
        {/* §7.3 / DON'T 2: amber attention carrying the sentence, never the calm. */}
        <p className="escrefused" role="status">
          <b>the emergency handoffs could not be read</b> — {refused}
        </p>
        {Object.keys(held).length > 0 && (
          <button type="button" className="quiet" onClick={() => setActed((n) => n + 1)}>
            Read the list again
          </button>
        )}
      </section>
    )
  }
  if (page.items.length === 0 && page.next_cursor === null) {
    return (
      <section className="handoffs" aria-label="Emergency handoffs">
        {head}
        <p className="esccalm">no emergency handoffs open</p>
      </section>
    )
  }
  return (
    <section className="handoffs" aria-label="Emergency handoffs">
      {head}
      {page.items.map((ep) => (
        <Row
          key={ep.episode_id}
          ep={ep}
          seat={seat}
          held={held[ep.episode_id]}
          onCommit={onCommit}
          onClaimed={onClaimed}
          onUnknown={onUnknown}
          onDrop={onDrop}
        />
      ))}
      {/* A short page is never the whole list: `next_cursor` means more wait. */}
      {page.next_cursor !== null && (
        <>
          <p className="escmeta">more handoffs wait past this page</p>
          <button type="button" className="quiet" onClick={() => more(page.next_cursor as string)}>
            Read the next page
          </button>
        </>
      )}
      {moreRefused && <p className="escrefused" role="status">{moreRefused}</p>}
    </section>
  )
}
