import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Holds} from './Holds'
import {card,holds,seat,proposal,review,receipt} from './holdsReview.fixtures'
import {labels,UNKNOWN} from './holdsReview'
import type {HoldsReview} from './holdsReview'
afterEach(()=>{cleanup();vi.restoreAllMocks()})
it.each(['unknown','completed'] as const)('%s retained result distinguishes earlier reviewed state and proposed effect from current state',async kind=>{
 let reads=0,finals=0,prepared:HoldsReview|null=null;const latest=structuredClone(holds)
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method){reads++;return new Response(JSON.stringify(latest),{status:200})}
  if(String(input).endsWith('-review')){prepared=review(proposal('audience_discharge',JSON.parse(String(init.body)).reason,seat,latest));return new Response(JSON.stringify(prepared),{status:200})}
  finals++;latest.unserved=[]
  return new Response(JSON.stringify(kind==='unknown'?{detail:'Bad upstream response'}:receipt(prepared!)),{status:kind==='unknown'?502:200})
 })
 render(<Holds cardId={card} seat={seat}/>);const field=await screen.findByLabelText(labels.audience_discharge[2]);fireEvent.change(field,{target:{value:'Fictional retained reason'}});fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}));const final=await screen.findByRole('button',{name:labels.audience_discharge[1]});final.focus();fireEvent.click(final)
 const message=kind==='unknown'?UNKNOWN:'The obligation discharge was recorded.';const record=(await screen.findByText(message)).closest('[role=status]')!
 if(kind==='unknown')fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));await waitFor(()=>expect(reads).toBe(2));await act(async()=>{})
 const labelsAndValues=Array.from(record.querySelectorAll('dl')).map(dl=>({label:dl.querySelector('dt')?.textContent,value:dl.querySelector('dd')?.textContent}))
 expect(labelsAndValues).toContainEqual({label:'Current obligation status',value:'unserved'});expect(labelsAndValues).toContainEqual({label:'Resulting obligation status',value:'discharged'});expect(finals).toBe(1)
 // A retained former review must be visibly located in time. This does not
 // prescribe exact product copy: either a snapshot heading or scoped field
 // labels can establish that these are reviewed/proposed, not current/actual.
 const context=Array.from(record.querySelectorAll('h1,h2,h3,h4,h5,h6,dt')).map(n=>n.textContent).join(' ')
 expect(context).toMatch(/reviewed|review snapshot|at review|proposed/i)
})
