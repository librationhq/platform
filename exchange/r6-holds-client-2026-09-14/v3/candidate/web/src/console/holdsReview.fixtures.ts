import type { Act, CardHolds, HoldsReview, Proposal, Seat } from './holdsReview'
export const card='aaaaaaaa-0000-0000-0000-000000000001'
export const notice='bbbbbbbb-0000-0000-0000-000000000001'
export const task='cccccccc-0000-0000-0000-000000000001'
export const otherTask='cccccccc-0000-0000-0000-000000000002'
export const at='2026-09-14T10:00:00.123456Z'
export const seat:Seat={operator_id:'dddddddd-0000-0000-0000-000000000001',tenant_id:'eeeeeeee-0000-0000-0000-000000000001',handle:'operator@example.edu',display_name:'Fictional operator',seat:'Example campus · Fictional operator'}
export const holds:CardHolds={card_id:card,overlay:'none',live_overlays:['engaged','contact_attempted'],unserved:[{audience_idx:-1,status:'unserved'}],in_flight:[{notice_id:notice,audience_idx:0,state:'notice_active'}],open_tasks:[{task_id:task,kind:'no_update',opened_at:at}]}
export function proposal(act:Act,reason='  Observed reason  ',actor=seat,current:CardHolds|null=structuredClone(holds)):Proposal {
  return {act,actor:{...actor},reason,cardId:current?.card_id??null,current,targetId:act==='audience_discharge'?card:act==='notice_resolve'?notice:task,audienceIdx:act==='audience_discharge'?-1:undefined}
}
export function review(p:Proposal):HoldsReview {
  const base={format:'holds-action-review/v1' as const,actor:{...p.actor},commitment:'a'.repeat(64)}
  if(p.act==='audience_discharge')return {...base,act:p.act,target:{audience:{card_id:p.targetId,audience_idx:p.audienceIdx!,status:'unserved'},in_flight:[]},proposal:{reason:p.reason,recorded_reason:p.reason.replace(/^ +| +$/g,''),audience_status:'discharged'}}
  if(p.act==='notice_resolve')return {...base,act:p.act,target:{notice:{notice_id:p.targetId,card_id:p.cardId!,audience_idx:0,state:'notice_active'},words:{source:'signed_artifact',body:'Use the north route.',refusal:null,instruction:'Use the north route.'},audience:{card_id:p.cardId!,audience_idx:0,status:'unserved'},queued_rows_to_withdraw:2},proposal:{reason:p.reason,recorded_reason:p.reason.replace(/^ +| +$/g,''),notice_state:'notice_resolved',audience_status:'served'}}
  const tasks=p.current?.open_tasks??[{task_id:p.targetId,kind:'no_update',opened_at:at}]
  return {...base,act:p.act,target:{task:{...tasks.find(t=>t.task_id.toLowerCase()===p.targetId.toLowerCase())!,card_id:p.cardId,resolved_at:null},open_tasks:structuredClone(tasks).sort((a,b)=>a.task_id.toLowerCase().localeCompare(b.task_id.toLowerCase())),stale_pending:p.cardId===null?null:true},proposal:{reason:p.reason,task_resolved:true,stale_pending:p.cardId===null?null:tasks.length>1}}
}
export function receipt(r:HoldsReview) {
  const base={format:'holds-action-result/v1',act:r.act,reason:r.proposal.reason}
  if(r.act==='stale_resolve')return {...base,resolved:true,task_id:r.target.task.task_id,card_id:r.target.task.card_id,resolved_by:r.actor.handle,resolved_at:at,stale_pending:r.proposal.stale_pending,record:{kind:'escalation_task',task_id:r.target.task.task_id}}
  const common={...base,recorded_reason:r.proposal.recorded_reason,record:{kind:'event_staging',staging_id:'ffffffff-0000-0000-0000-000000000001',at}}
  return r.act==='audience_discharge'?{...common,...r.target.audience,status:'discharged',discharged_by:r.actor.handle}
    :{...common,notice_id:r.target.notice.notice_id,state:'notice_resolved',held_rows_withdrawn:r.target.queued_rows_to_withdraw,resolved_by:r.actor.handle,audience:{...r.target.audience,status:r.proposal.audience_status}}
}
