import {act,cleanup,fireEvent,render,screen,within} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Quarantine} from './Quarantine'
import {ACTOR,RAW,deferred,qrow,response,result,review} from './quarantineFixtures'

afterEach(()=>{cleanup();vi.restoreAllMocks()})
it.each(['pending','uncertain','completed'])('v3 proposed reason remains a preparation fact through %s outcome',async kind=>{
 const wait=deferred<Response>(),calls:{url:string;body:unknown}[]=[],prepared=review()
 vi.spyOn(globalThis,'fetch').mockImplementation((async(input:RequestInfo|URL,init?:RequestInit)=>{
  const url=String(input);calls.push({url,body:init?.body?JSON.parse(String(init.body)):null})
  if(url.endsWith('/quarantine'))return response({quarantined:[qrow()]})
  if(url.endsWith('-review'))return response(prepared)
  if(kind==='pending')return wait.promise
  return kind==='completed'?response(result()):response({detail:{unqualified:'shape'}},502)
 }) as typeof fetch)
 render(<Quarantine seat={ACTOR} sessionVersion={1}/>)
 const input=await screen.findByLabelText('Why this should not have been destroyed, in your words')
 fireEvent.change(input,{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:'Review re-admission'}))
 const final=await screen.findByRole('button',{name:'Re-admit this report'})
 const label=screen.getByText('Proposed stored reason',{selector:'dt'})
 expect(label.nextElementSibling?.textContent).toBe(prepared.proposal.recorded_reason)
 expect(screen.getByText('Your reason',{selector:'dt'}).nextElementSibling?.textContent).toBe(RAW)
 expect(screen.queryByText('Recorded reason',{selector:'dt'})).toBeNull()
 expect(calls.filter(c=>c.url.endsWith('/readmit'))).toHaveLength(0)
 fireEvent.click(final)
 const text=kind==='pending'?'The re-admission is awaiting a result.':kind==='uncertain'?'The re-admission result could not be verified. This attempt will not be repeated here.':'Re-admission recorded.'
 await screen.findByText(new RegExp(text.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')))
 const details=screen.getByText('Reviewed details').closest('details')!;act(()=>within(details).getByText('Reviewed details').click())
 expect(within(details).getByText('Proposed stored reason',{selector:'dt'}).nextElementSibling?.textContent).toBe(prepared.proposal.recorded_reason)
 expect(within(details).queryByText('Recorded reason',{selector:'dt'})).toBeNull()
 const submitted=calls.filter(c=>c.url.endsWith('/readmit'));expect(submitted).toHaveLength(1)
 expect(submitted[0].body).toEqual({reason:RAW,review_commitment:prepared.commitment})
 expect(screen.getAllByRole('status')).toHaveLength(1)
 if(kind==='pending')await act(async()=>wait.resolve(response({},502)))
})
