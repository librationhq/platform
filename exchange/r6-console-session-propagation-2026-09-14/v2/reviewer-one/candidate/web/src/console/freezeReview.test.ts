import {describe,expect,it} from 'vitest'
import {actorKey,parsePosture,parseReview,parseResult,recordedTime,sameTime,validReason,validSeat} from './freezeReview'
import {ACTOR,posture,proposal,review,result,RAW,TIME} from './freezeFixtures'
describe('strict current send posture',()=>{
 it.each([[false,false,null],[false,true,'episode'],[false,true,'campus_record'],[true,false,'episode'],[true,true,'unavailable']] as const)('admits coherent global=%s campus=%s source=%s',(g,c,s)=>expect(parsePosture(posture(g,c,s))).toEqual(posture(g,c,s)))
 it.each([
  ['null',()=>null],['array',()=>[]],['hidden field',()=>({...posture(),authority:true})],
  ['missing field',()=>{const p:any=posture();delete p.scope;return p}],['string false',()=>({...posture(),frozen_globally:'false'})],
  ['contradictory fence',()=>({...posture(),frozen_globally:true})],['open attribution',()=>({...posture(),reason:'old'})],
  ['global precedence',()=>({...posture(true,true,'episode'),scope:'tenant'})],['global campus record',()=>posture(true,true,'campus_record')],
  ['campus unavailable',()=>posture(false,true,'unavailable')],['unavailable actor',()=>({...posture(true),thrown_by:'invented'})],
  ['impossible beat',()=>({...posture(),last_beat_at:'2026-02-30T00:00:00Z'})],
  ['impossible record time',()=>({...posture(false,true),at:'2025-02-29T00:00:00Z'})],
 ])('rejects %s',(_name,make)=>expect(parsePosture(make())).toBeNull())
 it('accepts a long existing record reason without inventing the API proposal limit',()=>expect(parsePosture({...posture(false,true),reason:'a'.repeat(600)})).not.toBeNull())
})
describe('exact untimed proposal and result',()=>{
 it.each([[false,false],[false,true],[true,false],[true,true]] as const)('validates both acts and controlling scopes (%s,%s)',(g,c)=>{
  const p=proposal(posture(g,c));const r=parseReview(review(p),p);expect(parseResult(result(r),r)).not.toBeNull()
  expect(r.proposal.reason).toBe(RAW);expect(Object.isFrozen(r.actor)).toBe(true);expect(Object.isFrozen(r.current)).toBe(true)
 })
 it('accepts uppercase target/operator spelling and preserves it',()=>{const r=parseReview(review(),proposal());expect(r.target.tenant_id).toBe(ACTOR.tenant_id);expect(r.actor.operator_id).toBe(ACTOR.operator_id)})
 it.each(['operator_id','handle','display_name','tenant_id','seat'] as const)('rejects a changed %s',field=>{const r=review();r.actor[field]+='changed';expect(()=>parseReview(r,proposal())).toThrow()})
 it.each([
  ['target', (r:any)=>r.target.tenant_id='00000000-0000-4000-8000-0000000000DD'],['campus name',(r:any)=>r.target.campus_name='Other campus'],
  ['reason trim',(r:any)=>r.proposal.reason=RAW.trim()],['hidden actor',(r:any)=>r.actor.authority=true],['hidden current',(r:any)=>r.current.stamp='secret'],
  ['wrong proposal',(r:any)=>r.proposal.sends_open=true],['current contradiction',(r:any)=>r.current.sends_open=false],['wrong act',(r:any)=>r.act='lift'],
  ['empty commitment',(r:any)=>r.commitment=''],['trailing commitment newline',(r:any)=>r.commitment+='\n'],['array act',(r:any)=>r.act=['freeze']],['unexpected campus record',(r:any)=>r.current.campus_stop={actor_ref:'x',reason:'x',at:TIME}],
 ])('rejects review %s',(_label,mutate)=>{const r=review();mutate(r);expect(()=>parseReview(r,proposal())).toThrow()})
 it('accepts separator-bearing campus and operator names without splitting them',()=>{const actor={...ACTOR,display_name:'Fiction · Operator',seat:'Example · Campus · Fiction · Operator'};const p=proposal(posture(),actor);const r=review(p);r.target.campus_name='Example · Campus';expect(parseReview(r,p).target.campus_name).toBe('Example · Campus')})
 it('keeps current campus row timestamp distinct from actual episode time',()=>{const p=proposal(posture(false,true));const r=review(p);r.current.campus_stop!.at='2001-01-01T00:00:00Z';expect(parseReview(r,p).current.campus_stop?.at).toContain('2001')})
 it.each([
  ['null',()=>null],['bare posture',()=>posture()],['empty envelope',()=>({})],
  ...['episode_id','scope','tenant_id','action','actor_ref','reason','at'].map(k=>[k,()=>{const out:any=result();out.episode[k]=k==='at'?'2026-02-30T00:00:00Z':'incorrect';return out}] as const),
  ['wrong controlling attribution',()=>{const out=result();out.posture.thrown_by='other';return out}],
  ['contradictory final fence',()=>{const out=result();out.posture.sends_open=true;return out}],
  ['extra result',()=>({...result(),sent:true})],['extra episode',()=>({...result(),episode:{...result().episode,commitment:'hidden'}})],
 ] as [string,()=>unknown][])('rejects result %s',(_label,make)=>expect(parseResult(make(),review())).toBeNull())
 it('accepts an actual campus lift episode while another person controls the global stop',()=>{const r=review(proposal(posture(true,true)));const out=parseResult(result(r),r)!;expect(out.episode.actor_ref).toBe(ACTOR.handle);expect(out.posture.thrown_by).toBe('global-operator');expect(out.posture.sends_open).toBe(false)})
 it('does not require timestamps to be newer than previous stops or current time',()=>{const r=review();const out=result(r);out.episode.at='2001-01-01T00:00:00Z';out.posture.at=out.episode.at;expect(parseResult(out,r)).not.toBeNull()})
})
describe('source values',()=>{
 it.each(['2026-02-30T00:00:00Z','2025-02-29T00:00:00Z','2026-01-01T24:00:00Z','2026-01-01T00:00:60Z','2026-01-01T00:00:00+24:00','2026-01-01T00:00:00','2026-01-01T00:00:00Z\n'])('rejects impossible timestamp %s',v=>expect(recordedTime(v)).toBe(false))
 it('rejects a trailing-newline UUID despite the regex end-anchor convention',()=>expect(validSeat({...ACTOR,operator_id:ACTOR.operator_id+'\n'})).toBe(false))
 it('compares equivalent UTC spellings at microsecond precision',()=>{expect(sameTime(TIME,TIME.replace('+00:00','Z'))).toBe(true);expect(sameTime(TIME,TIME.replace('123456','123457'))).toBe(false);expect(sameTime(TIME,TIME.replace('12:00:00','17:30:00').replace('+00:00','+05:30'))).toBe(true)})
 it.each(['','\u200b','\nreason','reason\u202e','a'.repeat(513)])('rejects an invalid raw reason (%s)',v=>expect(validReason(v)).toBe(false))
 it('counts Python codepoints, preserving astral and edge spaces',()=>{expect(validReason('😀'.repeat(512))).toBe(true);expect(validReason(RAW)).toBe(true)})
 it('requires exact complete identity and distinguishes every value',()=>{expect(validSeat(ACTOR)).toBe(true);expect(validSeat({...ACTOR,extra:1})).toBe(false);expect(actorKey({...ACTOR,seat:'different'})).not.toBe(actorKey(ACTOR))})
})
