import {act,cleanup,fireEvent,render,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Dispatch} from './Dispatch'
import type {Seat} from './Dispatch'
const PAGE='cccccccc-0000-4000-8000-000000000007', CARD='dddddddd-0000-4000-8000-000000000008'
const oldSeat:Seat={operator_id:'aaaaaaaa-0000-4000-8000-000000000009',tenant_id:'bbbbbbbb-0000-4000-8000-000000000010',handle:'fictional-keeper',display_name:'Fictional Keeper',seat:'Example Campus · Fictional Keeper'}
const otherSeat:Seat={...oldSeat,operator_id:'aaaaaaaa-0000-4000-8000-000000000011',handle:'fictional-relief',display_name:'Fictional Relief',seat:'Example Campus · Fictional Relief'}
const p={page_id:PAGE,card_id:CARD,subject_kind:'escalation_task',subject_id:'eeeeeeee-0000-4000-8000-000000000012',contact_ref:'fictional-private-contact',channel:'seam',sent_at:'2026-09-14T10:00:00Z',ack_deadline:'2026-09-14T10:30:00Z',stale_sealed_at:null}
const lane={pages:[p],assignments:[]}
const review={act:'page_ack',actor:oldSeat,proposal:{},commitment:'a'.repeat(64),target:{page:{...p,acked_at:null,acked_by:null},card:null,assignment:null,assignee:null,resolve_after:null}}
const receipt={page_id:PAGE,acknowledged_by:oldSeat.handle}
const response=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status,headers:{'Content-Type':'application/json'}})
function deferred<T>(){let resolve!:(v:T)=>void;const promise=new Promise<T>(r=>{resolve=r});return {promise,resolve}}
const end=`/api/console/pages/${PAGE}/acknowledge`
afterEach(()=>{cleanup();vi.restoreAllMocks()})

it.each(['prepare','confirm'] as const)('a current-identity 401 from %s redacts retained private lane/review context',async stage=>{
 let reads=0
 const fetch=vi.spyOn(globalThis,'fetch').mockImplementation(async (input,init)=>{
  if(!init?.method){reads++;return response(lane)}
  if(String(input)===end+'-review')return stage==='prepare'?response({detail:'signed out'},401):response(review)
  return response({detail:'signed out'},401)
 })
 const ui=render(<Dispatch seat={oldSeat}/>);
 fireEvent.click(await ui.findByRole('button',{name:'Review page acknowledgment'}))
 if(stage==='confirm')fireEvent.click(await ui.findByRole('button',{name:'Acknowledge this page'}))
 await waitFor(()=>expect(ui.container.textContent).toContain('no operator is signed in'))
 console.log('401_BOUNDARY',stage,JSON.stringify({reads,text:ui.container.textContent,focused:document.activeElement?.textContent}))
 expect(ui.container.textContent).not.toContain(p.contact_ref)
 expect(ui.container.textContent).not.toContain(oldSeat.display_name)
 expect(ui.queryByRole('button',{name:'Review assignment'})).toBeNull()
 expect(fetch.mock.calls.filter(([,i])=>i?.method==='POST'&&!String(i).endsWith('-review')).length).toBeLessThanOrEqual(2)
})

it('late completed action under another operator cannot erase their current draft or focus',async()=>{
 const pending=deferred<Response>(),reread=deferred<Response>();let reads=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method)return ++reads<=2?response(lane):reread.promise
  if(String(input).endsWith('-review'))return response(review)
  return pending.promise
 })
 const ui=render(<Dispatch seat={oldSeat}/>);
 fireEvent.click(await ui.findByRole('button',{name:'Review page acknowledgment'}))
 fireEvent.click(await ui.findByRole('button',{name:'Acknowledge this page'}))
 ui.rerender(<Dispatch seat={otherSeat}/>);
 const input=await ui.findByLabelText('The card to assign, by its id') as HTMLInputElement
 fireEvent.change(input,{target:{value:CARD}});input.focus()
 expect(document.activeElement).toBe(input)
 await act(async()=>pending.resolve(response(receipt)))
 console.log('LATE_OTHER_IDENTITY',JSON.stringify({reads,inputConnected:input.isConnected,focused:document.activeElement?.tagName,text:ui.container.textContent}))
 expect(input.isConnected).toBe(true)
 expect(document.activeElement).toBe(input)
 expect(input.value).toBe(CARD)
})

it('same UUID with changed handle/seat must not publish or focus previous identity callback',async()=>{
 const pending=deferred<Response>();let reads=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method){reads++;return response(lane)}
  if(String(input).endsWith('-review'))return response(review)
  return pending.promise
 })
 const ui=render(<Dispatch seat={oldSeat}/>);
 fireEvent.click(await ui.findByRole('button',{name:'Review page acknowledgment'}))
 fireEvent.click(await ui.findByRole('button',{name:'Acknowledge this page'}))
 ui.rerender(<Dispatch seat={{...otherSeat,operator_id:oldSeat.operator_id}}/>);
 const input=await ui.findByLabelText('The card to assign, by its id') as HTMLInputElement;input.focus()
 await act(async()=>pending.resolve(response(receipt)))
 console.log('SAME_UUID_CHANGED_IDENTITY',JSON.stringify({reads,text:ui.container.textContent,focused:document.activeElement?.textContent}))
 expect(ui.container.textContent).not.toContain(oldSeat.display_name)
 expect(document.activeElement).toBe(input)
})
