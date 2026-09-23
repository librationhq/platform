import {describe,expect,it} from 'vitest'
import {parseDispatchRows,parseEscalationRows} from './consoleRows'
const a='ABCDEFAB-0000-4000-8000-000000000001',b='BCDEFABC-0000-4000-8000-000000000002'
const time='2024-02-29T23:59:59.123456+23:59'
const page={page_id:a,subject_kind:'fold_quarantine',subject_id:b,card_id:null,contact_ref:'fictional-oncall',channel:'seam',sent_at:time,ack_deadline:'2026-09-15T00:00:00Z',stale_sealed_at:null}
const assignment={assignment_id:a,card_id:b,assignee_ref:'fictional-seat',assigned_at:time,ack_deadline:'2026-09-15T00:00:00Z'}
const task={task_id:a,member_ref:'fictional-member',notice_id:b,reason:'unreached_timeout',high_need:false,opened_at:time,notice_owner_ref:null,notice_urgency:null,notice_harm_correction:null,notice_state:null}
describe('complete console read shapes',()=>{
  it('normalizes only UUID spelling and leaves original values, order and microseconds intact',()=>{
    const source={pages:[page,{...page,page_id:b,card_id:a}],assignments:[assignment]}
    const original=JSON.stringify(source)
    const parsed=parseDispatchRows(source)!
    expect(parsed.pages.map(p=>p.page_id)).toEqual([a.toLowerCase(),b.toLowerCase()])
    expect(parsed.pages[0]).toEqual({...page,page_id:a.toLowerCase(),subject_id:b.toLowerCase()})
    expect(parsed.pages[1].card_id).toBe(a.toLowerCase())
    expect(parsed.assignments[0]).toEqual({...assignment,assignment_id:a.toLowerCase(),card_id:b.toLowerCase()})
    expect(JSON.stringify(source)).toBe(original)
    expect(parsed.pages[0]).not.toBe(page)
  })
  it('normalizes contact task identity while preserving permitted member and machine evidence text',()=>{
    const machine={...task,member_ref:'fictional:Mixed-CASE',reason:'recorded_machine_reason',notice_owner_ref:'Owner-Caps',notice_urgency:'diagnostic-string',notice_state:'diagnostic-state',notice_harm_correction:true}
    expect(parseEscalationRows({escalations:[machine]})?.escalations[0]).toEqual({...machine,task_id:a.toLowerCase(),notice_id:b.toLowerCase()})
    expect(machine.task_id).toBe(a)
  })
  it('preserves distinct tasks for the same notice and member instead of deduplicating people',()=>{
    const rows=[task,{...task,task_id:b}]
    expect(parseEscalationRows({escalations:rows})?.escalations).toHaveLength(2)
  })
  it('keeps page and assignment identity namespaces separate',()=>{
    expect(parseDispatchRows({pages:[page],assignments:[assignment]})).not.toBeNull()
  })
  it.each(['2023-02-29T12:00:00Z','2024-02-30T12:00:00Z','0000-01-01T00:00:00Z','2026-09-15T24:00:00Z','2026-09-15T01:00:60Z','2026-09-15T12:00:00.1234567Z','2026-09-15T12:00:00+24:00','2026-09-15T12:00:00Z\n'])('refuses impossible or non-contract timestamps %j',date=>{
    expect(parseDispatchRows({pages:[{...page,sent_at:date}],assignments:[]})).toBeNull()
    expect(parseEscalationRows({escalations:[{...task,opened_at:date}]})).toBeNull()
  })
  it.each([a+'\n','{'+a+'}',a.replaceAll('-',''),'z'.repeat(36),null,[],12])('does not coerce malformed identity %j',bad=>{
    expect(parseDispatchRows({pages:[{...page,page_id:bad}],assignments:[]})).toBeNull()
    expect(parseEscalationRows({escalations:[{...task,notice_id:bad}]})).toBeNull()
  })
  it('rejects duplicate semantic identity even when display details differ',()=>{
    expect(parseDispatchRows({pages:[page,{...page,page_id:a.toLowerCase(),contact_ref:'different-seat'}],assignments:[]})).toBeNull()
    expect(parseEscalationRows({escalations:[task,{...task,task_id:a.toLowerCase(),member_ref:'different-fiction'}]})).toBeNull()
  })
  it('accepts only complete empty wrappers, preserving honest valid-empty reads',()=>{
    expect(parseDispatchRows({pages:[],assignments:[]})).toEqual({pages:[],assignments:[]})
    expect(parseEscalationRows({escalations:[]})).toEqual({escalations:[]})
    for(const invalid of [null,[],{},true,{pages:[]},{pages:[],assignments:[],extra:0}])expect(parseDispatchRows(invalid)).toBeNull()
    for(const invalid of [null,[],{},true,{escalations:null},{escalations:[],extra:0}])expect(parseEscalationRows(invalid)).toBeNull()
  })
  it('requires every nullable field without turning missing or wrong-typed context into null',()=>{
    for(const key of ['notice_owner_ref','notice_urgency','notice_harm_correction','notice_state']){
      const missing=Object.fromEntries(Object.entries(task).filter(([k])=>k!==key))
      expect(parseEscalationRows({escalations:[missing]})).toBeNull()
      expect(parseEscalationRows({escalations:[{...task,[key]:{private:'fictional'}}]})).toBeNull()
    }
  })
})
