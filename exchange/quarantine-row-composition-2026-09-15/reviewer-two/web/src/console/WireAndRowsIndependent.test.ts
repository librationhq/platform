import {expect,it} from 'vitest'
import {actualWire} from './actualServerWire'
import {parseReview,parseResult} from './quarantineReview'
import {parseDispatchRows,parseEscalationRows} from './consoleRows'
it('accepts the actual independently exercised PostgreSQL API review/result relation with raw Unicode reason intact',()=>{
 const p=actualWire.review
 const r=parseReview(p,{target:p.target,actor:p.actor,reason:p.proposal.reason})
 expect(parseResult(actualWire.result,r)).toEqual(actualWire.result)
 expect(r.proposal.reason).not.toBe(r.proposal.recorded_reason)
 expect(actualWire.result.readmitted_by).toBe(p.actor.handle)
})
it('requires every typed row field across both Dispatch branches without silently shrinking the queue',()=>{
 const id='AAAAAAAA-0000-4000-8000-000000000001',id2='BBBBBBBB-0000-4000-8000-000000000002',when='2026-09-15T12:01:02.123456+05:30'
 const page={page_id:id,subject_kind:'fold_quarantine',subject_id:id2,card_id:null,contact_ref:'oncall-example',channel:'seam',sent_at:when,ack_deadline:when,stale_sealed_at:null}
 const assignment={assignment_id:id,card_id:id2,assignee_ref:'operator-example',assigned_at:when,ack_deadline:when}
 const good={pages:[page],assignments:[assignment]};expect(parseDispatchRows(good)?.pages[0].sent_at).toBe(when)
 for(const key of Object.keys(page)){const bad=Object.fromEntries(Object.entries({...page,page_id:id2}).filter(([k])=>k!==key));expect(parseDispatchRows({pages:[page,bad],assignments:[assignment]}),key).toBeNull()}
 for(const key of Object.keys(assignment)){const bad=Object.fromEntries(Object.entries(assignment).filter(([k])=>k!==key));expect(parseDispatchRows({pages:[page],assignments:[assignment,bad]}),key).toBeNull()}
 expect(good.pages[0].page_id).toBe(id)
})
it('preserves distinct same-member tasks while rejecting contradictory nullability without row loss',()=>{
 const id='aaaaaaaa-0000-4000-8000-000000000001',id2='bbbbbbbb-0000-4000-8000-000000000002'
 const task={task_id:id,member_ref:'member@example.edu',notice_id:id2,reason:'unreached_timeout',high_need:false,opened_at:'2026-09-15T00:00:00.000001Z',notice_owner_ref:null,notice_urgency:null,notice_harm_correction:null,notice_state:null}
 const second={...task,task_id:id2};expect(parseEscalationRows({escalations:[task,second]})?.escalations).toHaveLength(2)
 for(const key of ['notice_owner_ref','notice_urgency','notice_harm_correction','notice_state'])expect(parseEscalationRows({escalations:[task,{...second,[key]:[]}]})?.escalations,key).toBeUndefined()
 expect(parseEscalationRows({escalations:[task,{...second,task_id:id.toUpperCase()}]})).toBeNull()
})
