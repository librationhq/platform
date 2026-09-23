import {act,cleanup,fireEvent,render,within} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Quarantine} from './Quarantine'
import {ACTOR,RAW,qrow,review,response} from './quarantineFixtures'
afterEach(()=>{cleanup();vi.restoreAllMocks()})
it('a definite no-effect refusal does not label the proposed stripped reason as recorded',async()=>{
 const refusal='This review cannot be used for this re-admission. This attempt did not re-admit the report. Review it again before confirming.'
 let finals=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input)=>{
  const url=String(input)
  if(url.endsWith('-review'))return response(review())
  if(url.endsWith('/readmit')){finals++;return response({detail:refusal},409)}
  return response({quarantined:[qrow()]})
 })
 const ui=render(<Quarantine seat={ACTOR}/>),input=await ui.findByRole('textbox')
 fireEvent.change(input,{target:{value:RAW}});fireEvent.click(ui.getByRole('button',{name:'Review re-admission'}))
 fireEvent.click(await ui.findByRole('button',{name:'Re-admit this report'}));await ui.findByText(new RegExp('This attempt did not re-admit'))
 const details=ui.getByText('Reviewed details').closest('details')!,summary=within(details).getByText('Reviewed details')
 act(()=>summary.click());expect(details.open).toBe(true);expect(finals).toBe(1)
 const fields=[...details.querySelectorAll('dt')].map(dt=>({label:dt.textContent,value:dt.nextElementSibling?.textContent}))
 console.log('Definite no-effect409, retained reviewed detail fields:',JSON.stringify(fields))
 expect(fields.find(f=>f.label==='Your reason')?.value).toBe(RAW)
 expect(fields.find(f=>f.label==='Recorded reason')).toBeUndefined()
})
