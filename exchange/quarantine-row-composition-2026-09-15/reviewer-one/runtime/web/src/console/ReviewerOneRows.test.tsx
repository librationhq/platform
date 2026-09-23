import {cleanup,render,screen} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {parseDispatchRows,parseEscalationRows} from './consoleRows'
import {producerShapes} from './reviewerOneProducerShapes'
import {Dispatch} from './Dispatch'
import {Escalations} from './Escalations'
import {ACTOR} from './quarantineFixtures'

afterEach(()=>{cleanup();vi.restoreAllMocks()})

it('accepts all serialized actual Dispatch model rows, preserving nulls, empty refs and six microsecond digits',()=>{
 const before=JSON.stringify(producerShapes.dispatch),got=parseDispatchRows(producerShapes.dispatch)
 expect(got).toEqual(producerShapes.dispatch)
 expect(got?.pages[0].sent_at).toBe('2024-02-29T23:59:59.123456+05:45')
 expect(got?.pages[0].card_id).toBeNull();expect(got?.pages[0].contact_ref).toBe('')
 expect(got?.pages[1].stale_sealed_at).toBe('2024-02-29T23:59:59.123456+05:45')
 expect(got?.pages[0]).not.toBe(producerShapes.dispatch.pages[0])
 expect(JSON.stringify(producerShapes.dispatch)).toBe(before)
})

it('keeps all sixteen actual Escalation nullable context combinations and same-person distinct task identities',()=>{
 const got=parseEscalationRows(producerShapes.escalations)
 expect(got).toEqual(producerShapes.escalations);expect(got?.escalations).toHaveLength(16)
 expect(new Set(got?.escalations.map(t=>t.member_ref)).size).toBe(1)
 expect(got?.escalations[15].notice_harm_correction).toBe(false)
 expect(got?.escalations[15].notice_owner_ref).toBe('')
 expect(got?.escalations[0].notice_harm_correction).toBeNull()
})

it('normalizes every UUID field without conflating page-assignment namespace or altering arbitrary context case',()=>{
 const data={pages:producerShapes.dispatch.pages.map(p=>({...p,page_id:p.page_id.toUpperCase(),subject_id:p.subject_id.toUpperCase(),card_id:p.card_id?.toUpperCase()??null,contact_ref:'Staff-Case'})),assignments:producerShapes.dispatch.assignments.map(a=>({...a,assignment_id:a.assignment_id.toUpperCase(),card_id:a.card_id.toUpperCase(),assignee_ref:'Staff-Case'}))}
 const result=parseDispatchRows(data)!
 expect(result.pages).toHaveLength(2);expect(result.assignments).toHaveLength(1)
 expect(result.pages[0].page_id).toBe(result.assignments[0].assignment_id)
 expect(result.pages.every(p=>p.page_id===p.page_id.toLowerCase()&&p.subject_id===p.subject_id.toLowerCase()&&(p.card_id===null||p.card_id===p.card_id.toLowerCase()))).toBe(true)
 expect(result.assignments[0].card_id).toBe(producerShapes.dispatch.assignments[0].card_id)
 expect(result.pages[0].contact_ref).toBe('Staff-Case');expect(result.assignments[0].assignee_ref).toBe('Staff-Case')
})

it('one malformed row at either end refuses the complete mixed response, including the valid opposite lane',()=>{
 for(const atFront of [true,false]){
  const badAssignment={...producerShapes.dispatch.assignments[0],assignment_id:[producerShapes.dispatch.assignments[0].assignment_id]}
  const assignments=atFront?[badAssignment,...producerShapes.dispatch.assignments]:[...producerShapes.dispatch.assignments,badAssignment]
  expect(parseDispatchRows({...producerShapes.dispatch,assignments})).toBeNull()
  const badTask={...producerShapes.escalations.escalations[0],high_need:'false'}
  const escalations=atFront?[badTask,...producerShapes.escalations.escalations]:[...producerShapes.escalations.escalations,badTask]
  expect(parseEscalationRows({escalations})).toBeNull()
 }
})

it.each(['dispatch','escalations'] as const)('%s whole-response refusal removes every valid row/control and preserves outside focus',async lane=>{
 const body=lane==='dispatch'?{...producerShapes.dispatch,assignments:[...producerShapes.dispatch.assignments,{...producerShapes.dispatch.assignments[0],card_id:{untrusted:'PRIVATE-FICTIONAL-ROW'}}]}:{escalations:[...producerShapes.escalations.escalations,{...producerShapes.escalations.escalations[0],notice_owner_ref:{untrusted:'PRIVATE-FICTIONAL-ROW'}}]}
 const fetch=vi.spyOn(globalThis,'fetch').mockResolvedValue(new Response(JSON.stringify(body)))
 const ui=render(<><input aria-label="Independent outside draft"/>{lane==='dispatch'?<Dispatch seat={ACTOR}/>:<Escalations seat={ACTOR}/>}</>)
 const outside=screen.getByLabelText('Independent outside draft');outside.focus()
 await screen.findByText(/the response could not be verified/)
 expect(document.activeElement).toBe(outside)
 expect(ui.container.textContent).not.toContain('PRIVATE-FICTIONAL-ROW')
 expect(ui.container.textContent).not.toContain('fictional-member')
 expect(ui.container.querySelectorAll('.esc')).toHaveLength(0)
 expect(screen.queryAllByRole('button')).toHaveLength(0)
 expect(fetch).toHaveBeenCalledTimes(1)
})
