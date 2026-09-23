import {act,cleanup,fireEvent,render,screen,waitFor,within} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Quarantine} from './Quarantine'
import {ACTOR,OTHER,QID,RAW,deferred,qrow,response,result,review} from './quarantineFixtures'
import {GUARDED_ADMISSION} from './consoleSession'
import type {Quarantined,Seat} from './quarantineReview'

type Call={url:string;init?:RequestInit}
const why='Why this should not have been destroyed, in your words'
function wire(){
 const calls:Call[]=[],state:{rows:Quarantined[];actor:Seat;read?:()=>Promise<Response>;prepare?:(id:string,reason:string)=>Promise<Response>;final?:(id:string,reason:string)=>Promise<Response>}={rows:[qrow()],actor:ACTOR}
 vi.spyOn(globalThis,'fetch').mockImplementation((async(input:RequestInfo|URL,init?:RequestInit)=>{
  const url=String(input);calls.push({url,init})
  if(url.endsWith('/quarantine'))return state.read?state.read():response({quarantined:state.rows})
  const id=url.split('/').at(-2)!,reason=JSON.parse(String(init?.body)).reason
  if(url.endsWith('-review'))return state.prepare?state.prepare(id,reason):response(review(state.rows.find(q=>q.quarantine_id===id)!,reason,state.actor))
  return state.final?state.final(id,reason):response(result(review(state.rows.find(q=>q.quarantine_id===id)!,reason,state.actor)))
 }) as typeof fetch)
 return {calls,state}
}
const finals=(calls:Call[])=>calls.filter(c=>c.url.endsWith('/readmit'))
async function start(id=QID,reason=RAW){
 const input=document.getElementById(`put-${id}`) as HTMLInputElement
 fireEvent.change(input,{target:{value:reason}})
 const row=input.closest('.esc') as HTMLElement
 const opener=within(row).getByRole('button',{name:'Review re-admission'});opener.focus();fireEvent.click(opener)
 return row
}
async function open(id=QID){const row=await start(id);await within(row).findByRole('button',{name:'Re-admit this report'});return row}
async function mount(){const w=wire();const ui=render(<><input aria-label="Outside work"/><Quarantine seat={ACTOR} sessionVersion={1}/></>);await screen.findByLabelText(why);return {...w,...ui}}
afterEach(()=>{cleanup();vi.restoreAllMocks()})

it.each([409,200])('obsolete body-decoding preparation %i cannot replace or focus the next preparation',async status=>{
 const w=await mount(),oldBody=deferred<unknown>(),fresh=deferred<Response>();let count=0
 const old=response({},status);vi.spyOn(old,'json').mockImplementation(()=>oldBody.promise)
 w.state.prepare=async()=>++count===1?old:fresh.promise
 await start();await screen.findByRole('status')
 const reload=screen.getByRole('button',{name:'Reload quarantine'});reload.focus();fireEvent.click(reload)
 await waitFor(()=>expect((screen.getByRole('button',{name:'Review re-admission'}) as HTMLButtonElement).disabled).toBe(false))
 await start();const freshStatus=await screen.findByRole('status');expect(document.activeElement).toBe(freshStatus)
 await act(async()=>oldBody.resolve(status===409?{detail:'obsolete fictional refusal'}:{unexpected:'malformed old review'}))
 expect(screen.getByRole('status')).toBe(freshStatus);expect(document.activeElement).toBe(freshStatus)
 expect(w.container.textContent).not.toContain('obsolete fictional refusal');expect(finals(w.calls)).toHaveLength(0)
 await act(async()=>fresh.resolve(response({...review(),commitment:'d'.repeat(64)})))
 const confirm=screen.getByRole('button',{name:'Re-admit this report'});expect((confirm as HTMLButtonElement).disabled).toBe(false)
 fireEvent.click(confirm);await waitFor(()=>expect(finals(w.calls)).toHaveLength(1))
 expect(JSON.parse(String(finals(w.calls)[0].init?.body)).review_commitment).toBe('d'.repeat(64))
})

it('current-visit obsolete-generation preparation401 still redacts before body decoding',async()=>{
 const w=await mount(),old=deferred<Response>();w.state.prepare=()=>old.promise
 await start();await screen.findByRole('status')
 fireEvent.click(screen.getByRole('button',{name:'Reload quarantine'}))
 await waitFor(()=>expect((screen.getByRole('button',{name:'Review re-admission'}) as HTMLButtonElement).disabled).toBe(false))
 fireEvent.change(screen.getByLabelText(why),{target:{value:'newer current draft'}})
 const denied=response({detail:'private marker'},401),decode=vi.spyOn(denied,'json').mockImplementation(()=>new Promise(()=>{}))
 await act(async()=>old.resolve(denied))
 expect(screen.getByRole('status').textContent).toContain(GUARDED_ADMISSION)
 expect(screen.queryByLabelText(why)).toBeNull();expect(w.container.textContent).not.toContain('newer current draft')
 expect(w.container.textContent).not.toContain('private marker');expect(decode).not.toHaveBeenCalled();expect(finals(w.calls)).toHaveLength(0)
})

it('old-visit delayed401 cannot revoke the re-entered same-actor visit or steal its editor focus',async()=>{
 const w=await mount(),old=deferred<Response>();w.state.prepare=()=>old.promise
 await start();await screen.findByRole('status')
 const other={...ACTOR,operator_id:'aaaaaaaa-0000-4000-8000-000000000099',display_name:'Fictional Taylor'}
 w.state.actor=other;w.rerender(<><input aria-label="Outside work"/><Quarantine seat={other} sessionVersion={2}/></>)
 await screen.findByLabelText(why)
 w.state.actor=ACTOR;w.rerender(<><input aria-label="Outside work"/><Quarantine seat={ACTOR} sessionVersion={3}/></>)
 const current=await screen.findByLabelText(why);current.focus();fireEvent.change(current,{target:{value:'new visit explanation'}})
 await act(async()=>old.resolve(response({detail:'old private denial'},401)))
 expect(screen.getByLabelText(why)).toBe(current);expect(document.activeElement).toBe(current)
 expect((current as HTMLInputElement).value).toBe('new visit explanation');expect(w.container.textContent).not.toContain(GUARDED_ADMISSION)
 expect(finals(w.calls)).toHaveLength(0)
})

it('pending result survives a failed retained reread, then empty recovery remains uncertain and cannot reopen',async()=>{
 const w=await mount(),pending=deferred<Response>(),read=deferred<Response>();w.state.final=()=>pending.promise
 const row=await open();const confirm=within(row).getByRole('button',{name:'Re-admit this report'});confirm.focus();fireEvent.click(confirm)
 await screen.findByText(/The re-admission is awaiting a result/)
 w.state.read=()=>read.promise;fireEvent.click(screen.getByRole('button',{name:'Reload quarantine'}));await screen.findByText('Refreshing quarantine. These records may have changed.')
 const outside=screen.getByLabelText('Outside work');outside.focus();fireEvent.change(outside,{target:{value:'unrelated work'}})
 await act(async()=>read.resolve(response({quarantined:[{bad:'shape'}]})))
 expect(w.container.querySelector('.escmeta')).toBeNull();expect(screen.getByText(/The re-admission is awaiting a result/)).toBeTruthy()
 await act(async()=>pending.resolve(response({},502)))
 expect(screen.getByText(/The re-admission result could not be verified/)).toBeTruthy();expect(document.activeElement).toBe(outside)
 w.state.read=async()=>response({quarantined:[]});fireEvent.click(screen.getByRole('button',{name:'Reload quarantine'}))
 await waitFor(()=>expect(w.container.textContent).not.toContain('the response could not be verified'))
 expect(w.container.textContent).not.toContain('The machine has destroyed nothing that is still unreconciled.')
 const details=screen.getByText('Reviewed details').closest('details')!;expect(details.open).toBe(false)
 const summary=within(details).getByText('Reviewed details');summary.focus();act(()=>summary.click());expect(details.open).toBe(true)
 expect(within(details).getByText('Lane at review')).toBeTruthy();expect(within(details).queryByText('Current lane')).toBeNull()
 expect(w.container.textContent).not.toContain('It goes back through the real intake door.')
 fireEvent.click(screen.getByRole('button',{name:'Back to edit'}));expect(screen.queryByText('Reviewed details')).toBeNull()
 w.state.read=async()=>response({quarantined:[{...qrow(),quarantine_id:QID.toUpperCase()}]});fireEvent.click(screen.getByRole('button',{name:'Reload quarantine'}))
 await waitFor(()=>expect(w.container.querySelector('.escmeta')).not.toBeNull())
 expect(screen.queryByRole('button',{name:'Review re-admission'})).toBeNull();expect(finals(w.calls)).toHaveLength(1)
})

it('native reload keeps the exact edited input through pending and valid read with no focus transfer',async()=>{
 const w=await mount(),read=deferred<Response>();w.state.read=()=>read.promise
 const input=screen.getByLabelText(why) as HTMLInputElement;fireEvent.change(input,{target:{value:'exact draft\u00a0  '}})
 const reload=screen.getByRole('button',{name:'Reload quarantine'});reload.focus();fireEvent.click(reload)
 await screen.findByText('Refreshing quarantine. These records may have changed.')
 expect(screen.getByLabelText(why)).toBe(input);expect(input.value).toBe('exact draft\u00a0  ')
 expect((screen.getByRole('button',{name:'Review re-admission'}) as HTMLButtonElement).disabled).toBe(true)
 input.focus();fireEvent.change(input,{target:{value:'edited while refreshing\u00a0'}})
 await act(async()=>read.resolve(response({quarantined:[qrow()]})))
 expect(screen.getByLabelText(why)).toBe(input);expect(document.activeElement).toBe(input);expect(input.value).toBe('edited while refreshing\u00a0')
 expect((screen.getByRole('button',{name:'Review re-admission'}) as HTMLButtonElement).disabled).toBe(false);expect(finals(w.calls)).toHaveLength(0)
})

it('late completed sibling invalidates another accepted review even when its visible row is identical',async()=>{
 const w=await mount();w.state.rows=[qrow(),qrow(OTHER)];fireEvent.click(screen.getByRole('button',{name:'Reload quarantine'}));await waitFor(()=>expect(screen.getAllByLabelText(why)).toHaveLength(2))
 const a=await open(),b=await open(OTHER),old=within(b).getByRole('button',{name:'Re-admit this report'})
 const pending=deferred<Response>();w.state.final=()=>pending.promise
 fireEvent.click(within(a).getByRole('button',{name:'Re-admit this report'}))
 await act(async()=>pending.resolve(response(result())))
 await screen.findByText(/Re-admission recorded/)
 await waitFor(()=>expect((old as HTMLButtonElement).disabled).toBe(true))
 expect(old.isConnected).toBe(true);fireEvent.click(old);expect(finals(w.calls)).toHaveLength(1)
 fireEvent.click(within(b).getByRole('button',{name:'Back to edit'}))
 expect((document.getElementById(`put-${OTHER}`) as HTMLInputElement).value).toBe(RAW)
 const summary=screen.getByText('Reviewed details').closest('details')!;expect(summary.open).toBe(false)
 expect(within(summary).queryByText('Current lane')).toBeNull()
})
