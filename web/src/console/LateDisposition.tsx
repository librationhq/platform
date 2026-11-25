import { useEffect, useState } from 'react'
import type { CardHolds } from './Holds'
import { chan } from './CaseRoom'
import { useConsoleRead } from './session'

// This is display/read lifecycle context, not authorization. The GET still
// requires the server's witnessed session cookie; the client names no actor.
type ReadSession =
  | { at: 'loading' | 'out' | 'error' }
  | { at: 'in'; who: { tenant_id: string; operator_id: string; handle: string } }

type NoticeFact = { notice_id: string; state: string; harm_correction: boolean;
  deliveries: { channel: string; state: string; count: number }[] }
type AudienceFact = { audience_idx: number; status: string; discharged_by: string | null;
  discharge_reason_recorded: boolean; dispatch_class: string; final_update: string;
  notices: NoticeFact[] }
type OrderFact = { wo_id: string; state: string; created_at: string;
  local_close_causes: string[]; abandoned: boolean; foreign_provenance: string }
type TaskFact = { task_id: string; notice_id: string; high_need: boolean;
  opened_at: string; resolved_at: string | null; resolved_by: string | null; evidence: string }
type Facts = { card_id: string; base: string; applicable: boolean; holds: CardHolds;
  audiences: AudienceFact[]; work_orders: OrderFact[]; last_inch: TaskFact[];
  capabilities: Record<string, string> }

const object = (v: unknown): v is Record<string, unknown> =>
  v !== null && typeof v === 'object' && !Array.isArray(v)
const text = (v: unknown): v is string => typeof v === 'string'
const optionalText = (v: unknown) => v === null || text(v)
const count = (v: unknown) => typeof v === 'number' && Number.isInteger(v) && v >= 0
const list = (v: unknown, check: (item: unknown) => boolean) => Array.isArray(v) && v.every(check)
const delivery = (v: unknown) => object(v) && text(v.channel) && text(v.state) && count(v.count)
const notice = (v: unknown) => object(v) && text(v.notice_id) && text(v.state)
  && typeof v.harm_correction === 'boolean' && list(v.deliveries, delivery)
const audience = (v: unknown) => object(v) && count(v.audience_idx) && text(v.status)
  && optionalText(v.discharged_by) && typeof v.discharge_reason_recorded === 'boolean'
  && text(v.dispatch_class) && text(v.final_update) && list(v.notices, notice)
const order = (v: unknown) => object(v) && text(v.wo_id) && text(v.state)
  && text(v.created_at) && list(v.local_close_causes, text) && typeof v.abandoned === 'boolean'
  && v.foreign_provenance === 'unknown'
const task = (v: unknown) => object(v) && text(v.task_id) && text(v.notice_id)
  && typeof v.high_need === 'boolean' && text(v.opened_at) && optionalText(v.resolved_at)
  && optionalText(v.resolved_by) && (v.evidence === 'open' || v.evidence === 'human_claim')
function valid(v: unknown, cardId: string): v is Facts {
  if (!object(v) || v.card_id !== cardId.toLowerCase() || !text(v.base)
      || typeof v.applicable !== 'boolean' || !object(v.holds) || !object(v.capabilities)) return false
  const h = v.holds
  const capabilities = v.capabilities
  return text(h.overlay) && list(h.live_overlays, text)
    && list(h.unserved, x => object(x) && count(x.audience_idx) && text(x.status))
    && list(h.in_flight, x => object(x) && text(x.notice_id) && count(x.audience_idx) && text(x.state))
    && list(h.open_tasks, x => object(x) && text(x.task_id) && text(x.kind) && text(x.opened_at))
    && Array.isArray(h.correction_holds) && Array.isArray(h.rest_holds)
    && list(v.audiences, audience) && list(v.work_orders, order) && list(v.last_inch, task)
    && ['finalizer', 'reporter_return', 'acceptance_transfer'].every(k => capabilities[k] === 'unavailable')
    // ruling 252: the reporter appeals through the report door
    && capabilities.appeal === 'report_door'
    && ['late_proof', 'same_human_evaluation'].every(k => capabilities[k] === 'not_evaluated')
}

/** Facts only. A failed or incomplete read never becomes an empty inventory.
 * Existing Holds remains the place to perform its own admitted human acts. */
export function LateDisposition({ cardId, session }: { cardId: string; session: ReadSession }) {
  const consoleRead = useConsoleRead()
  const identity = session.at === 'in'
    ? JSON.stringify([session.who.tenant_id, session.who.operator_id, session.who.handle])
    : null
  const [read, setRead] = useState<{ card: string; identity: string; data?: Facts; error?: string } | null>(null)
  useEffect(() => {
    let live = true
    setRead(null)
    if (identity === null) return () => { live = false }
    consoleRead(`/api/console/cards/${cardId}/late-disposition`)
      .then(async r => {
        if (!r.ok) throw new Error(r.status === 401 ? 'Sign in to read this card.' : `Read unavailable (${r.status}).`)
        const data: unknown = await r.json()
        if (!valid(data, cardId)) throw new Error('The response was incomplete; obligations are unknown.')
        if (live) setRead({ card: cardId, identity, data })
      }).catch((error: unknown) => {
        if (live) setRead({ card: cardId, identity, error: error instanceof Error ? error.message : 'Read unavailable. Obligations are unknown.' })
      })
    return () => { live = false }
  }, [cardId, identity, consoleRead])
  // Match during render too: an effect cleanup alone would leave the old
  // identity's facts visible until the next effect ran. Cleanup's live flag
  // also prevents an earlier response from replacing the current result.
  if (session.at === 'loading') return null
  if (session.at !== 'in') return <section className="holds" aria-label="Late disposition facts">
    <p className="escrefused" role="status"><b>Late disposition facts could not be read</b> — {session.at === 'out'
      ? 'Sign in to read this card.' : 'The operator session could not be read; obligations are unknown.'}</p>
  </section>
  if (!read || read.card !== cardId || read.identity !== identity) return null
  const data = read.data
  return <section className="holds" aria-label="Late disposition facts">
    {read.error && <p className="escrefused" role="status"><b>Late disposition facts could not be read</b> — {read.error}</p>}
    {data && <details className="card esccard">
      <summary>Late completion is not available.</summary>
      <p>Ending this card as not campus: this is a snapshot, not permission to close. Viewing it changes no work or obligations.</p>
      {!data.applicable && <p>This card is not active; late disposition does not apply to its current state: <span className="mono">{data.base}</span>.</p>}
      <p>Reporter return is not available for this disposition. The reporter can appeal it through the report door. Proof for this disposition has not been evaluated. Accepted-work and transfer accounting are not available.</p>
      <p>Existing holds above: {data.holds.unserved.length} owed audience slots, {data.holds.in_flight.length} notices in flight, {data.holds.open_tasks.length} open clock tasks. Emergency hold: {data.holds.live_overlays.includes(data.holds.overlay) ? 'present' : 'not present'}. Clearing these is not readiness.</p>
      <h3>Audience history</h3>
      {data.audiences.length === 0 && <p>No audience rows recorded. This does not establish readiness.</p>}
      {data.audiences.map(a => <div key={a.audience_idx} className="esccard">
        <p>Audience slot {a.audience_idx}: <span className="mono">{a.status}</span>. Dispatch record: <span className="mono">{a.dispatch_class}</span>.</p>
        {a.final_update === 'unavailable' && <p>Final update still needed; its performer and linked completion evidence are unavailable. Ending an old notice is not this update.</p>}
        {a.status === 'unserved' && <p>This audience is still owed. Withdrawn or rejected drafts do not discharge it.</p>}
        {a.discharged_by && <p>Recorded discharge by <span className="mono">{a.discharged_by}</span>; reason {a.discharge_reason_recorded ? 'recorded' : 'not recorded'}. A future disposition by the same human has not been evaluated.</p>}
        {a.notices.length === 0 && <p>No notice rows recorded; no claim that people were reached.</p>}
        <ul>{a.notices.map(n => <li key={n.notice_id}>
          <span className="mono">{n.notice_id} · {n.state}</span>{n.harm_correction && ' · harm correction, not a routine final update'}
          {n.deliveries.length === 0 ? ' · no delivery rows recorded' : <ul>{n.deliveries.map(d => <li key={`${d.channel}:${d.state}`}><span className="mono">{chan(d.channel)} · {d.state}</span>: {d.count} delivery rows</li>)}</ul>}
        </li>)}</ul>
      </div>)}
      <p>Delivery states are historical facts, not final-update reach. Missing, suppressed or ambiguous rows and email provider acceptance do not establish that people were reached.</p>
      <h3>Work-order history</h3>
      {data.work_orders.length === 0 && <p>No work-order rows recorded; foreign work has not been ruled out.</p>}
      <ul>{data.work_orders.map(w => <li key={w.wo_id}><span className="mono">{w.wo_id} · {w.state}</span> · created <span className="mono">{w.created_at}</span>. Local close causes: <span className="mono">{w.local_close_causes.join(', ') || 'not recorded'}</span>{w.abandoned && ' · abandoned locally'}. Foreign cancellation is unknown; local closure is not a vendor receipt.</li>)}</ul>
      <h3>Last-inch work</h3>
      <p>Open high-need tasks already enter the on-call page lane at any hour when configured. That lane does not prove a physical send, receipt, acceptance or transfer.</p>
      {data.last_inch.length === 0 && <p>No last-inch task rows recorded. Acceptance and transfer remain unevaluated.</p>}
      <ul>{data.last_inch.map(t => <li key={t.task_id}><span className="mono">{t.task_id}</span> · notice <span className="mono">{t.notice_id}</span>{t.high_need && ' · high need'} · {t.evidence === 'open' ? 'open task' : <>Human resolution claim by <span className="mono">{t.resolved_by}</span> at <span className="mono">{t.resolved_at}</span> — not a delivery receipt</>}</li>)}</ul>
    </details>}
  </section>
}
