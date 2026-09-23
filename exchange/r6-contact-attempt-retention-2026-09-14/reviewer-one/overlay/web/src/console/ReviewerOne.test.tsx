import {act, fireEvent, render, within} from '@testing-library/react'
import {afterEach, describe, expect, it, vi} from 'vitest'
import {Escalations} from './Escalations'
import type {Escalation, Seat} from './Escalations'

const first:Seat={operator_id:'cccccccc-0000-4000-8000-000000000001',
  tenant_id:'dddddddd-0000-4000-8000-000000000001',handle:'example-first',
  display_name:'Example First',seat:'Example Campus · First'}
const second:Seat={...first,operator_id:'cccccccc-0000-4000-8000-000000000002',
  handle:'example-second',display_name:'Example Second',seat:'Example Campus · Second'}
const tasks:Escalation[]=[1,2].map(n=>({task_id:`bbbbbbbb-0000-4000-8000-00000000000${n}`,
  notice_id:`aaaaaaaa-0000-4000-8000-00000000000${n}`,member_ref:`example-member-${n}`,
  reason:'unreached_timeout',high_need:false,opened_at:'2026-09-14T08:00:00Z',
  notice_owner_ref:'example-owner',notice_urgency:'urgent',notice_harm_correction:false,
  notice_state:'notice_active'}))
const json=(body:unknown)=>new Response(JSON.stringify(body),{headers:{'Content-Type':'application/json'}})
function deferred<T>(){let release!:(value:T)=>void;const promise=new Promise<T>(resolve=>{release=resolve});return {release,promise}}
const receipt={task_id:tasks[0].task_id,notice_id:tasks[0].notice_id,member_ref:tasks[0].member_ref,
  reason:tasks[0].reason,high_need:false,resolved_by:first.handle,resolved_at:'2026-09-14T10:00:00Z'}
afterEach(()=>vi.restoreAllMocks())

async function fixture(hold:'final'|'review'){
  let current=first
  const delay=deferred<Response>()
  let hasHeld=false
  const calls:string[]=[]
  vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
    const url=String(input);calls.push(url)
    if(!init?.method)return json({escalations:tasks})
    if(url.includes(tasks[0].task_id)&&!hasHeld&&
      (url.endsWith('/resolve-review')===(hold==='review'))){hasHeld=true;return delay.promise}
    const task=tasks.find(t=>url.includes(t.task_id))!
    if(url.endsWith('/resolve-review'))return json({task,actor:current,
      reason:JSON.parse(String(init.body)).reason,commitment:'a'.repeat(64)})
    throw Error('Unexpected second request')
  })
  const view=render(<Escalations seat={first}/>);
  await view.findByText('example-member-1',{selector:'.escwho'})
  const row=(n:number)=>within(view.getByText(`example-member-${n}`,{selector:'.escwho'}).closest('.esc') as HTMLElement)
  async function switchTo(seat:Seat){current=seat;view.rerender(<Escalations seat={seat}/>);
    await view.findByText('example-member-1',{selector:'.escwho'})}
  async function openFirst(){const input=row(1).getByLabelText('How you reached them, in your words');
    fireEvent.change(input,{target:{value:'Fictional initial contact account'}});
    fireEvent.click(row(1).getByRole('button',{name:'Review contact claim'}));
    if(hold==='final')fireEvent.click(await row(1).findByRole('button',{name:'Close this contact task'}))}
  return {view,row,switchTo,openFirst,delay,calls}
}

describe('reviewer-one fresh visits and late callback probes',()=>{
  it.each(['success','refusal'] as const)('A→B→A: late old final %s cannot replace the fresh visit or steal focus',async outcome=>{
    const f=await fixture('final');await f.openFirst();
    await f.view.findByText('The close request is in progress.')
    await f.switchTo(second);await f.switchTo(first)
    const draft=f.row(2).getByLabelText('How you reached them, in your words') as HTMLInputElement
    fireEvent.change(draft,{target:{value:'Fresh visit fictional draft'}});draft.focus()
    const reads=f.calls.filter(u=>u==='/api/console/escalations').length
    await act(async()=>f.delay.release(outcome==='success'?json(receipt):new Response('{}',{status:401})))
    expect(draft.isConnected).toBe(true);expect(draft.value).toBe('Fresh visit fictional draft')
    expect(document.activeElement).toBe(draft)
    expect(f.calls.filter(u=>u==='/api/console/escalations')).toHaveLength(reads)
    expect(f.view.queryByText(/the last inch could not be read from this seat/)).toBeNull()
    expect(f.view.container.querySelector('.escactstatus')).toBeNull()
    if(outcome==='success'){
      expect(f.row(1).getByText(/The contact task was closed by Example First/)).toBeTruthy()
      expect(f.row(1).queryByRole('button',{name:'Review contact claim'})).toBeNull()
    }else{
      const opener=f.row(1).getByRole('button',{name:'Review contact claim'}) as HTMLButtonElement
      expect(opener.disabled).toBe(true)
    }
  })

  it('A→B→A: late old review 401 does not revoke the fresh visit or erase its new draft',async()=>{
    const f=await fixture('review');await f.openFirst()
    await f.view.findByText('The contact-task review is being prepared.')
    await f.switchTo(second);await f.switchTo(first)
    const draft=f.row(1).getByLabelText('How you reached them, in your words') as HTMLInputElement
    fireEvent.change(draft,{target:{value:'New reviewed proposal not yet submitted'}});draft.focus()
    await act(async()=>f.delay.release(new Response('{}',{status:401})))
    expect(draft.isConnected).toBe(true);expect(draft.value).toBe('New reviewed proposal not yet submitted')
    expect(document.activeElement).toBe(draft)
    expect(f.view.queryByText(/the last inch could not be read from this seat/)).toBeNull()
    expect(f.view.queryByRole('button',{name:'Close this contact task'})).toBeNull()
    expect(f.calls.filter(u=>u.endsWith('/resolve'))).toHaveLength(0)
  })

  it('a delayed old read 401 cannot revoke the next identity after its own successful read',async()=>{
    const old=deferred<Response>()
    vi.spyOn(globalThis,'fetch').mockReturnValueOnce(old.promise).mockResolvedValue(json({escalations:tasks}))
    const view=render(<Escalations seat={first}/>);
    view.rerender(<Escalations seat={second}/>);
    await view.findByText('example-member-1',{selector:'.escwho'})
    const draft=view.getAllByLabelText('How you reached them, in your words')[0] as HTMLInputElement
    fireEvent.change(draft,{target:{value:'Current seat draft'}});draft.focus()
    await act(async()=>old.release(new Response('{}',{status:401})))
    expect(view.queryByText(/the last inch could not be read from this seat/)).toBeNull()
    expect(draft.value).toBe('Current seat draft');expect(document.activeElement).toBe(draft)
  })
})
