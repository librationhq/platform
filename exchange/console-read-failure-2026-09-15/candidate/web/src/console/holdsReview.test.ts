import { describe,expect,it } from 'vitest'
import { actorKey } from './freezeReview'
import { finalBody,parseHolds,parseResult,parseReview,recordedActor,sameId,validReason } from './holdsReview'
import type { Act, EndingReview, HoldsReview, StaleReview } from './holdsReview'
import { at,card,holds,otherTask,proposal,receipt,review,seat,task } from './holdsReview.fixtures'
import { stripCases } from './pythonStripFixtures'
const acts:Act[]=['audience_discharge','notice_resolve','stale_resolve']
function changed<T>(value:T,path:string,replace:unknown):T {
  const copy=structuredClone(value),parts=path.split('.');let node=copy as Record<string,unknown>
  for(const part of parts.slice(0,-1))node=node[part] as Record<string,unknown>
  node[parts.at(-1)!]=replace;return copy
}
describe('exact finite Holds review and receipt wire',()=>{
  for(const act of acts) {
    it(`${act} accepts its exact review and own operation receipt`,()=>{
      const p=proposal(act),r=parseReview(review(p),p)
      expect(parseResult(receipt(r),r)).not.toBeNull();expect(finalBody(r)).toEqual({reason:p.reason,review_commitment:r.commitment})
      expect(Object.isFrozen(r)).toBe(true);expect(Object.isFrozen(r.target)).toBe(true)
    })
    for(const key of ['operator_id','tenant_id','handle','display_name','seat'] as const)it(`${act} refuses changed exact actor ${key}`,()=>{
      const p=proposal(act),r=review(p);r.actor[key]=key.endsWith('_id')?'11111111-0000-0000-0000-000000000001':'different'
      expect(()=>parseReview(r,p)).toThrow()
    })
    for(const [path,value] of [['format','other'],['act','other'],['commitment','A'.repeat(64)],['proposal.reason','Observed reason'],['extra',true]])it(`${act} refuses ${path} mismatch`,()=>{
      const p=proposal(act);expect(()=>parseReview(changed(review(p),String(path),value),p)).toThrow()
    })
    for(const [path,value] of [['format','other'],['act','other'],['reason','Other'],['record.kind','sealed'],['extra',true]])it(`${act} treats unmatched receipt ${path} as unknown`,()=>{
      const r=review(proposal(act));expect(parseResult(changed(receipt(r),String(path),value),r)).toBeNull()
    })
  }
  it('admits signed negative audience indexes and semantic UUID casing without altering configured actor',()=>{
    const p=proposal('audience_discharge');p.targetId=card.toUpperCase();p.cardId=card.toUpperCase();p.actor.tenant_id=p.actor.tenant_id.toUpperCase()
    const r=review(p);if(r.act!=='audience_discharge')throw Error();r.target.audience.card_id=card
    expect(parseReview(r,p)).toEqual(r);expect(actorKey(r.actor)).toBe(actorKey(p.actor));expect(parseHolds(holds,card.toUpperCase())).not.toBeNull()
  })
  it('rejects fractional, unsafe, wrong or in-flight audience discharge targets',()=>{
    const p=proposal('audience_discharge'),r=review(p)
    for(const value of [0,0.5,Number.MAX_SAFE_INTEGER+1])expect(()=>parseReview(changed(r,'target.audience.audience_idx',value),p)).toThrow()
    expect(()=>parseReview(changed(r,'target.in_flight',[{notice_id:task,state:'approved'}]),p)).toThrow()
  })
  it('preserves raw reasons, validates only the finite Python recorded representation',()=>{
    const p=proposal('audience_discharge','\ufeff\u3000Human reason\u3000'),r=review(p)
    if(r.act==='stale_resolve')throw Error();r.proposal.recorded_reason='\ufeff\u3000Human reason'
    expect(parseReview(r,p)).toEqual(r);expect(finalBody(r).reason).toBe(p.reason)
    expect(()=>parseReview(changed(r,'proposal.recorded_reason','Human reason'),p)).toThrow()
  })
  for(const row of stripCases)it(`Python3.12 handle projection U+${row.raw.codePointAt(0)!.toString(16)}`,()=>expect(recordedActor(row.raw)).toBe(row.recorded))
  it('verifies the normalized stored handle only for the two stripping performers',()=>{
    for(const act of acts){const r=review(proposal(act,'Reason',{...seat,handle:'\u0085operator@example.edu\u0085'}));const response=receipt(r)
      if(act==='audience_discharge')Object.assign(response,{discharged_by:'operator@example.edu'});else if(act==='notice_resolve')Object.assign(response,{resolved_by:'operator@example.edu'})
      expect(parseResult(response,r)).not.toBeNull()
      const wrong=act==='stale_resolve'?'operator@example.edu':r.actor.handle
      expect(parseResult(changed(response,act==='audience_discharge'?'discharged_by':'resolved_by',wrong),r)).toBeNull()
    }
  })
  it('allows unavailable notice words and each lawful resulting audience status',()=>{
    const p=proposal('notice_resolve'),r=review(p) as EndingReview
    r.target.words={source:'notice_columns',body:null,refusal:'No rendered content is available.',instruction:null}
    for(const status of ['unserved','served','discharged'] as const){r.target.audience.status=status;r.proposal.audience_status=status==='unserved'?'served':status;expect(parseReview(r,p)).toEqual(r)}
    expect(()=>parseReview(changed(r,'target.words.refusal',null),p)).toThrow()
  })
  it('rejects notice queue, status, identity and returned withdrawal mismatches',()=>{
    const p=proposal('notice_resolve'),r=review(p)
    for(const [path,value] of [['target.queued_rows_to_withdraw',-1],['target.queued_rows_to_withdraw',1.5],['proposal.audience_status','unserved'],['target.notice.notice_id',task],['target.audience.audience_idx',1]])expect(()=>parseReview(changed(r,String(path),value),p)).toThrow()
    for(const [path,value] of [['held_rows_withdrawn',1],['audience.status','unserved'],['notice_id',task],['record.at','2026-02-30T00:00:00Z']])expect(parseResult(changed(receipt(r),String(path),value),r)).toBeNull()
  })
  it('binds exact stale membership, named kind/time and derived remaining hold',()=>{
    const c=structuredClone(holds);c.open_tasks.push({task_id:otherTask,kind:'repeat',opened_at:at});const p=proposal('stale_resolve','Reason',seat,c),r=review(p) as StaleReview
    expect(parseReview(r,p)).toEqual(r)
    for(const [path,value] of [['target.open_tasks',r.target.open_tasks.slice(1)],['target.open_tasks',[...r.target.open_tasks].reverse()],['target.open_tasks',[r.target.open_tasks[0],r.target.open_tasks[0]]],['target.task.kind','other'],['target.task.opened_at','2026-09-14T10:00:00.123457Z'],['proposal.stale_pending',false]])expect(()=>parseReview(changed(r,String(path),value),p)).toThrow()
    const changedCurrent=structuredClone(p);changedCurrent.current!.open_tasks[1].kind='different';expect(()=>parseReview(r,changedCurrent)).toThrow()
  })
  it('compares equivalent timestamp offsets at microsecond precision',()=>{
    const p=proposal('stale_resolve'),r=review(p) as StaleReview
    r.target.task.opened_at='2026-09-14T15:30:00.123456+05:30';r.target.open_tasks[0].opened_at=r.target.task.opened_at
    expect(parseReview(r,p)).toEqual(r)
    r.target.task.opened_at='2026-09-14T15:30:00.123457+05:30';expect(()=>parseReview(r,p)).toThrow()
  })
  it('supports the cardless stale protocol without inventing a campus UI read',()=>{
    const p=proposal('stale_resolve','Reason',seat,null),r=review(p)
    expect(parseReview(r,p)).toEqual(r);expect(parseResult(receipt(r),r)).not.toBeNull()
    expect(()=>parseReview(changed(r,'proposal.stale_pending',false),p)).toThrow()
    expect(()=>parseReview(changed(r,'proposal.recorded_reason','Reason'),p)).toThrow()
  })
  it('retains stale multiline/control allowance and codepoint limits without adding it to other acts',()=>{
    expect(validReason('stale_resolve','Answer\n\u0085here')).toBe(true);expect(validReason('notice_resolve','Answer\nhere')).toBe(false)
    expect(validReason('stale_resolve','😀'.repeat(512))).toBe(true);expect(validReason('stale_resolve','😀'.repeat(513))).toBe(false)
    expect(validReason('audience_discharge','x'.repeat(2000))).toBe(true);expect(validReason('audience_discharge','x'.repeat(2001))).toBe(false)
  })
  it('rejects malformed public read members and duplicate UUIDs before rendering',()=>{
    for(const [path,value] of [['card_id',task],['unserved',[{audience_idx:-1,status:'served'}]],['in_flight',[{notice_id:task,audience_idx:0,state:'notice_resolved'}]],['open_tasks',[holds.open_tasks[0],{...holds.open_tasks[0],task_id:task.toUpperCase()}]],['open_tasks',[{...holds.open_tasks[0],opened_at:'2026-02-30T00:00:00Z'}]],['extra',1]])expect(parseHolds(changed(holds,String(path),value),card)).toBeNull()
    expect(sameId(card,card.toUpperCase())).toBe(true)
  })
  it('the receipt parser does not claim independently authenticated historical review proof',()=>{
    const r:HoldsReview=review(proposal('audience_discharge'))
    const response=receipt(r);Object.assign(response,{record:{kind:'event_staging',staging_id:'11111111-0000-0000-0000-000000000001',at}})
    expect(parseResult(response,r)).not.toBeNull() // Exact trusted server association is a dependency, not a client signature check.
  })
})
describe('untrusted wire enum values are never coerced',()=>{
  for(const value of [['unserved'],0,{value:'unserved'}])it(`rejects audience status JSON ${JSON.stringify(value)}`,()=>{
    const p=proposal('notice_resolve'),r=review(p)
    expect(()=>parseReview(changed(r,'target.audience.status',value),p)).toThrow()
    expect(parseResult(changed(receipt(r),'audience.status',value),r)).toBeNull()
  })
  for(const value of [['notice_active'],0,{value:'notice_active'}])it(`rejects public notice state JSON ${JSON.stringify(value)}`,()=>{
    expect(parseHolds(changed(holds,'in_flight.0.state',value),card)).toBeNull()
  })
})
it('does not invent a repair for a false historical card hold with multiple open tasks',()=>{
  const c=structuredClone(holds);c.open_tasks.push({task_id:otherTask,kind:'repeat',opened_at:at})
  const p=proposal('stale_resolve','Reason',seat,c),r=review(p) as StaleReview
  r.target.stale_pending=false;r.proposal.stale_pending=false
  expect(parseReview(r,p)).toEqual(r)
  expect(parseResult(receipt(r),r)).not.toBeNull()
  expect(()=>parseReview(changed(r,'proposal.stale_pending',true),p)).toThrow()
})
