import { useCallback, useEffect, useId, useRef, useState } from 'react'
import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, useAct, useActed, useConsoleRead, useDraft, useInFlight,
  useRefusal,
} from './session'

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
// pointer-hold or Space-hold, an early release committing nothing, the ink
// ring, and the accountability line naming the human.
//
// Round three (the founder's ruling on issue 961, "Two separate presses"):
// the hold gains a second route for a seat who cannot hold. Enter, or a
// click that does not end a completed hold, opens a confirm step in place:
// the accountability line and two distinct controls, Confirm and Cancel. The
// act commits only on Confirm. No timing; deliberateness is kept by two
// activations of two different controls.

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
  answer: (r: Response) => Response) => Promise<boolean>
type Seat = { handle: string; display_name?: string }

/** THE HOLD'S DURATION (§7.5): the same number as `--dur-hold-sign` and as
 *  every sibling's `HOLD_MS`; `test_console_design.py` collects every one
 *  and holds them all equal to the token. It is deliberation time, not
 *  decoration, so reduced motion does not touch it. */
export const HOLD_MS = 900

/** THE SENTENCES THIS PANEL'S CEREMONY SHOWS A SEAT, declared here with
 *  the panel's other labels (routine, the builder's). The confirm step's
 *  shape is the sketch the founder was shown on issue 961; its words are a
 *  routine confirmation: "Confirm: " and the act's label without "Hold to",
 *  and "Cancel". The weight notes say what each act does, beside the hold
 *  (`aria-describedby`), as main's hold buttons carry theirs. */
const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`
const CANCEL = 'Cancel'
const WEIGHT = {
  answer: 'Records this class on her page and seals it in your name.',
  pass: 'Passes her request to the backup and seals the pass in your name. The reason stays with the request, read only by the two shield seats.',
  close: 'Ends the flood episode. Each marked request goes back to its own clock.',
  bulk: 'Gives every marked request with no answer yet, except those you passed on, the class not a record request, sealed once in your name.',
}

/** WHICH REQUEST OR FLOOD AN ACT LANDS ON, in the accessibility tree (issue
 *  1090). A seat moving by control hears its name and its description, never
 *  the request above it, so with two requests every choice, hold and confirm
 *  step read alike, and one person's request could carry another's answer.
 *  Each control is NAMED by what its row already shows as its identity
 *  (`name`: a request's reference, a flood's line), then its own label, and
 *  DESCRIBED by the request's reference line (`description`; a flood has
 *  none), then the weight-note it already named. `act` is the hold's own id;
 *  its confirm step and Confirm are named over Confirm's own text. Ids only,
 *  keyed by the request or the flood: no new words, and never her words, the
 *  tripwire line or the flood line. */
type Named = { act: string; name: string; description?: string }
const requestIds = (id: string) => ({ ref: `request-ref-${id}`, line: `request-line-${id}` })

/** THE CEREMONY, SHARED BY THIS PANEL'S FOUR ACTS: the `Holds.tsx` shape,
 *  one local component so a second dialect is impossible on this surface,
 *  with the second route of issue 961 beside the hold. The hold behaves as
 *  before; Enter (never a repeated key) or a click that is not the end of a
 *  completed hold opens the confirm step, and commits nothing. Focus moves
 *  to the step itself, never onto Confirm, so a second Enter commits
 *  nothing. Cancel or Escape dismisses the step in place: it closes,
 *  commits nothing and returns focus to the hold control. Focus leaving the
 *  step any other way (Tab, Shift+Tab, a click elsewhere) closes it and
 *  commits nothing, and focus stays where she put it: nothing moves it (a
 *  change of context she did not ask for). A control that is not
 *  ready opens nothing. ONE in-flight state disarms both routes: while the
 *  act is being sent, by the hold or by Confirm, neither route sends it
 *  again. The step names what it will record (`records`, the panel's own
 *  label for the chosen class), above Confirm. */
function HoldToSign(
  { ready, label, small, weight, records, named, onCommit }:
  { ready: boolean; label: string; small: string; weight: string
    records?: string; named: Named; onCommit: () => Promise<boolean | void> | void },
) {
  const weightId = useId()
  const [holding, setHolding] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [sending, setSending] = useState(false)
  const confirmingRef = useRef(false)
  const inFlight = useRef(false)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const held = useRef(false)
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const returnFocus = useRef(false)
  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    setHolding(false)
  }, [])
  useEffect(() => stop, [stop])
  useEffect(() => { if (confirming) stepRef.current?.focus() }, [confirming])
  // Clear any deferred focus return when sending ends with the control still
  // disarmed (e.g. an accepted act emptied <select>), when the chosen input
  // changes, or when the operator has already moved focus elsewhere
  // (WCAG 3.2.2 On Input / Issue 961 focus contract, R3-B1, R3-B2).
  useEffect(() => {
    if (!sending && !ready) returnFocus.current = false
  }, [sending, ready])
  useEffect(() => {
    returnFocus.current = false
  }, [records])
  useEffect(() => {
    if (!returnFocus.current || confirming || !ready) return
    returnFocus.current = false
    const at = document.activeElement
    if (at && at !== document.body && at !== control.current) return
    control.current?.focus()
  }, [ready, confirming])
  /** The one in-flight state: the act is sent once, by either route. */
  async function send(): Promise<boolean> {
    if (inFlight.current) return false
    inFlight.current = true
    setSending(true)
    try {
      return (await onCommit()) === true
    } finally {
      inFlight.current = false
      setSending(false)
    }
  }
  const commit = () => {
    stop()
    held.current = true   // the click that ends this hold opens no step
    void send()
  }
  function start() {
    if (!ready || inFlight.current || timer.current !== null) return
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
  }
  function openStep() {
    if (!ready || confirming || inFlight.current) return
    confirmingRef.current = true
    setConfirming(true)
  }
  /** `dismissed`: Cancel or Escape, which return focus to the hold
   *  control; focus that left the step stays where she put it. */
  function close(dismissed: boolean) {
    confirmingRef.current = false
    setConfirming(false)
    if (dismissed) {
      if (control.current && !control.current.disabled) {
        returnFocus.current = false
        control.current.focus()
      } else {
        returnFocus.current = true
      }
    } else {
      returnFocus.current = false
    }
  }
  async function confirm() {
    if (!ready || inFlight.current) return
    let accepted = false
    try {
      accepted = await send()
    } finally {
      if (accepted) {
        if (confirmingRef.current) close(false)
        else returnFocus.current = false
      } else if (confirmingRef.current) {
        const at = document.activeElement
        const stillHere = !at || at === document.body
          || stepRef.current?.contains(at) === true
        close(stillHere)
      }
    }
  }
  const confirmId = `${named.act}-confirm`
  return <div className="actrow">
    <button type="button" ref={control} id={named.act}
      className={`fill signhold${holding ? ' holding' : ''}`}
      disabled={!ready} aria-labelledby={`${named.name} ${named.act}`}
      aria-describedby={named.description ? `${named.description} ${weightId}` : weightId}
      onPointerDown={start} onPointerUp={stop} onPointerLeave={stop}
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
        if (ev.key === ' ' && !ev.repeat) { ev.preventDefault(); start() }
      }}
      onKeyUp={(ev) => { if (ev.key === ' ') stop() }}
      onBlur={stop}>
      {label}
      <small>{small}</small>
      <span className="holdring" data-safety-motion aria-hidden="true" />
    </button>
    <span className="wnote" id={weightId}>{weight}</span>
    {confirming && <div role="group" aria-labelledby={`${named.name} ${confirmId}`}
      aria-describedby={named.description} tabIndex={-1}
      ref={stepRef} className="confirmstep"
      onKeyDown={(ev) => {
        if (ev.key === 'Escape') { ev.preventDefault(); close(true) }
      }}
      onBlur={(ev) => {
        const next = ev.relatedTarget as Node | null
        if (!next) {
          // Disabling the Confirm button while the act is in flight fires a
          // synthetic blur with `relatedTarget === null`: keep the step open
          // so a 409 refusal still returns focus to the hold control, while
          // blurring an enabled control (e.g. Cancel) to non-focusable
          // background still closes the step.
          if (inFlight.current && ev.target instanceof HTMLButtonElement && ev.target.disabled) return
          close(false)
          return
        }
        if (!stepRef.current?.contains(next)) close(false)
      }}>
      <small>{small}</small>{' '}
      {records && <p className="wnote">{records}</p>}
      <button type="button" id={confirmId} aria-labelledby={`${named.name} ${confirmId}`}
        aria-describedby={named.description} disabled={!ready || sending}
        onClick={() => { void confirm() }}>
        {CONFIRM(label)}</button>{' '}
      <button type="button" onClick={() => { close(true) }}>{CANCEL}</button>
    </div>}
  </div>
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

function AnswerAct({ r, act, onEdit, seat }:
  { r: Request; act: Act; onEdit: () => void; seat: Seat }) {
  const [choice, setChoice] = useDraft(`record-answer:${r.request_id}`)
  const answer = useAct(setChoice)
  const url = `/api/console/record-requests/${r.request_id}/answer`
  const [sending, once] = useInFlight(url)
  const ids = requestIds(r.request_id)
  // the label's own word is its own element, so the choice box is never in
  // its own name (the box sits inside the label)
  return <>
    <label><span id={`answer-label-${r.request_id}`}>Answer</span>{' '}
      <select value={choice} disabled={sending}
        aria-labelledby={`${ids.ref} answer-label-${r.request_id}`}
        aria-describedby={ids.line}
        onChange={e => { onEdit(); setChoice(e.target.value) }}>
        <option value="">Choose an answer</option>
        {CLASSES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
      </select></label>{' '}
    <HoldToSign ready={!!choice && !sending} label="Hold to record this answer" weight={WEIGHT.answer}
      records={CLASSES.find(([v]) => v === choice)?.[1]}
      small={`answered by ${by(seat)} · sealed`}
      named={{ act: `answer-${r.request_id}`, name: ids.ref, description: ids.line }}
      onCommit={async () => {
        let ok = false
        await once(async () => {
          ok = await act(
            url,
            { answer_class: choice }, `Answer recorded for ${r.reference}.`, answer)
        })
        return ok
      }} />
  </>
}

function PassAct({ r, act, onEdit, seat }:
  { r: Request; act: Act; onEdit: () => void; seat: Seat }) {
  const [reason, setReason] = useDraft(`record-pass:${r.request_id}`)
  const answer = useAct(setReason)
  const url = `/api/console/record-requests/${r.request_id}/pass`
  const [sending, once] = useInFlight(url)
  // The console's one law for a reason: the control arms only through the
  // shared predicate (`reason.ts`), as the server refuses a reason of only
  // invisible characters. Here the reason is a closed choice, so the
  // predicate is true exactly when one is chosen.
  const ready = hasVisibleCharacter(reason) && !sending
  const ids = requestIds(r.request_id)
  return <div>
    <label><span id={`pass-label-${r.request_id}`}>Reason to pass</span>{' '}
      <select value={reason} disabled={sending}
        aria-labelledby={`${ids.ref} pass-label-${r.request_id}`}
        aria-describedby={ids.line}
        onChange={e => { onEdit(); setReason(e.target.value) }}>
        <option value="">Choose a reason</option>
        {REASONS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
      </select></label>{' '}
    <HoldToSign ready={ready} label="Hold to pass to the backup" weight={WEIGHT.pass}
      small={`passed by ${by(seat)} · reason required · sealed`}
      named={{ act: `pass-${r.request_id}`, name: ids.ref, description: ids.line }}
      onCommit={async () => {
        let ok = false
        await once(async () => {
          ok = await act(
            url,
            { reason }, `Request ${r.reference} passed to the backup.`, answer)
        })
        return ok
      }} /></div>
}

function FloodActs({ f, act, seat }: { f: Flood; act: Act; seat: Seat }) {
  const answer = useAct()
  const url = `/api/console/record-requests/floods/${f.flood_id}/end`
  const [sending, once] = useInFlight(url)
  return <div className="card esccard">
    <p id={`flood-line-${f.flood_id}`}>Flood {f.reference}: {f.marked} requests marked, {f.unanswered} with no answer yet.</p>
    <HoldToSign ready={!sending} label="Hold to close the flood" weight={WEIGHT.close}
      small={`closed by ${by(seat)}`}
      named={{ act: `flood-close-${f.flood_id}`, name: `flood-line-${f.flood_id}` }}
      onCommit={async () => {
        let ok = false
        await once(async () => {
          ok = await act(
            url,
            { answer_all_not_a_record_request: false }, `Flood ${f.reference} closed`, answer)
        })
        return ok
      }} />{' '}
    <HoldToSign ready={!sending} weight={WEIGHT.bulk}
      label="Hold to close the flood and answer every marked request with no answer yet: not a record request"
      small={`answered by ${by(seat)} · sealed`}
      named={{ act: `flood-bulk-${f.flood_id}`, name: `flood-line-${f.flood_id}` }}
      onCommit={async () => {
        let ok = false
        await once(async () => {
          ok = await act(
            url,
            { answer_all_not_a_record_request: true }, `Flood ${f.reference} closed`, answer)
        })
        return ok
      }} />
  </div>
}

function Item({ r, act, onEdit, canPass, seat }:
  { r: Request; act: Act; onEdit: () => void; canPass: boolean; seat: Seat }) {
  const members = Array.isArray(r.folded) ? r.folded : []
  const ids = requestIds(r.request_id)
  return <article className="card esccard" aria-label={`Request ${r.reference}`}>
    <p id={ids.line}>Reference <span className="mono" id={ids.ref}>{r.reference}</span>
      {r.state !== undefined && <> · {STATES[r.state] || r.state}</>}
      {r.age_minutes !== undefined && <> · asked {r.age_minutes} minutes ago</>}</p>
    {r.tripwire && <p>Her words tripped the emergency wire. No report was filed from them.</p>}
    {r.flood && <p>Marked by flood {r.flood}.</p>}
    {r.words !== undefined && (r.words !== null
      ? <p className="mono askwords">{r.words}</p>
      : <p>Her words were removed{r.words_removed ? '' : ' (none were held)'}.</p>)}
    {r.final_class === null && <>
      <AnswerAct r={r} act={act} onEdit={onEdit} seat={seat} />
      {canPass && (r.passed_by === null || r.passed_by === undefined) && <PassAct r={r} act={act} onEdit={onEdit} seat={seat} />}
    </>}
    {r.final_class !== null && <p>Answered: {r.final_class}{r.final_by && <> by <span className="mono">{r.final_by}</span></>}.</p>}
    {members.length > 0 && <>
      <p>Asked {typeof r.folded_count === 'number' ? r.folded_count : members.length} more times with the same words. Each is its own request, with its own reference and its own answer:</p>
      {members.map(m => <Item key={m.request_id} r={m} act={act} onEdit={onEdit} canPass={canPass} seat={seat} />)}
    </>}
  </article>
}

export function RecordRequests({ seat }: { seat: Seat | null }) {
  const [read, setRead] = useState<Listing | 'hidden' | 'failed' | null>(null)
  const [said, setSaid] = useRefusal('record-requests:said')
  const [acted, markActed] = useActed('record-requests')
  // After an act succeeds, the re-read may remove the control that had
  // focus: focus then goes to the status line, which says what happened,
  // never to the page. After a refusal nothing moves (the hold keeps focus).
  const status = useRef<HTMLParagraphElement | null>(null)
  const landAfterSuccess = useRef(false)
  const consoleRead = useConsoleRead()
  useEffect(() => {
    if (!seat) return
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
  }, [seat, acted, consoleRead])
  useEffect(() => {
    if (!landAfterSuccess.current) return
    landAfterSuccess.current = false
    const at = document.activeElement
    if (!at || at === document.body) status.current?.focus()
  }, [read])

  const clearSaid = useCallback(() => setSaid(null), [setSaid])
  const act: Act = async (url, body, done, answer) => {
    setSaid(null)
    let r: Response
    try {
      r = answer(await fetch(url, { method: 'POST',
        headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }))
    } catch {
      setSaid('The act could not be sent.')
      return false
    }
    if (!r.ok) {
      setSaid(REFUSED[r.status] || `The act was refused (${r.status}).`, authEpochOf(r))
      return false
    }
    if (url.endsWith('/end')) {
      const reply: unknown = await r.json().catch(() => null)
      const n = reply && typeof reply === 'object' && 'answered' in reply
        ? Number(reply.answered) : 0
      setSaid(`${done}; ${n} requests answered.`)
    } else {
      setSaid(done)
    }
    landAfterSuccess.current = true
    markActed()
    return true
  }

  if (!seat || read === null || read === 'hidden') return null
  const canPass = read !== 'failed' && read.second_seat !== false
  return <section className="holds" aria-label="Record requests">
    <p><b>Record requests</b></p>
    <p role="status" aria-live="polite" tabIndex={-1} ref={status}>{said || ''}</p>
    {read === 'failed' && <p className="escrefused">Record requests could not be read.</p>}
    {read !== 'failed' && <>
      <p>Each reference is {read.reference_is}. A person who lost her link asks again, so two requests may be one person.</p>
      {read.second_seat === false && <p>No active backup seat can receive a pass.</p>}
      {read.floods.map(f => <FloodActs key={f.flood_id} f={f} act={act} seat={seat} />)}
      {read.requests.length === 0 && <p>No record requests.</p>}
      {read.requests.map(r => <Item key={r.request_id} r={r} act={act} onEdit={clearSaid} canPass={canPass} seat={seat} />)}
    </>}
  </section>
}
