import {act,cleanup,fireEvent,render,waitFor,within} from '@testing-library/react'
import {useRef} from 'react'
import {afterEach,expect,it,vi} from 'vitest'
import {ReviewConfirm} from './ReviewConfirm'
import {Dispatch} from './Dispatch'
import type {Seat} from './Dispatch'
const actor:Seat={operator_id:'aaaaaaaa-0000-4000-8000-000000000071',tenant_id:'bbbbbbbb-0000-4000-8000-000000000072',handle:'fictional-controller',display_name:'Fictional Controller',seat:'Example Campus · Fictional Controller'}
const pages=[1,2].map(n=>({page_id:`cccccccc-0000-4000-8000-00000000008${n}`,subject_kind:'escalation_task',subject_id:`dddddddd-0000-4000-8000-00000000009${n}`,card_id:null,contact_ref:`fictional-contact-${n}`,channel:'seam',sent_at:'2026-09-14T10:00:00Z',ack_deadline:'2026-09-14T10:30:00Z',stale_sealed_at:null}))
const response=(b:unknown,status=200)=>new Response(JSON.stringify(b),{status,headers:{'Content-Type':'application/json'}})
function deferred<T>(){let resolve!:(v:T)=>void;const promise=new Promise<T>(r=>{resolve=r});return{promise,resolve}}
afterEach(()=>{cleanup();vi.restoreAllMocks()})

it.each([['Back to edit','hidden'],['Cancel review','hidden'],['Back to edit','inert'],['Cancel review','inert']])('%s with a %s edit ancestor focuses only the retained unknown status',async(control,mode)=>{
 const confirm=vi.fn(async()=>({kind:'uncertain' as const,message:'Fictional outcome remains unknown.'}))
 function Example(){
  const input=useRef<HTMLInputElement>(null)
  return <ReviewConfirm proposal="fictional" revision="one" ready={true} openLabel="Review fictional act" confirmLabel="Confirm fictional act"
   editing={<div hidden={mode==='hidden'} ref={node=>{if(node&&mode==='inert')node.setAttribute('inert','')}}><input aria-label="Unavailable fictional edit" ref={input}/></div>}
   editFocusRef={input} prepareReview={async x=>x} renderReview={x=><p>{x}</p>}
   onConfirm={confirm} onCancel={()=>{}} changedMessage="Changed." uncertainMessage="Unknown."
   preparingMessage="Preparing." pendingMessage="Waiting."/>
 }
 const ui=render(<Example/>);fireEvent.click(ui.getByRole('button',{name:'Review fictional act'}))
 fireEvent.click(await ui.findByRole('button',{name:'Confirm fictional act'}));await ui.findByText('Fictional outcome remains unknown.')
 const leave=ui.getByRole('button',{name:control});leave.focus();fireEvent.click(leave)
 const statuses=ui.getAllByRole('status');expect(statuses).toHaveLength(1);expect(document.activeElement).toBe(statuses[0])
 expect(statuses[0].isConnected).toBe(true);expect(statuses[0].getAttribute('tabindex')).toBe('-1')
 const opener=ui.getByRole('button',{name:'Review fictional act'}) as HTMLButtonElement;expect(opener.disabled).toBe(true)
 fireEvent.click(opener);expect(confirm).toHaveBeenCalledTimes(1)
})

it('two same-actor page intents retain exactly one status apiece through unknown dismissal, promotion, empty reread and a new identity',async()=>{
 const first=deferred<Response>(),second=deferred<Response>(),reread=deferred<Response>();let reads=0,finals=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method){reads++;return reads===2?reread.promise:response({pages,assignments:[]})}
  const p=pages.find(p=>String(input).includes(p.page_id))!
  if(String(input).endsWith('-review'))return response({act:'page_ack',actor,proposal:{},commitment:'a'.repeat(64),target:{page:{...p,acked_at:null,acked_by:null},card:null,assignment:null,assignee:null,resolve_after:null}})
  finals++;return p===pages[0]?first.promise:second.promise
 })
 const surface=(seat:Seat)=><main><input aria-label="Independent fictional note"/><Dispatch seat={seat}/></main>
 const ui=render(surface(actor));await ui.findByText(pages[0].contact_ref)
 const row=(n:number)=>within(ui.getByText(pages[n].subject_id).closest('.esc') as HTMLElement)
 for(const n of [0,1]){fireEvent.click(row(n).getByRole('button',{name:'Review page acknowledgment'}));fireEvent.click(await row(n).findByRole('button',{name:'Acknowledge this page'}))}
 const statuses=ui.getAllByRole('status');expect(statuses).toHaveLength(2)
 for(const p of pages){const match=statuses.filter(s=>s.textContent?.includes(p.page_id));expect(match).toHaveLength(1);expect(match[0].textContent).toContain(actor.seat)}
 await act(async()=>first.resolve(response({})))
 await waitFor(()=>expect(row(0).getByRole('status').textContent).toContain('could not be verified'))
 fireEvent.click(row(0).getByRole('button',{name:'Back to edit'}))
 expect(document.activeElement).toBe(row(0).getByRole('status'));expect(row(0).getAllByRole('status')).toHaveLength(1)
 expect((row(0).getByRole('button',{name:'Review page acknowledgment'}) as HTMLButtonElement).disabled).toBe(true)
 await act(async()=>second.resolve(response({page_id:pages[1].page_id,acknowledged_by:actor.handle})))
 await waitFor(()=>expect(reads).toBe(2))
 expect(ui.queryByText(pages[0].contact_ref)).toBeNull()
 const promoted=ui.getAllByRole('status').filter(s=>s.textContent?.includes('could not be verified'))
 expect(promoted).toHaveLength(1);expect(promoted[0].textContent).toContain(pages[0].page_id);expect(promoted[0].textContent).toContain(actor.handle)
 expect(document.activeElement?.textContent).toContain(`Page ${pages[1].page_id} acknowledged by`)
 const note=ui.getByLabelText('Independent fictional note') as HTMLInputElement;fireEvent.change(note,{target:{value:'Keep this fictional draft'}});note.focus()
 await act(async()=>reread.resolve(response({pages:[],assignments:[]})))
 expect(document.activeElement).toBe(note);expect(note.value).toBe('Keep this fictional draft')
 expect(ui.getAllByRole('status').filter(s=>s.textContent?.includes('could not be verified'))).toHaveLength(1)
 expect(ui.queryByText(/Nothing waits/)).toBeNull();expect(finals).toBe(2)
 ui.rerender(surface({...actor,operator_id:'aaaaaaaa-0000-4000-8000-000000000079',handle:'fictional-relief',display_name:'Fictional Relief',seat:'Example Campus · Fictional Relief'}))
 await ui.findByText(pages[0].contact_ref)
 expect(ui.container.textContent).not.toContain(actor.display_name);expect(ui.queryByText(/could not be verified/)).toBeNull()
 expect((row(0).getByRole('button',{name:'Review page acknowledgment'}) as HTMLButtonElement).disabled).toBe(true)
 expect(row(0).getByText('This action has an earlier attempt in this view. It cannot be repeated here.')).toBeTruthy()
 expect(document.activeElement).toBe(note);expect(finals).toBe(2)
})
