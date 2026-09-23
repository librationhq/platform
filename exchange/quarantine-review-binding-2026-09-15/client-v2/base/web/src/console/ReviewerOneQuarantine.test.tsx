import {act,cleanup,fireEvent,render,screen,waitFor,within} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Quarantine} from './Quarantine'
import {ACTOR,OTHER,QID,RAW,deferred,qrow,response,result,review} from './quarantineFixtures'
import type {Quarantined,Seat} from './quarantineReview'

const edit='Why this should not have been destroyed, in your words'
type Call={url:string;init?:RequestInit}
function transport(initial=[qrow()]){
 const calls:Call[]=[], state:{rows:Quarantined[];actor:Seat;read?:()=>Promise<Response>;prepare?:(id:string,reason:string)=>Promise<Response>;final?:(id:string,reason:string)=>Promise<Response>}={rows:initial,actor:ACTOR}
 vi.spyOn(globalThis,'fetch').mockImplementation((async(input:RequestInfo|URL,init?:RequestInit)=>{
   const url=String(input); calls.push({url,init})
   if(url.endsWith('/quarantine')) return state.read?state.read():response({quarantined:state.rows})
   const id=url.split('/').at(-2)!,reason=JSON.parse(String(init?.body)).reason
   if(url.endsWith('-review'))return state.prepare?state.prepare(id,reason):response(review(state.rows.find(q=>q.quarantine_id.toLowerCase()===id.toLowerCase())!,reason,state.actor))
   return state.final?state.final(id,reason):response(result(review(qrow(id),reason,state.actor)))
 }) as typeof fetch)
 return {calls,state}
}
const finals=(calls:Call[])=>calls.filter(c=>c.url.endsWith('/readmit'))
const prepares=(calls:Call[])=>calls.filter(c=>c.url.endsWith('-review'))
const tree=(actor:Seat|null=ACTOR,version=1,revoked?:()=>void)=><><input aria-label="Unrelated draft"/><Quarantine seat={actor} sessionVersion={version} onUnauthorized={revoked}/></>
async function mount(rows=[qrow()],revoked?:()=>void){const w=transport(rows),ui=render(tree(ACTOR,1,revoked));await screen.findByRole('button',{name:'Reload quarantine'});return {...w,...ui}}
async function open(id=QID,reason=RAW){const input=document.getElementById(`put-${id}`)!;fireEvent.change(input,{target:{value:reason}});const row=input.closest('.esc') as HTMLElement;fireEvent.click(within(row).getByRole('button',{name:'Review re-admission'}));return await within(row).findByRole('button',{name:'Re-admit this report'})}
async function reloadSettled(){const button=screen.getByRole('button',{name:'Reload quarantine'});fireEvent.click(button);await act(async()=>{});await waitFor(()=>expect(button.getAttribute('aria-busy')).toBeNull())}
afterEach(()=>{cleanup();vi.restoreAllMocks()})

it('a fully settled immediate identical reread cannot preserve an old final or its review',async()=>{
 const w=await mount(),oldFinal=await open()
 await reloadSettled()
 expect(oldFinal.isConnected).toBe(false)
 expect(screen.queryByRole('button',{name:'Re-admit this report'})).toBeNull()
 fireEvent.click(oldFinal);expect(finals(w.calls)).toHaveLength(0)
 fireEvent.click(screen.getByRole('button',{name:'Review re-admission'}))
 await screen.findByRole('button',{name:'Re-admit this report'});expect(prepares(w.calls)).toHaveLength(2)
})

it('sibling completion and settled automatic reread cannot submit the other row old review',async()=>{
 const w=await mount([qrow(),qrow(OTHER)]),oldOther=await open(OTHER),a=await open()
 w.state.final=async()=>{w.state.rows=[qrow(OTHER)];return response(result())}
 fireEvent.click(a);await screen.findByText(/Re-admission recorded\./);await act(async()=>{})
 await waitFor(()=>expect(screen.getByRole('button',{name:'Reload quarantine'}).getAttribute('aria-busy')).toBeNull())
 await waitFor(()=>expect(w.calls.filter(c=>c.url.endsWith('/quarantine'))).toHaveLength(2))
 console.log('EPOCH_BEFORE_CLICK',JSON.stringify({old_connected:oldOther.isConnected,old_disabled:(oldOther as HTMLButtonElement).disabled,read_count:w.calls.filter(c=>c.url.endsWith('/quarantine')).length,prepare_count:prepares(w.calls).length,final_count:finals(w.calls).length}))
 fireEvent.click(oldOther)
 console.log('EPOCH_AFTER_CLICK',JSON.stringify({prepare_count:prepares(w.calls).length,final_count:finals(w.calls).length,final_bodies:finals(w.calls).map(c=>({url:c.url,body:JSON.parse(String(c.init?.body))}))}))
 expect(finals(w.calls)).toHaveLength(1)
})

it('detached definite refusal has one retained owner, and Back focuses reload when target disappeared',async()=>{
 const w=await mount(),pending=deferred<Response>();w.state.final=()=>pending.promise
 const final=await open();final.focus();fireEvent.click(final)
 w.state.rows=[];await reloadSettled();await act(async()=>pending.resolve(response({detail:'This exact attempt was refused.'},409)))
 expect(screen.getAllByRole('status')).toHaveLength(1)
 const back=screen.getByRole('button',{name:'Back to edit'});back.focus();fireEvent.click(back)
 expect(document.activeElement).toBe(screen.getByRole('button',{name:'Reload quarantine'}))
 expect(screen.queryByRole('status')).toBeNull();expect(finals(w.calls)).toHaveLength(1)
})

it('a canceled first prepare resolving last cannot replace the second accepted commitment',async()=>{
 const w=await mount(),first=deferred<Response>();let count=0
 w.state.prepare=async(id,reason)=>++count===1?first.promise:response({...review(qrow(id),reason),commitment:'b'.repeat(64)})
 fireEvent.change(screen.getByLabelText(edit),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:'Review re-admission'}))
 fireEvent.click(await screen.findByRole('button',{name:'Cancel review'}))
 const current=await open(QID,'Second explicit reason')
 await act(async()=>first.resolve(response(review())))
 expect(screen.getByRole('button',{name:'Re-admit this report'})).toBe(current)
 fireEvent.click(current);await screen.findByText(/Re-admission recorded\./)
 expect(JSON.parse(String(finals(w.calls)[0].init?.body))).toEqual({reason:'Second explicit reason',review_commitment:'b'.repeat(64)})
})

it('an operator-id-only change invalidates review even when every displayed identity field stays equal',async()=>{
 const w=await mount(),oldFinal=await open(),other={...ACTOR,operator_id:'aaaaaaaa-0000-4000-8000-000000000009'}
 w.state.actor=other;w.rerender(tree(other));await act(async()=>{})
 await screen.findByLabelText(edit);expect(oldFinal.isConnected).toBe(false)
 expect((screen.getByLabelText(edit) as HTMLInputElement).value).toBe('')
 fireEvent.click(oldFinal);expect(finals(w.calls)).toHaveLength(0)
})

it('old-visit definite 401 never revokes B, and A can freshly review after a checked refusal',async()=>{
 const revoked=vi.fn(),w=await mount(undefined,revoked),pending=deferred<Response>();w.state.final=()=>pending.promise
 fireEvent.click(await open())
 const other={...ACTOR,tenant_id:ACTOR.tenant_id.toUpperCase(),handle:'operator-b',display_name:'Operator B',seat:'Example Campus · Operator B'}
 w.state.rows=[qrow(QID.toUpperCase())];w.state.actor=other;w.rerender(tree(other,2,revoked))
 await screen.findByText(/previous request for this report/)
 const outside=screen.getByLabelText('Unrelated draft');outside.focus()
 await act(async()=>pending.resolve(response({detail:'expired earlier actor'},401)))
 expect(revoked).not.toHaveBeenCalled();expect(document.activeElement).toBe(outside)
 expect(w.container.textContent).not.toContain(ACTOR.display_name);expect(w.container.textContent).not.toContain(RAW.trim())
 w.state.actor=ACTOR;w.rerender(tree(ACTOR,3,revoked));await screen.findByRole('button',{name:'Review re-admission'})
 expect((screen.getByLabelText(edit) as HTMLInputElement).value).toBe('');expect(finals(w.calls)).toHaveLength(1)
})

it('unresolved result decoding keeps both controls absent through a read, then wrong actor remains unknown',async()=>{
 const w=await mount(),body=deferred<unknown>();w.state.final=async()=>({status:200,ok:true,json:()=>body.promise} as Response)
 fireEvent.click(await open());w.state.rows=[];await reloadSettled()
 expect(screen.queryByRole('button',{name:'Back to edit'})).toBeNull();expect(screen.queryByRole('button',{name:'Cancel review'})).toBeNull()
 const outside=screen.getByLabelText('Unrelated draft');outside.focus()
 await act(async()=>body.resolve({...result(),actor:{...ACTOR,operator_id:'aaaaaaaa-0000-4000-8000-000000000008'}}))
 expect(screen.getByRole('status').textContent).toContain('result could not be verified')
 expect(document.activeElement).toBe(outside);expect(screen.queryByText(/Re-admission recorded\./)).toBeNull();expect(finals(w.calls)).toHaveLength(1)
})

it('records the exact prospective final accessible description before any final request',async()=>{
 const w=await mount(),final=await open(),description=document.getElementById(final.getAttribute('aria-describedby')!)
 console.log('COPY_OBSERVATION',JSON.stringify({label:final.getAttribute('aria-label'),description:description?.textContent,final_requests:finals(w.calls).length}))
 expect(description?.textContent).toBe(`re-admitted by ${ACTOR.display_name} (${ACTOR.handle}) · reason required`)
 expect(finals(w.calls)).toHaveLength(0)
})
