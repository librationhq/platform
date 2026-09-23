import {act,cleanup,fireEvent,render,waitFor,within} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Escalations} from './Escalations'
import type {Escalation,Seat} from './Escalations'
const A:Seat={operator_id:'aaaaaaaa-0000-4000-8000-000000000031',tenant_id:'bbbbbbbb-0000-4000-8000-000000000032',handle:'fictional-keeper',display_name:'Fictional Keeper',seat:'Example Campus · Fictional Keeper'}
const B:Seat={...A,operator_id:'aaaaaaaa-0000-4000-8000-000000000033',handle:'fictional-relief',display_name:'Fictional Relief',seat:'Example Campus · Fictional Relief'}
const tasks:Escalation[]=[1,2].map(n=>({task_id:`cccccccc-0000-4000-8000-00000000004${n}`,notice_id:`dddddddd-0000-4000-8000-00000000005${n}`,member_ref:`fictional-private-member-${n}`,reason:'unreached_timeout',high_need:false,opened_at:'2026-09-14T08:00:00Z',notice_owner_ref:'fictional-owner',notice_urgency:'urgent',notice_harm_correction:false,notice_state:'notice_active'}))
const json=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status,headers:{'Content-Type':'application/json'}})
const success=(n:number)=>({...Object.fromEntries(['task_id','notice_id','member_ref','reason','high_need'].map(k=>[k,tasks[n-1][k as keyof Escalation]])),resolved_by:A.handle,resolved_at:'2026-09-14T10:00:00.123456+05:30'})
const admission=/the last inch could not be read from this seat/
const unknown=/The close request’s outcome is unknown/
function deferred<T>(){let resolve!:(v:T)=>void,reject!:(v:unknown)=>void;const promise=new Promise<T>((yes,no)=>{resolve=yes;reject=no});return{promise,resolve,reject}}
afterEach(()=>{cleanup();vi.restoreAllMocks()})
async function fixture(){
 const waiting=deferred<Response>();let reads=0,who=A,secondClosed=false,emptyAfterClose=false,deny:'review'|'final'|null=null
 const fetch=vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method){reads++;return json({escalations:secondClosed&&emptyAfterClose?[]:tasks})}
  const url=String(input),t=tasks.find(x=>url.includes(x.task_id))!
  if(deny===(url.endsWith('-review')?'review':'final'))return new Response(new ReadableStream({start(){}}),{status:401})
  if(url.endsWith('-review'))return json({task:t,actor:who,reason:JSON.parse(String(init.body)).reason,commitment:'a'.repeat(64)})
  if(t===tasks[0])return waiting.promise
  secondClosed=true;return json(success(2))
 })
 const ui=render(<Escalations seat={A}/>);await ui.findByText(tasks[0].member_ref,{selector:'.escwho'})
 function row(n:number){return within(ui.getByText(tasks[n-1].member_ref,{selector:'.escwho'}).closest('.esc') as HTMLElement)}
 async function review(n:number){const r=row(n);fireEvent.change(r.getByLabelText('How you reached them, in your words'),{target:{value:`Fictional private account ${n}`}});fireEvent.click(r.getByRole('button',{name:'Review contact claim'}));return r.findByRole('button',{name:'Close this contact task'})}
 async function submit(n:number){fireEvent.click(await review(n))}
 async function identity(next:Seat){who=next;ui.rerender(<Escalations seat={next}/>);await ui.findByText(tasks[1].member_ref,{selector:'.escwho'})}
 return{ui,fetch,row,review,submit,waiting,identity,reads:()=>reads,deny:(d:'review'|'final')=>{deny=d},empty:()=>{emptyAfterClose=true},firstPosts:()=>fetch.mock.calls.filter(([u,i])=>i?.method==='POST'&&String(u)===`/api/console/escalations/${tasks[0].task_id}/resolve`).length}
}

it.each(['review','final'] as const)('current %s 401 redacts before a never-arriving response body, and old success cannot restore access',async stage=>{
 const f=await fixture();await f.submit(1);await f.ui.findByText('The close request is in progress.')
 if(stage==='final'){const final=await f.review(2);f.deny(stage);fireEvent.click(final)}
 else{f.deny(stage);const r=f.row(2);fireEvent.change(r.getByLabelText('How you reached them, in your words'),{target:{value:'Other private account'}});fireEvent.click(r.getByRole('button',{name:'Review contact claim'}))}
 const status=(await f.ui.findByText(admission)).closest('p')
 expect(f.ui.container.textContent).not.toContain('fictional-private-member')
 expect(f.ui.container.textContent).not.toContain('Fictional private account')
 expect(f.ui.container.textContent).not.toContain('Fictional Keeper')
 expect(f.ui.queryAllByRole('button')).toHaveLength(0)
 expect(document.activeElement).toBe(status)
 await act(async()=>f.waiting.resolve(json(success(1))))
 expect(f.reads()).toBe(1);expect(f.ui.container.textContent).not.toContain('fictional-private-member')
 expect(document.activeElement).toBe(status)
})

it.each(['success','401'] as const)('A to B to A does not give old %s callback authority over the fresh draft or focus',async outcome=>{
 const f=await fixture();await f.submit(1);await f.identity(B);await f.identity(A)
 const input=f.row(2).getByLabelText('How you reached them, in your words') as HTMLInputElement
 fireEvent.change(input,{target:{value:'New visit private draft'}});input.focus()
 await act(async()=>f.waiting.resolve(outcome==='success'?json(success(1)):json({},401)))
 expect(f.reads()).toBe(3)
 expect(input.isConnected).toBe(true);expect(input.value).toBe('New visit private draft');expect(document.activeElement).toBe(input)
 expect(f.ui.queryByText(admission)).toBeNull();expect(f.firstPosts()).toBe(1)
 expect(f.ui.container.querySelector('.escactstatus')).toBeNull()
})

it('all identity fields are display boundaries even with unchanged UUIDs; a late result preserves the new draft',async()=>{
 const f=await fixture();await f.submit(1);await f.identity({...B,operator_id:A.operator_id})
 const input=f.row(2).getByLabelText('How you reached them, in your words') as HTMLInputElement
 fireEvent.change(input,{target:{value:'Renamed-seat draft'}});input.focus()
 await act(async()=>f.waiting.resolve(json(success(1))))
 expect(f.reads()).toBe(2);expect(input.isConnected).toBe(true);expect(document.activeElement).toBe(input);expect(input.value).toBe('Renamed-seat draft')
 expect(f.ui.container.textContent).not.toContain('Fictional Keeper')
 expect(f.row(1).queryByRole('button',{name:'Review contact claim'})).toBeNull()
 expect(f.row(1).getByText('A previous request in this campus session still needs its recorded outcome checked.')).toBeTruthy()
})

it('an absent queue row never upgrades a malformed late receipt, and another operator receives only the neutral latch',async()=>{
 const f=await fixture();f.empty();await f.submit(1);await f.submit(2)
 await waitFor(()=>expect(f.ui.queryByText(tasks[0].member_ref,{selector:'.escwho'})).toBeNull())
 await act(async()=>f.waiting.resolve(json({...success(1),resolved_by:'fictional-wrong-signer'})))
 expect(f.ui.getByText(unknown)).toBeTruthy();expect(f.ui.queryByText(/No one is unreached/)).toBeNull();expect(f.firstPosts()).toBe(1)
 // Current visit redaction is checked before any new read can qualify the
 // other actor's context; an empty qualified lane still retains neutral limit.
 f.ui.rerender(<Escalations seat={B}/>);
 await f.ui.findByText('A previous request in this campus session still needs its recorded outcome checked.')
 expect(f.ui.container.textContent).not.toContain(tasks[0].member_ref)
 expect(f.ui.container.textContent).not.toContain('Fictional Keeper')
 expect(f.ui.queryByText(/No one is unreached/)).toBeNull();expect(f.firstPosts()).toBe(1)
})
