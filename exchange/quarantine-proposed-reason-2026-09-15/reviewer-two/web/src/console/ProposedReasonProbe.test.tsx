import {act,cleanup,fireEvent,render,within} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Quarantine} from './Quarantine'
import {ACTOR,RAW,qrow,review,response,result,deferred} from './quarantineFixtures'
afterEach(()=>{cleanup();vi.restoreAllMocks()})

it.each(['unknown','completed'])('keeps exact proposed storage meaning through active, pending and %s review',async kind=>{
 const pending=deferred<Response>(),submitted:RequestInit[]=[]
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  const url=String(input)
  if(url.endsWith('-review'))return response(review())
  if(url.endsWith('/readmit')){submitted.push(init!);return pending.promise}
  return response({quarantined:[qrow()]})
 })
 const ui=render(<Quarantine seat={ACTOR}/>),input=await ui.findByRole('textbox')
 fireEvent.change(input,{target:{value:RAW}});fireEvent.click(ui.getByRole('button',{name:'Review re-admission'}))
 const confirm=await ui.findByRole('button',{name:'Re-admit this report'})
 function inspect(element:HTMLElement){
  const raw=within(element).getByText('Your reason',{selector:'dt'}),proposed=within(element).getByText('Proposed stored reason',{selector:'dt'})
  expect(raw.nextElementSibling?.textContent).toBe(RAW)
  expect(proposed.nextElementSibling?.textContent).toBe(review().proposal.recorded_reason)
  expect(within(element).queryByText('Recorded reason',{selector:'dt'})).toBeNull()
 }
 inspect(ui.container);expect(submitted).toHaveLength(0)
 fireEvent.click(confirm);await ui.findByText(/The re-admission is awaiting a result/)
 const details=ui.getByText('Reviewed details').closest('details')!;expect(details.open).toBe(false)
 const summary=within(details).getByText('Reviewed details');summary.focus();act(()=>summary.click())
 inspect(details);expect(document.activeElement).toBe(summary)
 expect(submitted).toHaveLength(1);expect(JSON.parse(String(submitted[0].body))).toEqual({reason:RAW,review_commitment:review().commitment})
 await act(async()=>pending.resolve(kind==='completed'?response(result()):response({},502)))
 await ui.findByText(kind==='completed'?/Re-admission recorded/:/The re-admission result could not be verified/)
 const retained=ui.getByText('Reviewed details').closest('details')!;inspect(retained)
 expect(submitted).toHaveLength(1)
})

it('does not introduce a redundant proposed-storage field when no stripping changes the raw reason',async()=>{
 const raw='Corrected fictional classification.'
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input)=>String(input).endsWith('-review')?response(review(qrow(),raw)):response({quarantined:[qrow()]}))
 const ui=render(<Quarantine seat={ACTOR}/>),input=await ui.findByRole('textbox')
 fireEvent.change(input,{target:{value:raw}});fireEvent.click(ui.getByRole('button',{name:'Review re-admission'}))
 await ui.findByRole('button',{name:'Re-admit this report'})
 expect(ui.getByText('Your reason',{selector:'dt'}).nextElementSibling?.textContent).toBe(raw)
 expect(ui.queryByText('Proposed stored reason',{selector:'dt'})).toBeNull()
})
