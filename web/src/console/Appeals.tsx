import { useCallback, useEffect, useId, useRef, useState } from 'react'

import { hasVisibleCharacter } from './reason'
import { useAct, useConsoleRead, useDraft, useInFlight } from './session'

// Issue 652 (Founder Ruling F3 Phase 3B PR-1): the operator console's open
// appeals panel. Lists every unanswered appeal on this campus from
// `GET /api/console/appeals`, shows what each contests and who holds it
// (never who asked), and offers only the act `this_seat` permits:
//   * `POST /api/console/appeals/{appeal_id}/answer` when this seat holds it
//   * `POST /api/console/appeals/{appeal_id}/take-over` when another seat or
//     nobody holds it and this seat may take it over
//   * no act at all (only the server's own sentence) when this seat is
//     contested or is a shield seat.
//
// Routine operator labels only, under Founder Ruling F5 (`PANEL-SITTING-1`)
// carrying the single `DRAFT, not locked` mark. Every committing act uses the
// house hold ceremony (`HOLD_MS = 900`, ink ring with `data-safety-motion`),
// the issue 961 accessible confirm step (`Enter` or short click -> Confirm/Cancel),
// `useDraft` emptied by `useAct`, `useInFlight` single-flight disarming across
// both hold and confirm paths, and issue 1090 row disambiguation.

export type AppealConcerns = {
  report_id?: string
  description?: string
  emergency?: { card_id: string; report_id: string }
  uncovered_claim?: {
    description?: string
    where?: string | null
    when?: string | null
  }
}

export type AppealThisSeat = {
  may_answer: boolean
  may_take_over: boolean
  code: string | null
  message: string | null
}

export type OpenAppeal = {
  appeal_id: string
  card_id: string
  state: string
  held_by: string | null
  concerns: AppealConcerns
  opened_at: string
  overlay: string
  emergency: boolean
  this_seat: AppealThisSeat
}

export type Seat = { handle: string; display_name?: string }

type Listing = { appeals: OpenAppeal[] }

/** THE HOLD'S DURATION (§7.5): equal to `--dur-hold-sign` and every sibling's
 *  `HOLD_MS`; `test_console_design.py` holds them all equal to the token. */
export const HOLD_MS = 900

const LIVE_OVERLAYS = new Set(['engaged', 'contact_attempted'])

const COVERAGE_OUTCOMES: ReadonlyArray<[string, string]> = [
  ['covered', 'Covered (notice reached them)'],
  ['should_have_been', 'Should have been covered'],
  ['correctly_not_covered', 'Correctly not covered'],
  ['record_expired', 'Record expired'],
]

const HANDLING_OUTCOMES: ReadonlyArray<[string, string]> = [
  ['handling_stands', 'Report handling was right'],
  ['handling_was_wrong', 'Report handling was wrong'],
]

const ALL_OUTCOMES: ReadonlyArray<[string, string]> = [
  ...COVERAGE_OUTCOMES,
  ...HANDLING_OUTCOMES,
]

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`
const CANCEL = 'Cancel'

const WEIGHT = {
  answer: 'Records this answer on her page and seals it in your name. Your typed reason stays on the sealed record and is never shown on her page.',
  takeOver: 'Makes this appeal yours and seals the hand-over in your name with your reason. Her response clock keeps running.',
}

type Named = { act: string; name: string; description: string }

const appealIds = (id: string) => ({
  who: `appeal-who-${id}`,
  meta: `appeal-meta-${id}`,
})

const by = (seat: Seat) => seat.display_name || seat.handle

function age(iso: string, now: () => number): string {
  const opened = new Date(iso).getTime()
  if (Number.isNaN(opened)) return ''
  const mins = Math.max(0, Math.floor((now() - opened) / 60000))
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  return `${Math.floor(hours / 24)}d`
}

function serverDetail(parsed: unknown): string | null {
  if (!parsed || typeof parsed !== 'object') return null
  const detail = (parsed as { detail?: unknown }).detail
  if (typeof detail === 'string' && hasVisibleCharacter(detail)) return detail
  if (detail && typeof detail === 'object' && !Array.isArray(detail)) {
    const msg = (detail as { message?: unknown }).message
    if (typeof msg === 'string' && hasVisibleCharacter(msg)) return msg
  }
  if (Array.isArray(detail)) {
    const parts = detail
      .map((item) => (item && typeof item === 'object' && typeof (item as { msg?: unknown }).msg === 'string'
        ? (item as { msg: string }).msg : ''))
      .filter((part) => hasVisibleCharacter(part))
    if (parts.length > 0) return parts.join('; ')
  }
  return null
}

/** One act's POST: surfaces the server's own `detail` (string or structured
 *  object message) verbatim, passing every response through `useAct`. */
async function post(
  url: string,
  body: unknown,
  fallback: string,
  answer: (r: Response) => Response,
): Promise<void> {
  const r = answer(await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }))
  if (!r.ok) {
    const parsed = await r.json().catch(() => null)
    const detail = serverDetail(parsed)
    throw new Error(detail || `${fallback} (${r.status})`)
  }
}

function parseCheckedCards(raw: string): string[] {
  return raw
    .split(/[\s,]+/)
    .map((part) => part.trim())
    .filter((part) => part.length > 0)
}

function isThisSeat(v: unknown): v is AppealThisSeat {
  if (!v || typeof v !== 'object' || Array.isArray(v)) return false
  const s = v as Record<string, unknown>
  return typeof s.may_answer === 'boolean'
    && typeof s.may_take_over === 'boolean'
    && (typeof s.code === 'string' || s.code === null)
    && (typeof s.message === 'string' || s.message === null)
}

function isAppeal(v: unknown): v is OpenAppeal {
  if (!v || typeof v !== 'object' || Array.isArray(v)) return false
  const a = v as Record<string, unknown>
  return typeof a.appeal_id === 'string'
    && typeof a.card_id === 'string'
    && typeof a.state === 'string'
    && (typeof a.held_by === 'string' || a.held_by === null)
    && a.concerns !== null && typeof a.concerns === 'object' && !Array.isArray(a.concerns)
    && typeof a.opened_at === 'string'
    && typeof a.overlay === 'string'
    && typeof a.emergency === 'boolean'
    && isThisSeat(a.this_seat)
}

function valid(v: unknown): v is Listing {
  if (!v || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  return Array.isArray(o.appeals) && o.appeals.every(isAppeal)
}

/** Shared hold + issue 961 accessible confirm-step ceremony. One `sending` flag
 *  from `useInFlight` disarms both the hold and confirm paths together. */
function HoldToSign({
  ready,
  sending,
  draftKey,
  label,
  small,
  weight,
  records,
  named,
  onCommit,
}: {
  ready: boolean
  sending: boolean
  draftKey?: string
  label: string
  small: string
  weight: string
  records?: string
  named: Named
  onCommit: () => Promise<void>
}) {
  const weightId = useId()
  const [holding, setHolding] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const held = useRef(false)
  const pointerHold = useRef(false)
  const readyRef = useRef(ready)
  const sendingRef = useRef(sending)
  const onCommitRef = useRef(onCommit)
  readyRef.current = ready
  sendingRef.current = sending
  onCommitRef.current = onCommit
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)

  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    pointerHold.current = false
    setHolding(false)
  }, [])

  useEffect(() => stop, [stop])
  useEffect(() => { if (!ready || sending) stop() }, [ready, sending, stop])
  useEffect(() => { stop() }, [draftKey, stop])
  useEffect(() => { if (confirming) stepRef.current?.focus() }, [confirming])

  const commit = () => {
    const wasPointer = pointerHold.current
    stop()
    if (!readyRef.current || sendingRef.current) return
    if (wasPointer) held.current = true
    void onCommitRef.current()
  }

  function start(fromPointer: boolean) {
    if (!readyRef.current || sendingRef.current || timer.current !== null) return
    held.current = false
    pointerHold.current = fromPointer
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
  }

  function openStep() {
    if (!ready || confirming || sending) return
    setConfirming(true)
  }

  function close(dismissed: boolean) {
    setConfirming(false)
    if (dismissed) control.current?.focus()
  }

  async function confirm() {
    if (!readyRef.current || sendingRef.current) return
    try {
      await onCommitRef.current()
    } finally {
      close(true)
    }
  }

  const confirmId = `${named.act}-confirm`
  return (
    <div className="actrow">
      <button
        type="button"
        ref={control}
        id={named.act}
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready}
        aria-labelledby={`${named.name} ${named.act}`}
        aria-describedby={`${named.description} ${weightId}`}
        onPointerDown={() => start(true)}
        onPointerUp={stop}
        onPointerLeave={stop}
        onPointerCancel={stop}
        onClick={() => {
          if (held.current) { held.current = false; return }
          openStep()
        }}
        onKeyDown={(ev) => {
          if (ev.key === 'Enter') {
            ev.preventDefault()
            if (!ev.repeat) openStep()
          }
          if (ev.key === ' ' && !ev.repeat) { ev.preventDefault(); start(false) }
        }}
        onKeyUp={(ev) => { if (ev.key === ' ') stop() }}
        onBlur={stop}
      >
        {label}
        <small>{small}</small>
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      <p className="wnote" id={weightId}>{weight}</p>
      {confirming && (
        <div
          role="group"
          aria-labelledby={`${named.name} ${confirmId}`}
          aria-describedby={named.description}
          tabIndex={-1}
          ref={stepRef}
          className="confirmstep"
          onKeyDown={(ev) => {
            if (ev.key === 'Escape') { ev.preventDefault(); close(true) }
          }}
          onBlur={(ev) => {
            const next = ev.relatedTarget as Node | null
            if (!next || !stepRef.current?.contains(next)) close(false)
          }}
        >
          <small>{small}</small>{' '}
          {records && <p className="wnote">{records}</p>}
          <button
            type="button"
            className="fill"
            id={confirmId}
            aria-labelledby={`${named.name} ${confirmId}`}
            aria-describedby={named.description}
            disabled={sending || !ready}
            onClick={() => { void confirm() }}
          >
            {CONFIRM(label)}
          </button>{' '}
          <button type="button" className="quiet" onClick={() => { close(true) }}>
            {CANCEL}
          </button>
        </div>
      )}
    </div>
  )
}

function AnswerAct({
  a,
  seat,
  onActed,
}: {
  a: OpenAppeal
  seat: Seat
  onActed: (said: string) => void
}) {
  const anchored = typeof a.concerns.report_id === 'string'
  const outcomes = anchored ? ALL_OUTCOMES : COVERAGE_OUTCOMES
  const [outcome, setOutcome] = useDraft(`appeal:answer:outcome:${a.appeal_id}`)
  const [policy, setPolicy] = useDraft(`appeal:answer:policy:${a.appeal_id}`)
  const [cards, setCards] = useDraft(`appeal:answer:cards:${a.appeal_id}`)
  const [reason, setReason] = useDraft(`appeal:answer:reason:${a.appeal_id}`)
  const answer = useAct(setReason, setOutcome, setPolicy, setCards)
  const [sending, once] = useInFlight(`/api/console/appeals/${a.appeal_id}/answer`)
  const [refused, setRefused] = useState<string | null>(null)
  const ids = appealIds(a.appeal_id)
  const needsPolicy = outcome === 'record_expired'
  const needsCards = !anchored && !needsPolicy
  const ready = hasVisibleCharacter(reason)
    && !sending
    && Boolean(outcome)
    && (!needsPolicy || hasVisibleCharacter(policy))

  async function submit() {
    setRefused(null)
    const body: Record<string, unknown> = { outcome, reason }
    if (needsPolicy) {
      body.policy = policy
    } else if (!anchored) {
      body.checked_cards = parseCheckedCards(cards)
    }
    try {
      await post(
        `/api/console/appeals/${a.appeal_id}/answer`,
        body,
        'the appeal answer was refused',
        answer,
      )
      onActed(`Answer recorded for appeal ${a.appeal_id}.`)
    } catch (err) {
      setRefused((err as Error).message)
    }
  }

  const outcomeLabelId = `appeal-outcome-label-${a.appeal_id}`
  const policyLabelId = `appeal-policy-label-${a.appeal_id}`
  const cardsLabelId = `appeal-cards-label-${a.appeal_id}`
  const reasonLabelId = `appeal-answer-reason-label-${a.appeal_id}`
  const chosenLabel = outcomes.find(([v]) => v === outcome)?.[1]

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={`appeal-outcome-${a.appeal_id}`} id={outcomeLabelId}>
        Outcome
      </label>
      <select
        id={`appeal-outcome-${a.appeal_id}`}
        value={outcome}
        disabled={sending}
        aria-labelledby={`${ids.who} ${outcomeLabelId}`}
        aria-describedby={ids.meta}
        onChange={(ev) => setOutcome(ev.target.value)}
      >
        <option value="">Choose an outcome</option>
        {outcomes.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
      </select>

      {needsPolicy && (
        <>
          <label className="reasonlabel" htmlFor={`appeal-policy-${a.appeal_id}`} id={policyLabelId}>
            Retention policy reference
          </label>
          <input
            id={`appeal-policy-${a.appeal_id}`}
            className="reasonin"
            value={policy}
            disabled={sending}
            aria-labelledby={`${ids.who} ${policyLabelId}`}
            aria-describedby={ids.meta}
            onChange={(ev) => setPolicy(ev.target.value)}
          />
        </>
      )}

      {needsCards && (
        <>
          <label className="reasonlabel" htmlFor={`appeal-cards-${a.appeal_id}`} id={cardsLabelId}>
            Checked card IDs (comma-separated, leave blank if none)
          </label>
          <input
            id={`appeal-cards-${a.appeal_id}`}
            className="reasonin"
            value={cards}
            disabled={sending}
            aria-labelledby={`${ids.who} ${cardsLabelId}`}
            aria-describedby={ids.meta}
            onChange={(ev) => setCards(ev.target.value)}
          />
        </>
      )}

      <label className="reasonlabel" htmlFor={`appeal-answer-reason-${a.appeal_id}`} id={reasonLabelId}>
        Why this answer, in your words
      </label>
      <input
        id={`appeal-answer-reason-${a.appeal_id}`}
        className="reasonin"
        value={reason}
        disabled={sending}
        aria-labelledby={`${ids.who} ${reasonLabelId}`}
        aria-describedby={ids.meta}
        onChange={(ev) => setReason(ev.target.value)}
      />

      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={`${outcome}\u0000${policy}\u0000${cards}\u0000${reason}`}
        label="Hold to record this answer"
        small={`answered by ${by(seat)} · reason required · sealed`}
        weight={WEIGHT.answer}
        records={chosenLabel}
        named={{ act: `appeal-answer-act-${a.appeal_id}`, name: ids.who, description: ids.meta }}
        onCommit={() => once(submit)}
      />

      {refused && <p className="refused" role="status">{refused}</p>}
    </div>
  )
}

function TakeOverAct({
  a,
  seat,
  onActed,
}: {
  a: OpenAppeal
  seat: Seat
  onActed: (said: string) => void
}) {
  const [reason, setReason] = useDraft(`appeal:take-over:reason:${a.appeal_id}`)
  const answer = useAct(setReason)
  const [sending, once] = useInFlight(`/api/console/appeals/${a.appeal_id}/take-over`)
  const [refused, setRefused] = useState<string | null>(null)
  const ids = appealIds(a.appeal_id)
  const ready = hasVisibleCharacter(reason) && !sending

  async function submit() {
    setRefused(null)
    try {
      await post(
        `/api/console/appeals/${a.appeal_id}/take-over`,
        { reason },
        'taking this appeal over was refused',
        answer,
      )
      onActed(`Took over appeal ${a.appeal_id}.`)
    } catch (err) {
      setRefused((err as Error).message)
    }
  }

  const reasonLabelId = `appeal-takeover-reason-label-${a.appeal_id}`
  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={`appeal-takeover-reason-${a.appeal_id}`} id={reasonLabelId}>
        Why you are taking this appeal over, in your words
      </label>
      <input
        id={`appeal-takeover-reason-${a.appeal_id}`}
        className="reasonin"
        value={reason}
        disabled={sending}
        aria-labelledby={`${ids.who} ${reasonLabelId}`}
        aria-describedby={ids.meta}
        onChange={(ev) => setReason(ev.target.value)}
      />

      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={reason}
        label="Hold to take over this appeal"
        small={`taken over by ${by(seat)} · reason required · sealed`}
        weight={WEIGHT.takeOver}
        named={{ act: `appeal-takeover-act-${a.appeal_id}`, name: ids.who, description: ids.meta }}
        onCommit={() => once(submit)}
      />

      {refused && <p className="refused" role="status">{refused}</p>}
    </div>
  )
}

function AppealRow({
  a,
  seat,
  now,
  onActed,
}: {
  a: OpenAppeal
  seat: Seat
  now: () => number
  onActed: (said: string) => void
}) {
  const ids = appealIds(a.appeal_id)
  const loud = LIVE_OVERLAYS.has(a.overlay) || Boolean(a.emergency)
  const anchored = typeof a.concerns.report_id === 'string'
  const words = anchored
    ? a.concerns.description
    : a.concerns.uncovered_claim?.description
  const where = a.concerns.uncovered_claim?.where
  const when = a.concerns.uncovered_claim?.when
  const elapsed = age(a.opened_at, now)

  const mayAnswer = a.this_seat ? a.this_seat.may_answer : false
  const mayTakeOver = a.this_seat ? a.this_seat.may_take_over : false
  const seatMessage = a.this_seat?.message ?? null

  const kicker = loud
    ? (a.held_by === seat.handle
      ? 'emergency · open appeal · held by you'
      : a.held_by
        ? 'emergency · open appeal · held by another seat'
        : 'emergency · open appeal · nobody holds it')
    : (a.held_by === seat.handle
      ? 'open appeal · held by you'
      : a.held_by
        ? 'open appeal · held by another seat'
        : 'open appeal · nobody holds it')

  return (
    <article className={`esc${loud ? ' high' : ''}`}>
      <div className="esckick">{kicker}</div>
      <div className="escwho" id={ids.who}>{a.appeal_id}</div>
      <div className="escmeta" id={ids.meta}>
        card <span className="mono">{a.card_id}</span>
        {a.concerns.report_id && <> · report <span className="mono">{a.concerns.report_id}</span></>}
        {!anchored && <> · un-anchored question</>}
        {' · '}
        {a.held_by ? <>held by <span className="mono">{a.held_by}</span></> : 'unheld'}
        {a.overlay !== 'none' && <> · overlay <span className="mono">{a.overlay}</span></>}
        {elapsed && <> · opened {elapsed} ago</>}
        {a.concerns.emergency && (
          <> · emergency card <span className="mono">{a.concerns.emergency.card_id}</span></>
        )}
      </div>
      {(where || when) && (
        <p className="escmeta">
          {where && <>Where: {where}</>}
          {where && when && ' · '}
          {when && <>When: {when}</>}
        </p>
      )}
      {words && <p className="escwhy askwords">{words}</p>}
      {!mayAnswer && !mayTakeOver && seatMessage && (
        <p className="unsigned">{seatMessage}</p>
      )}
      {mayAnswer && <AnswerAct a={a} seat={seat} onActed={onActed} />}
      {!mayAnswer && mayTakeOver && <TakeOverAct a={a} seat={seat} onActed={onActed} />}
    </article>
  )
}

export function Appeals({
  seat,
  now = Date.now,
}: {
  seat: Seat | null
  now?: () => number
}) {
  const [listing, setListing] = useState<Listing | 'failed' | null>(null)
  const [said, setSaid] = useState('')
  const status = useRef<HTMLParagraphElement | null>(null)
  const landAfterSuccess = useRef(false)
  const reqSeq = useRef(0)
  const unmounted = useRef(false)
  const read = useConsoleRead()

  useEffect(() => {
    unmounted.current = false
    return () => {
      unmounted.current = true
      reqSeq.current += 1
    }
  }, [])

  const load = useCallback(() => {
    const seq = ++reqSeq.current
    read('/api/console/appeals')
      .then(async (r) => {
        if (!r.ok) throw new Error(String(r.status))
        const body: unknown = await r.json()
        if (!valid(body)) throw new Error('incomplete')
        if (!unmounted.current && seq === reqSeq.current) setListing(body)
      })
      .catch(() => {
        if (!unmounted.current && seq === reqSeq.current) setListing('failed')
      })
    return () => {
      if (reqSeq.current === seq) reqSeq.current += 1
    }
  }, [read])

  useEffect(() => (seat ? load() : undefined), [seat, load])

  useEffect(() => {
    if (!landAfterSuccess.current) return
    landAfterSuccess.current = false
    const at = document.activeElement
    if (!at || at === document.body) status.current?.focus()
  }, [listing])

  const handleActed = useCallback((message: string) => {
    setSaid(message)
    landAfterSuccess.current = true
    load()
  }, [load])

  if (!seat || listing === null) return null

  return (
    <section className="holds" aria-label="Open appeals">
      <p className="exportnote">DRAFT, not locked</p>
      <p role="status" aria-live="polite" tabIndex={-1} ref={status}>{said}</p>
      {listing === 'failed' && (
        <p className="escrefused" role="status">
          Open appeals could not be read from this seat.
        </p>
      )}
      {listing !== 'failed' && listing.appeals.length === 0 && (
        <p className="esccalm">No open appeals.</p>
      )}
      {listing !== 'failed' && listing.appeals.length > 0 && (
        <div className="card esccard">
          <div className="escwhat">
            {`${listing.appeals.length} open ${listing.appeals.length === 1 ? 'appeal' : 'appeals'}`}
          </div>
          {listing.appeals.map((a) => (
            <AppealRow key={a.appeal_id} a={a} seat={seat} now={now} onActed={handleActed} />
          ))}
        </div>
      )}
    </section>
  )
}
