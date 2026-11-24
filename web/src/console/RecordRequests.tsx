import { useCallback, useEffect, useState } from 'react'

// Issue 528: a person asked what the campus holds or did about her, and the
// shield officer or its named backup answers. This panel is theirs alone:
// for any other seat the read answers 403 and the panel renders nothing.
// Her words are shown as text (React escapes them); nothing typed here
// reaches her page, because every answer is one of four classes and a pass
// takes a reason from a closed set. The labels are routine (the hand's).

type Folded = { request_id: string; reference: string; created_at: string;
  interim_class: string | null; final_class: string | null }
type Request = { request_id: string; reference: string; created_at: string;
  age_minutes: number; state: string; routed_to: string; escalated: boolean;
  passed_by: string | null; pass_reason: string | null;
  interim_class: string | null; final_class: string | null;
  final_by: string | null; words: string | null; words_removed: boolean;
  tripwire: boolean; flood: string | null; folded_count: number; folded: Folded[] }
type Flood = { flood_id: string; reference: string; opened_at: string;
  marked: number; unanswered: number }
type Listing = { requests: Request[]; floods: Flood[]; reference_is: string }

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
  409: 'Refused: it already has that answer, it was passed on, or only the officer may pass it.',
}
const STATES: Record<string, string> = {
  waiting: 'Waiting for a first answer', escalated: 'Escalated to the backup',
  passed: 'Passed to the backup', interim: 'Waiting for her proof',
  answered: 'Answered',
}

const text = (v: unknown): v is string => typeof v === 'string'
function valid(v: unknown): v is Listing {
  if (v === null || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  return Array.isArray(o.requests) && Array.isArray(o.floods) && text(o.reference_is)
    && o.requests.every(r => r !== null && typeof r === 'object'
      && text((r as Request).request_id) && text((r as Request).reference))
}

export function RecordRequests({ seat }: { seat: { handle: string } | null }) {
  const [read, setRead] = useState<Listing | 'hidden' | 'failed' | null>(null)
  const [said, setSaid] = useState('')
  const [choice, setChoice] = useState<Record<string, string>>({})
  const [passClass, setPassClass] = useState<Record<string, string>>({})
  const load = useCallback(() => {
    let live = true
    fetch('/api/console/record-requests')
      .then(async r => {
        if (r.status === 401 || r.status === 403) { if (live) setRead('hidden'); return }
        if (!r.ok) throw new Error(String(r.status))
        const body: unknown = await r.json()
        if (!valid(body)) throw new Error('incomplete')
        if (live) setRead(body)
      })
      .catch(() => { if (live) setRead('failed') })
    return () => { live = false }
  }, [])
  useEffect(() => (seat ? load() : undefined), [seat, load])

  async function act(url: string, body: unknown, done: string) {
    const r = await fetch(url, { method: 'POST',
      headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
    if (!r.ok) { setSaid(REFUSED[r.status] || `The act was refused (${r.status}).`); return }
    if (url.endsWith('/close')) {
      const reply: unknown = await r.json()
      const n = reply && typeof reply === 'object' && 'answered' in reply
        ? Number(reply.answered) : 0
      setSaid(`${done}; ${n} requests answered.`)
    } else {
      setSaid(done)
    }
    load()
  }

  if (!seat || read === null || read === 'hidden') return null
  return <section className="holds" aria-label="Record requests">
    <p><b>Record requests</b></p>
    <p role="status" aria-live="polite">{said}</p>
    {read === 'failed' && <p className="escrefused">Record requests could not be read.</p>}
    {read !== 'failed' && <>
      <p>Each reference is {read.reference_is}. A person who lost her link asks again, so two requests may be one person.</p>
      {read.floods.map(f => <div key={f.flood_id} className="card esccard">
        <p>Flood {f.reference}: {f.marked} requests marked, {f.unanswered} unanswered.</p>
        <button type="button" onClick={() => { void act(
          `/api/console/record-requests/floods/${f.flood_id}/close`,
          { answer_all_not_a_record_request: false }, `Flood ${f.reference} closed`) }}>
          Close the flood</button>{' '}
        <button type="button" onClick={() => { void act(
          `/api/console/record-requests/floods/${f.flood_id}/close`,
          { answer_all_not_a_record_request: true }, `Flood ${f.reference} closed`) }}>
          Close the flood and answer every marked request: not a record request</button>
      </div>)}
      {read.requests.length === 0 && <p>No record requests.</p>}
      {read.requests.map(r => <article key={r.request_id} className="card esccard"
        aria-label={`Request ${r.reference}`}>
        <p>Reference <span className="mono">{r.reference}</span> · {STATES[r.state] || r.state} · asked {r.age_minutes} minutes ago</p>
        {r.tripwire && <p>Her words tripped the emergency wire. No report was filed from them.</p>}
        {r.flood && <p>Marked by flood {r.flood}.</p>}
        {r.words !== null
          ? <p className="mono askwords">{r.words}</p>
          : <p>Her words were removed{r.words_removed ? '' : ' (none were held)'}.</p>}
        {r.folded_count > 0 && <p>Asked {r.folded_count} more times with the same words.</p>}
        {r.final_class === null && <>
          <label>Answer{' '}
            <select value={choice[r.request_id] || ''}
              onChange={e => { setChoice({ ...choice, [r.request_id]: e.target.value }) }}>
              <option value="">Choose an answer</option>
              {CLASSES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </select></label>{' '}
          <button type="button" disabled={!choice[r.request_id]} onClick={() => { void act(
            `/api/console/record-requests/${r.request_id}/answer`,
            { answer_class: choice[r.request_id] }, `Answer recorded for ${r.reference}.`) }}>
            Record this answer</button>
          {r.passed_by === null && <p>
            <label>Reason to pass{' '}
              <select value={passClass[r.request_id] || ''}
                onChange={e => { setPassClass({ ...passClass, [r.request_id]: e.target.value }) }}>
                <option value="">Choose a reason</option>
                {REASONS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
              </select></label>{' '}
            <button type="button" disabled={!passClass[r.request_id]} onClick={() => { void act(
              `/api/console/record-requests/${r.request_id}/pass`,
              { reason: passClass[r.request_id] }, `Request ${r.reference} passed to the backup.`) }}>
              Pass to the backup</button></p>}
        </>}
        {r.final_class !== null && <p>Answered: {r.final_class} by <span className="mono">{r.final_by}</span>.</p>}
      </article>)}
    </>}
  </section>
}
