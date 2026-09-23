import type { Posture, Proposal, Seat, SendReview, SendResult } from './freezeReview'
export const ACTOR: Seat = { operator_id: '00000000-0000-4000-8000-0000000000AA', handle: 'ops-fiction', display_name: 'Fiction Operator', tenant_id: '00000000-0000-4000-8000-0000000000BB', seat: 'Example Campus · Fiction Operator' }
export const TIME = '2026-09-14T12:00:00.123456+00:00'
export const RAW = '  Prepare another routing check.\u00a0'
export function posture(global = false, campus = false, source: Posture['attribution_source'] = global ? 'unavailable' : campus ? 'episode' : null): Posture {
  return { sends_open: !global && !campus, frozen_globally: global, frozen_for_campus: campus,
    scope: global ? 'global' : campus ? 'tenant' : null, attribution_source: source,
    thrown_by: source === 'episode' || source === 'campus_record' ? global ? 'global-operator' : 'previous-campus-operator' : null,
    reason: source === 'episode' || source === 'campus_record' ? 'Prior stop reason' : null,
    at: source === 'episode' || source === 'campus_record' ? TIME : null, last_beat_at: null }
}
export function proposal(p = posture(), actor = ACTOR, reason = RAW): Proposal { return {act:p.frozen_for_campus ? 'lift' : 'freeze',current:p,actor,reason} }
export function review(p = proposal()): SendReview {
  const frozen = p.act === 'freeze'
  return {format:'campus-send-review/v1',act:p.act,target:{tenant_id:p.actor.tenant_id,campus_name:'Example Campus'},
    current:{frozen_globally:p.current.frozen_globally,frozen_for_campus:p.current.frozen_for_campus,sends_open:p.current.sends_open,
      campus_stop:p.current.frozen_for_campus?{actor_ref:p.current.scope==='tenant'?p.current.thrown_by!:'campus-operator',reason:p.current.scope==='tenant'?p.current.reason!:'A campus stop',at:TIME}:null},
    proposal:{reason:p.reason,frozen_for_campus:frozen,sends_open:!p.current.frozen_globally&&!frozen},actor:{...p.actor},commitment:'a'.repeat(64)}
}
export function result(r = review()): SendResult {
  const p=posture(r.current.frozen_globally,r.proposal.frozen_for_campus,r.current.frozen_globally?'episode':r.proposal.frozen_for_campus?'episode':null)
  if(!r.current.frozen_globally&&r.proposal.frozen_for_campus) {p.thrown_by=r.actor.handle;p.reason=r.proposal.reason;p.at=TIME.replace('+00:00','Z')}
  return {format:'campus-send-result/v1',act:r.act,target:{...r.target},episode:{episode_id:'00000000-0000-4000-8000-0000000000CC',scope:'tenant',tenant_id:r.target.tenant_id,action:r.act==='freeze'?'frozen':'unfrozen',actor_ref:r.actor.handle,reason:r.proposal.reason,at:TIME},posture:p}
}
export function response(body:unknown,status=200) {return new Response(JSON.stringify(body),{status})}
export function deferred<T>() {let resolve!:(v:T)=>void;let reject!:(e:unknown)=>void;const promise=new Promise<T>((yes,no)=>{resolve=yes;reject=no});return {promise,resolve,reject}}
