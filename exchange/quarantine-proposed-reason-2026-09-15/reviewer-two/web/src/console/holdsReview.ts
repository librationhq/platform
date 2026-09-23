import { hasVisibleCharacter } from './reason'
import { actorKey, copyActor, isId, recordedTime, sameTime, validSeat } from './freezeReview'
import type { Seat } from './freezeReview'
import { recordedReasonMatches, validReason as plainReason, words } from './noticeReview'
import type { NoticeWords } from './CaseRoom'
export type { Seat }
export type Act = 'audience_discharge' | 'notice_resolve' | 'stale_resolve'
export type AudienceHold = { audience_idx: number; status: string }
export type NoticeHold = { notice_id: string; audience_idx: number; state: string }
export type TaskHold = { task_id: string; kind: string; opened_at: string }
export type CardHolds = { card_id: string; overlay: string; live_overlays: string[]; unserved: AudienceHold[]; in_flight: NoticeHold[]; open_tasks: TaskHold[] }
export type Proposal = { act: Act; actor: Seat; reason: string; cardId: string | null; targetId: string; audienceIdx?: number; current: CardHolds | null }
type Audience = {card_id:string; audience_idx:number; status:'unserved'|'served'|'discharged'}
type Base = {format:'holds-action-review/v1'; actor:Seat; commitment:string}
export type DischargeReview = Base & {act:'audience_discharge'; target:{audience:Audience; in_flight:[]}; proposal:{reason:string; recorded_reason:string; audience_status:'discharged'}}
export type EndingReview = Base & {act:'notice_resolve'; target:{notice:{notice_id:string;card_id:string;audience_idx:number;state:'notice_active'};words:NoticeWords;audience:Audience;queued_rows_to_withdraw:number};proposal:{reason:string;recorded_reason:string;notice_state:'notice_resolved';audience_status:Audience['status']}}
export type StaleReview = Base & {act:'stale_resolve';target:{task:TaskHold & {card_id:string|null;resolved_at:null};open_tasks:TaskHold[];stale_pending:boolean|null};proposal:{reason:string;task_resolved:true;stale_pending:boolean|null}}
export type HoldsReview = DischargeReview | EndingReview | StaleReview
export type Receipt = {kind:'event_staging';staging_id:string;at:string}|{kind:'escalation_task';task_id:string}
export type Result = {record:Receipt; actor:string; at:string; message:string}
// Proposed factual/circumstance copy; COPY.md records its branch and status.
export const CHANGED = 'The proposal changed. Return to editing and review it again.'
export const INVALID = 'The action review could not be verified. Review it again before confirming.'
export const UNAVAILABLE = 'The action review is unavailable.'
export const UNKNOWN = 'The action result could not be verified. This attempt will not be repeated here.'
export const PRIOR = 'A previous request for this target still needs its recorded outcome checked.'
export const PENDING = 'This request is awaiting a result.'
export const REFUSAL_STATUSES = [401,404,409,422]
export const labels = {
  audience_discharge:['Review obligation discharge','Discharge this obligation','Why this obligation is being discharged, in your words'],
  notice_resolve:['Review notice ending','End this notice','Why this notice is ending, in your words'],
  stale_resolve:['Review escalation resolution','Resolve this escalation','Why this escalation task is being resolved, in your words'],
} as const
export function consequence(r: HoldsReview): string {
  if (r.act === 'audience_discharge') return 'Records this audience obligation as discharged. This does not establish that anyone was told, and it does not prevent a later notice.'
  if (r.act === 'notice_resolve') return `Ends this notice and withdraws the ${r.target.queued_rows_to_withdraw} queued deliveries shown in this review. Messages already being sent may still arrive. Delivered messages are not recalled. The resulting audience status does not establish delivery.`
  return 'Records this escalation task as resolved. ' + (r.target.task.card_id === null
    ? 'This task is not associated with a card.' : `The review shows ${r.target.open_tasks.length - 1} other open escalation tasks on this card.`)
    + ' Resolving this task does not establish that the problem is fixed or that the card can close.'
}
type Obj=Record<string,unknown>
const obj=(v:unknown):v is Obj=>v!==null && typeof v==='object' && !Array.isArray(v)
const keys=(v:unknown,names:readonly string[]):v is Obj=>obj(v) && Object.keys(v).length===names.length && names.every(n=>Object.hasOwn(v,n))
const str=(v:unknown):v is string=>typeof v==='string'
const text=(v:unknown):v is string=>str(v)&&hasVisibleCharacter(v)
const integer=(v:unknown):v is number=>Number.isSafeInteger(v)
export const sameId=(a:unknown,b:unknown):boolean=>isId(a)&&isId(b)&&a.toLowerCase()===b.toLowerCase()
const audience=(v:unknown):v is Audience=>keys(v,['card_id','audience_idx','status'])&&isId(v.card_id)&&integer(v.audience_idx)&&str(v.status)&&['unserved','served','discharged'].includes(v.status)
const task=(v:unknown):v is TaskHold=>keys(v,['task_id','kind','opened_at'])&&isId(v.task_id)&&text(v.kind)&&recordedTime(v.opened_at)
const sameTask=(a:TaskHold,b:TaskHold)=>sameId(a.task_id,b.task_id)&&a.kind===b.kind&&sameTime(a.opened_at,b.opened_at)
function frozen<T>(v:T):T {
  const copy=JSON.parse(JSON.stringify(v)) as T
  function freeze(x:unknown) {if (x!==null && typeof x==='object') {Object.values(x).forEach(freeze);Object.freeze(x)}}
  freeze(copy);return copy
}
export function validReason(act:Act,reason:string) {
  return act==='stale_resolve' ? Array.from(reason).length<=512 && hasVisibleCharacter(reason) : plainReason(reason)
}
// Python 3.12 str.strip's full finite whitespace set, independently generated
// in python-strip-fixtures.json. Validation/display only: never alter the wire
// actor or raw human reason. Unlike JS trim, BOM is preserved and NEL is removed.
export function recordedActor(handle:string):string {
  return handle.replace(/^[\u0009-\u000d\u001c-\u0020\u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+|[\u0009-\u000d\u001c-\u0020\u0085\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+$/g,'')
}
export function parseHolds(v:unknown,cardId:string):CardHolds|null {
  if (!keys(v,['card_id','overlay','live_overlays','unserved','in_flight','open_tasks']) || !sameId(v.card_id,cardId)
    || !text(v.overlay) || !Array.isArray(v.live_overlays) || !v.live_overlays.every(text)
    || new Set(v.live_overlays).size!==v.live_overlays.length || !Array.isArray(v.unserved)
    || !Array.isArray(v.in_flight)||!Array.isArray(v.open_tasks)) return null
  const slots=new Set<number>(), notices=new Set<string>(),tasks=new Set<string>()
  for(const a of v.unserved) {
    if(!keys(a,['audience_idx','status'])||!integer(a.audience_idx)||a.status!=='unserved'||slots.has(a.audience_idx))return null
    slots.add(a.audience_idx)
  }
  for(const n of v.in_flight) {
    if(!keys(n,['notice_id','audience_idx','state'])||!isId(n.notice_id)||!integer(n.audience_idx)
      ||!str(n.state)||!['approved','dispatching','notice_active'].includes(n.state)||notices.has(n.notice_id.toLowerCase()))return null
    notices.add(n.notice_id.toLowerCase())
  }
  for(const t of v.open_tasks) {if(!task(t)||tasks.has(t.task_id.toLowerCase()))return null;tasks.add(t.task_id.toLowerCase())}
  return frozen(v as CardHolds)
}
export function targetKey(p:Pick<Proposal,'act'|'targetId'|'audienceIdx'>) {
  return JSON.stringify([p.act,p.targetId.toLowerCase(),p.act==='audience_discharge'?p.audienceIdx:null])
}
export function reviewTarget(r:HoldsReview):Pick<Proposal,'act'|'targetId'|'audienceIdx'> {
  return r.act==='audience_discharge'?{act:r.act,targetId:r.target.audience.card_id,audienceIdx:r.target.audience.audience_idx}
    :{act:r.act,targetId:r.act==='notice_resolve'?r.target.notice.notice_id:r.target.task.task_id}
}
export function reviewCard(r:HoldsReview) {return r.act==='stale_resolve'?r.target.task.card_id:r.target.audience.card_id}
export function finalUrl(p:Pick<Proposal,'act'|'targetId'|'audienceIdx'>) {
  return p.act==='audience_discharge'?`/api/console/cards/${p.targetId}/audiences/${p.audienceIdx}/discharge`
    :p.act==='notice_resolve'?`/api/console/notices/${p.targetId}/resolve`:`/api/console/stale/${p.targetId}/resolve`
}
export const reviewUrl=(p:Pick<Proposal,'act'|'targetId'|'audienceIdx'>)=>`${finalUrl(p)}-review`
export const finalBody=(r:HoldsReview)=>({reason:r.proposal.reason,review_commitment:r.commitment})
export function parseReview(v:unknown,p:Proposal):HoldsReview {
  const fail=():never=>{throw new Error(INVALID)}
  if(!validSeat(p.actor)||!validReason(p.act,p.reason)||!isId(p.targetId)
    ||!keys(v,['format','act','actor','target','proposal','commitment'])||v.format!=='holds-action-review/v1'||v.act!==p.act
    ||!validSeat(v.actor)||actorKey(v.actor)!==actorKey(p.actor)||!str(v.commitment)||v.commitment.length!==64||!/^[0-9a-f]{64}$/.test(v.commitment)
    ||!obj(v.target)||!obj(v.proposal)||v.proposal.reason!==p.reason)return fail()
  const t=v.target,q=v.proposal
  if(p.cardId!==null && (!p.current||!sameId(p.current.card_id,p.cardId)))return fail()
  if(p.act==='audience_discharge') {
    if(!keys(t,['audience','in_flight'])||!audience(t.audience)||t.audience.status!=='unserved'
      ||!sameId(t.audience.card_id,p.cardId)||!sameId(p.targetId,p.cardId)||t.audience.audience_idx!==p.audienceIdx
      ||!Array.isArray(t.in_flight)||t.in_flight.length!==0||!keys(q,['reason','recorded_reason','audience_status'])
      ||q.audience_status!=='discharged'||!str(q.recorded_reason)||!recordedReasonMatches(p.reason,q.recorded_reason)
      ||!p.current?.unserved.some(a=>a.audience_idx===p.audienceIdx&&a.status==='unserved')
      ||p.current.in_flight.some(n=>n.audience_idx===p.audienceIdx))return fail()
  } else if(p.act==='notice_resolve') {
    if(!keys(t,['notice','words','audience','queued_rows_to_withdraw'])||!keys(t.notice,['notice_id','card_id','audience_idx','state'])
      ||!sameId(t.notice.notice_id,p.targetId)||!sameId(t.notice.card_id,p.cardId)||!integer(t.notice.audience_idx)||t.notice.state!=='notice_active'
      ||!words(t.words)||!audience(t.audience)||!sameId(t.audience.card_id,t.notice.card_id)||t.audience.audience_idx!==t.notice.audience_idx
      ||!integer(t.queued_rows_to_withdraw)||t.queued_rows_to_withdraw<0||!keys(q,['reason','recorded_reason','notice_state','audience_status'])
      ||q.notice_state!=='notice_resolved'||q.audience_status!==(t.audience.status==='unserved'?'served':t.audience.status)
      ||!str(q.recorded_reason)||!recordedReasonMatches(p.reason,q.recorded_reason)
      ||!p.current?.in_flight.some(n=>sameId(n.notice_id,p.targetId)&&n.audience_idx===(t.notice as EndingReview['target']['notice']).audience_idx&&n.state==='notice_active'))return fail()
  } else {
    if(!keys(t,['task','open_tasks','stale_pending'])||!keys(t.task,['task_id','card_id','kind','opened_at','resolved_at'])
      ||!sameId(t.task.task_id,p.targetId)||!text(t.task.kind)||!recordedTime(t.task.opened_at)||t.task.resolved_at!==null
      ||!(p.cardId===null?t.task.card_id===null:sameId(t.task.card_id,p.cardId))||!Array.isArray(t.open_tasks)||!t.open_tasks.length
      ||!t.open_tasks.every(task)||!keys(q,['reason','task_resolved','stale_pending'])||q.task_resolved!==true)return fail()
    const list=t.open_tasks as TaskHold[],named=t.task as StaleReview['target']['task']
    if(!list.some(x=>sameTask(x,named))||list.some((x,i)=>i>0&&list[i-1].task_id.toLowerCase()>=x.task_id.toLowerCase()))return fail()
    if(p.cardId===null) {if(t.stale_pending!==null||q.stale_pending!==null||list.length!==1||p.current!==null)return fail()}
    else {
      if(typeof t.stale_pending!=='boolean'||q.stale_pending!==(list.length===1?false:t.stale_pending)
        ||p.current!.open_tasks.length!==list.length||!p.current!.open_tasks.every(x=>list.some(y=>sameTask(x,y))))return fail()
    }
  }
  return frozen({...v,actor:copyActor(v.actor)}) as HoldsReview
}
export function parseResult(v:unknown,r:HoldsReview):Result|null {
  if(!obj(v)||v.format!=='holds-action-result/v1'||v.act!==r.act||v.reason!==r.proposal.reason)return null
  const actor=r.act==='stale_resolve'?r.actor.handle:recordedActor(r.actor.handle)
  if(r.act==='stale_resolve') {
    if(!keys(v,['format','act','reason','resolved','task_id','card_id','resolved_by','resolved_at','stale_pending','record'])
      ||v.resolved!==true||!sameId(v.task_id,r.target.task.task_id)||!(r.target.task.card_id===null?v.card_id===null:sameId(v.card_id,r.target.task.card_id))
      ||v.resolved_by!==actor||!recordedTime(v.resolved_at)||v.stale_pending!==r.proposal.stale_pending
      ||!keys(v.record,['kind','task_id'])||v.record.kind!=='escalation_task'||!sameId(v.record.task_id,r.target.task.task_id))return null
    return frozen({record:{kind:'escalation_task',task_id:v.record.task_id as string},actor,at:v.resolved_at,message:'The escalation task was recorded as resolved.'})
  }
  if(v.recorded_reason!==r.proposal.recorded_reason||!keys(v.record,['kind','staging_id','at'])||v.record.kind!=='event_staging'||!isId(v.record.staging_id)||!recordedTime(v.record.at))return null
  if(r.act==='audience_discharge') {
    if(!keys(v,['format','act','reason','recorded_reason','card_id','audience_idx','status','discharged_by','record'])
      ||!sameId(v.card_id,r.target.audience.card_id)||v.audience_idx!==r.target.audience.audience_idx||v.status!=='discharged'||v.discharged_by!==actor)return null
  } else if(!keys(v,['format','act','reason','recorded_reason','notice_id','state','held_rows_withdrawn','resolved_by','audience','record'])
    ||!sameId(v.notice_id,r.target.notice.notice_id)||v.state!=='notice_resolved'||v.held_rows_withdrawn!==r.target.queued_rows_to_withdraw||v.resolved_by!==actor
    ||!audience(v.audience)||!sameId(v.audience.card_id,r.target.audience.card_id)||v.audience.audience_idx!==r.target.audience.audience_idx||v.audience.status!==r.proposal.audience_status)return null
  return frozen({record:{kind:'event_staging',staging_id:v.record.staging_id,at:v.record.at},actor,at:v.record.at,
    message:r.act==='audience_discharge'?'The obligation discharge was recorded.':'The notice ending was recorded.'})
}
