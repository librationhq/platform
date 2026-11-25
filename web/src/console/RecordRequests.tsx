import { useCallback, useEffect, useRef, useState } from 'react'
import { hasVisibleCharacter } from './reason'
import { useAct, useConsoleRead, useDraft } from './session'

// Issue 528: a person asked what the campus holds or did about her, and the
// shield officer or its named backup answers. This panel is theirs alone:
// for any other seat the read answers 403 and the panel renders nothing.
// Her words are shown as text (React escapes them); nothing typed here
// reaches her page, because every answer is one of four classes and a pass
// takes a reason from a closed set. The labels are routine (the hand's).
//
// Round two (the attack on the pull request): requests that share words are
// a GROUP here and nowhere else, and each request of a group is listed whole,
// with its own reference and its own controls, so the seat can answer the
// one whose number she gives. With no active backup no pass is offered.
// Every read asks through the console's read seam and every act's answer
// passes through its `useAct`, which empties the act's choice when the
// server accepts it and keeps it on any refusal (ruling 213, issue 534).
// It is an ACTING panel (each act seals a seat's answer, pass or bulk
// answer in that seat's name), so every act is the house's hold ceremony:
// pointer-hold or Space-hold, never Enter, an early release committing
// nothing, the ink ring, and the accountability line naming the human.

type Request = { request_id: string; reference: string; created_at?: string;
  age_minutes?: number; state?: string; routed_to?: string; escalated?: boolean;
  passed_by?: string | null; pass_reason?: string | null;
  interim_class?: string | null; final_class: string | null;
  final_by?: string | null; words?: string | null; words_removed?: boolean;
  tripwire?: boolean; flood?: string | null; folded_count?: number;
  folded?: Request[] }
type Flood = { flood_id: string; reference: string; opened_at: string;
  marked: number; unanswered: number }
type Listing = { requests: Request[]; floods: Flood[]; reference_is: string;
  second_seat?: boolean }
type Act = (url: string, body: unknown, done: string,
  answer: (r: Response) => Response) => Promise<void>
type Seat = { handle: string; display_name?: string }

/** THE HOLD'S DURATION (§7.5): the same number as `--dur-hold-sign` and as
 *  every sibling's `HOLD_MS`; `test_console_design.py` collects every one
 *  and holds them all equal to the token. It is deliberation time, not
 *  decoration, so reduced motion does not touch it. */
export const HOLD_MS = 900

/** THE CEREMONY, SHARED BY THIS PANEL'S FOUR ACTS: the `Holds.tsx` shape
 *  exactly, one local component so a second dialect of the hold is
 *  impossible on this surface. */
function HoldToSign(
  { ready, label, small, onCommit }:
  { ready: boolean; label: string; small: string; onCommit: () => void },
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
  return <span className="actrow">
    <button type="button" className={`fill signhold${holding ? ' holding' : ''}`}
      disabled={!ready}
      onPointerDown={start} onPointerUp={stop} onPointerLeave={stop}
      onPointerCancel={stop}
      onKeyDown={(ev) => {
        if (ev.key === 'Enter') ev.preventDefault()
        if (ev.key === ' ' && !ev.repeat) { ev.preventDefault(); start() }
      }}
      onKeyUp={(ev) => { if (ev.key === ' ') stop() }}
      onBlur={stop}>
      {label}
      <small>{small}</small>
      <span className="holdring" data-safety-motion aria-hidden="true" />
    </button>
  </span>
}

const by = (seat: Seat) => seat.display_name || seat.handle

const CLASSES: [string, string][] = [
  ['proofing_needed', 'Proofing needed: she must confirm who she is'],
  ['answered_after_proof', 'Answered after proof'],
  ['not_proved', 'Not proved'],
  ['not_a_record_request', 'Not a record request'],
]
const REASONS: [string, string][] = [
  ['may_concern_me', 'It may concern me'],
  ['conflict_of_interest', 'Another conflict of interest'],
  ['cannot_answer_in_time', 'I cannot answer in time'],
]
// The refusal by its status alone, so no server sentence is rendered here.
const REFUSED: Record<number, string> = {
  403: 'Refused: this seat holds no shield role, or only the officer may pass a request.',
  404: 'Refused: no such request on this campus.',
  409: 'Refused: it already has that answer, it was passed on, only the officer may pass it, or no active backup can receive it.',
}
const STATES: Record<string, string> = {
  waiting: 'Waiting for a first answer', escalated: 'Escalated by its clock',
  passed: 'Passed to the backup', interim: 'Waiting for her proof',
  answered: 'Answered',
}

const text = (v: unknown): v is string => typeof v === 'string'
const isRequest = (r: unknown): r is Request => r !== null && typeof r === 'object'
  && text((r as Request).request_id) && text((r as Request).reference)
function valid(v: unknown): v is Listing {
  if (v === null || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  return Array.isArray(o.requests) && Array.isArray(o.floods) && text(o.reference_is)
    && o.requests.every(r => isRequest(r)
      && (r.folded === undefined || (Array.isArray(r.folded) && r.folded.every(isRequest))))
}

function AnswerAct({ r, act, seat }: { r: Request; act: Act; seat: Seat }) {
  const [choice, setChoice] = useDraft(`record-answer:${r.request_id}`)
  const answer = useAct(setChoice)
  return <>
    <label>Answer{' '}
      <select value={choice} onChange={e => { setChoice(e.target.value) }}>
        <option value="">Choose an answer</option>
        {CLASSES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
      </select></label>{' '}
    <HoldToSign ready={!!choice} label="Hold to record this answer"
      small={`answered by ${by(seat)} · sealed`}
      onCommit={() => { void act(
        `/api/console/record-requests/${r.request_id}/answer`,
        { answer_class: choice }, `Answer recorded for ${r.reference}.`, answer) }} />
  </>
}

function PassAct({ r, act, seat }: { r: Request; act: Act; seat: Seat }) {
  const [reason, setReason] = useDraft(`record-pass:${r.request_id}`)
  const answer = useAct(setReason)
  // The console's one law for a reason: the control arms only through the
  // shared predicate (`reason.ts`), as the server refuses a reason of only
  // invisible characters. Here the reason is a closed choice, so the
  // predicate is true exactly when one is chosen.
  const ready = hasVisibleCharacter(reason)
  return <p>
    <label>Reason to pass{' '}
      <select value={reason} onChange={e => { setReason(e.target.value) }}>
        <option value="">Choose a reason</option>
        {REASONS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
      </select></label>{' '}
    <HoldToSign ready={ready} label="Hold to pass to the backup"
      small={`passed by ${by(seat)} · reason required · sealed`}
      onCommit={() => { void act(
        `/api/console/record-requests/${r.request_id}/pass`,
        { reason }, `Request ${r.reference} passed to the backup.`, answer) }} /></p>
}

function FloodActs({ f, act, seat }: { f: Flood; act: Act; seat: Seat }) {
  const answer = useAct()
  return <div className="card esccard">
    <p>Flood {f.reference}: {f.marked} requests marked, {f.unanswered} with no answer yet.</p>
    <HoldToSign ready label="Hold to close the flood"
      small={`closed by ${by(seat)}`}
      onCommit={() => { void act(
        `/api/console/record-requests/floods/${f.flood_id}/end`,
        { answer_all_not_a_record_request: false }, `Flood ${f.reference} closed`, answer) }} />{' '}
    <HoldToSign ready
      label="Hold to close the flood and answer every marked request with no answer yet: not a record request"
      small={`answered by ${by(seat)} · sealed`}
      onCommit={() => { void act(
        `/api/console/record-requests/floods/${f.flood_id}/end`,
        { answer_all_not_a_record_request: true }, `Flood ${f.reference} closed`, answer) }} />
  </div>
}

function Item({ r, act, canPass, seat }:
  { r: Request; act: Act; canPass: boolean; seat: Seat }) {
  const members = Array.isArray(r.folded) ? r.folded : []
  return <article className="card esccard" aria-label={`Request ${r.reference}`}>
    <p>Reference <span className="mono">{r.reference}</span>
      {r.state !== undefined && <> · {STATES[r.state] || r.state}</>}
      {r.age_minutes !== undefined && <> · asked {r.age_minutes} minutes ago</>}</p>
    {r.tripwire && <p>Her words tripped the emergency wire. No report was filed from them.</p>}
    {r.flood && <p>Marked by flood {r.flood}.</p>}
    {r.words !== undefined && (r.words !== null
      ? <p className="mono askwords">{r.words}</p>
      : <p>Her words were removed{r.words_removed ? '' : ' (none were held)'}.</p>)}
    {r.final_class === null && <>
      <AnswerAct r={r} act={act} seat={seat} />
      {canPass && (r.passed_by === null || r.passed_by === undefined) && <PassAct r={r} act={act} seat={seat} />}
    </>}
    {r.final_class !== null && <p>Answered: {r.final_class}{r.final_by && <> by <span className="mono">{r.final_by}</span></>}.</p>}
    {members.length > 0 && <>
      <p>Asked {typeof r.folded_count === 'number' ? r.folded_count : members.length} more times with the same words. Each is its own request, with its own reference and its own answer:</p>
      {members.map(m => <Item key={m.request_id} r={m} act={act} canPass={canPass} seat={seat} />)}
    </>}
  </article>
}

export function RecordRequests({ seat }: { seat: Seat | null }) {
  const [read, setRead] = useState<Listing | 'hidden' | 'failed' | null>(null)
  const [said, setSaid] = useState('')
  const consoleRead = useConsoleRead()
  const load = useCallback(() => {
    let live = true
    consoleRead('/api/console/record-requests')
      .then(async r => {
        if (r.status === 401 || r.status === 403) { if (live) setRead('hidden'); return }
        if (!r.ok) throw new Error(String(r.status))
        const body: unknown = await r.json()
        if (!valid(body)) throw new Error('incomplete')
        if (live) setRead(body)
      })
      .catch(() => { if (live) setRead('failed') })
    return () => { live = false }
  }, [consoleRead])
  useEffect(() => (seat ? load() : undefined), [seat, load])

  const act: Act = async (url, body, done, answer) => {
    let r: Response
    try {
      r = answer(await fetch(url, { method: 'POST',
        headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }))
    } catch {
      setSaid('The act could not be sent.')
      return
    }
    if (!r.ok) { setSaid(REFUSED[r.status] || `The act was refused (${r.status}).`); return }
    if (url.endsWith('/end')) {
      const reply: unknown = await r.json().catch(() => null)
      const n = reply && typeof reply === 'object' && 'answered' in reply
        ? Number(reply.answered) : 0
      setSaid(`${done}; ${n} requests answered.`)
    } else {
      setSaid(done)
    }
    load()
  }

  if (!seat || read === null || read === 'hidden') return null
  const canPass = read !== 'failed' && read.second_seat !== false
  return <section className="holds" aria-label="Record requests">
    <p><b>Record requests</b></p>
    <p role="status" aria-live="polite">{said}</p>
    {read === 'failed' && <p className="escrefused">Record requests could not be read.</p>}
    {read !== 'failed' && <>
      <p>Each reference is {read.reference_is}. A person who lost her link asks again, so two requests may be one person.</p>
      {read.second_seat === false && <p>No active backup seat can receive a pass.</p>}
      {read.floods.map(f => <FloodActs key={f.flood_id} f={f} act={act} seat={seat} />)}
      {read.requests.length === 0 && <p>No record requests.</p>}
      {read.requests.map(r => <Item key={r.request_id} r={r} act={act} canPass={canPass} seat={seat} />)}
    </>}
  </section>
}
