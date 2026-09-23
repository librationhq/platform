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


import {ResolveAct} from './Escalations'

it('a settled old attempt after revocation must not refocus admission over a recovery input',async()=>{
 const pending=deferred<Response>();let reads=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method){reads++;return response(lane)}
  if(String(input)===end+'-review')return response(review)
  if(String(input)===end)return pending.promise
  return response({detail:'signed out'},401)
 })
 const ui=render(<><input aria-label="Fictional sign-in recovery"/><Dispatch seat={oldSeat}/></>)
 fireEvent.click(await ui.findByRole('button',{name:'Review page acknowledgment'}))
 fireEvent.click(await ui.findByRole('button',{name:'Acknowledge this page'}))
 fireEvent.change(ui.getByLabelText('The card to assign, by its id'),{target:{value:CARD}})
 fireEvent.change(ui.getByLabelText('The seat that takes it'),{target:{value:'fictional-next'}})
 fireEvent.click(ui.getByRole('button',{name:'Review assignment'}))
 await ui.findByText('the dispatch lane could not be read')
 expect(document.activeElement?.textContent).toContain('no operator is signed in')
 const recovery=ui.getByLabelText('Fictional sign-in recovery') as HTMLInputElement
 fireEvent.change(recovery,{target:{value:'fictional-recovery-draft'}});recovery.focus()
 await act(async()=>pending.resolve(response(receipt)))
 console.log('REVOKED_LATE_FOCUS',JSON.stringify({reads,focused:document.activeElement?.textContent,recoveryConnected:recovery.isConnected,recoveryValue:recovery.value}))
 expect(document.activeElement).toBe(recovery)
 expect(recovery.value).toBe('fictional-recovery-draft');expect(reads).toBe(1)
})

it('A to B to A rejects a stale preparation401 without clearing the fresh draft or focus',async()=>{
 const pending=deferred<Response>();let reads=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method){reads++;return response(lane)}
  return pending.promise
 })
 const ui=render(<Dispatch seat={oldSeat}/>);
 fireEvent.click(await ui.findByRole('button',{name:'Review page acknowledgment'}))
 ui.rerender(<Dispatch seat={otherSeat}/>);await ui.findByLabelText('The card to assign, by its id')
 ui.rerender(<Dispatch seat={oldSeat}/>);const input=await ui.findByLabelText('The card to assign, by its id') as HTMLInputElement
 fireEvent.change(input,{target:{value:CARD}});input.focus()
 await act(async()=>pending.resolve(response({detail:'signed out'},401)))
 expect(document.activeElement).toBe(input);expect(input.value).toBe(CARD);expect(input.isConnected).toBe(true)
 expect(reads).toBe(3);expect(ui.queryByText('the dispatch lane could not be read')).toBeNull()
})

it('input-free pending cancellation restores opener, and a cancelled response cannot replace a newly issued review',async()=>{
 const first=deferred<Response>(),second=deferred<Response>();let reviews=0,finals=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method)return response(lane)
  if(String(input).endsWith('-review'))return ++reviews===1?first.promise:second.promise
  finals++;return response(receipt)
 })
 const ui=render(<Dispatch seat={oldSeat}/>);const opener=await ui.findByRole('button',{name:'Review page acknowledgment'}) as HTMLButtonElement
 opener.focus();fireEvent.click(opener);const cancel=ui.getByRole('button',{name:'Cancel review'});cancel.focus();fireEvent.click(cancel)
 await waitFor(()=>expect(document.activeElement).toBe(opener));expect(opener.disabled).toBe(false)
 fireEvent.click(opener);await act(async()=>first.resolve(response(review)))
 expect(ui.queryByRole('button',{name:'Acknowledge this page'})).toBeNull()
 expect(document.activeElement?.textContent).toBe('Reading the current record for review.')
 await act(async()=>second.resolve(response(review)))
 await waitFor(()=>expect(document.activeElement?.tagName).toBe('H3'))
 expect(finals).toBe(0);expect(reviews).toBe(2)
})

it('the actual Contact adapter with the new shared dependency restores its cleared reason input after cancellation',async()=>{
 const pending=deferred<Response>();const onResolved=vi.fn()
 vi.spyOn(globalThis,'fetch').mockReturnValue(pending.promise)
 const task={task_id:PAGE,notice_id:CARD,member_ref:'fictional-contact-member',reason:'unreached_timeout',high_need:false,opened_at:'2026-09-14T10:00:00Z',notice_owner_ref:'fictional-owner',notice_urgency:'urgent',notice_harm_correction:false,notice_state:'notice_active'}
 const ui=render(<ResolveAct e={task} seat={oldSeat} onResolved={onResolved}/>)
 const input=ui.getByLabelText('How you reached them, in your words') as HTMLInputElement
 fireEvent.change(input,{target:{value:'Fictional private contact account'}})
 fireEvent.click(ui.getByRole('button',{name:'Review contact claim'}))
 const cancel=ui.getByRole('button',{name:'Cancel review'});cancel.focus();fireEvent.click(cancel)
 await waitFor(()=>expect(document.activeElement).toBe(input));expect(input.value).toBe('')
 expect((ui.getByRole('button',{name:'Review contact claim'}) as HTMLButtonElement).disabled).toBe(true)
 await act(async()=>pending.resolve(response({task,actor:oldSeat,reason:'Fictional private contact account',commitment:'a'.repeat(64)})))
 expect(ui.queryByRole('button',{name:'Close this contact task'})).toBeNull();expect(onResolved).not.toHaveBeenCalled()
 expect(document.activeElement).toBe(input)
})
