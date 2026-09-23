import type {Quarantined, Review, Result, Seat} from './quarantineReview'
export const ACTOR:Seat={operator_id:'aaaaaaaa-0000-4000-8000-000000000001',tenant_id:'bbbbbbbb-0000-4000-8000-000000000001',handle:'dean-rivera',display_name:'Dean Rivera',seat:'Example Campus · Dean Rivera'}
export const QID='cccccccc-0000-4000-8000-000000000001'
export const OTHER='cccccccc-0000-4000-8000-000000000002'
export const RAW='  the recorded reason was false  '
export function qrow(id=QID):Quarantined{return {quarantine_id:id,reason:'queue row names no usable source_channel',quarantined_at:'2026-09-14T12:00:00.123456Z',source:'spine.intake_overflow',readmittable:true,claimed_channel:'member_sms',claimed_tier:'unverified',claimed_lane:'tripwire_lexicon'}}
export function review(q=qrow(),reason=RAW,actor=ACTOR):Review{return {format:'quarantine-readmit-review/v1',target:q,actor,proposal:{reason,recorded_reason:reason.replace(/^[ \u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]+|[ \u00a0\u1680\u2000-\u200a\u202f\u205f\u3000]+$/g,'')},commitment:'a'.repeat(64)}}
export function result(r=review(),overflow=false):Result{return {format:'quarantine-readmit-result/v1',quarantine_id:r.target.quarantine_id,actor:r.actor,reason:r.proposal.reason,recorded_reason:r.proposal.recorded_reason,readmitted_by:r.actor.handle,readmitted_at:'2026-09-15T12:00:00.123456+00:00',...(overflow?{disposition:'overflowed' as const,overflow_id:'dddddddd-0000-4000-8000-000000000001'}:{disposition:'admitted' as const,card_id:'eeeeeeee-0000-4000-8000-000000000001',report_id:'ffffffff-0000-4000-8000-000000000001'})}}
export const response=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status,headers:{'Content-Type':'application/json'}})
export function deferred<T>(){let resolve!:(v:T)=>void,reject!:(e:Error)=>void;const promise=new Promise<T>((ok,no)=>{resolve=ok;reject=no});return {promise,resolve,reject}}
