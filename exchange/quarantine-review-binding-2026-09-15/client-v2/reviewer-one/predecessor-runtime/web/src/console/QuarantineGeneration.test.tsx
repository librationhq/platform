import {act,cleanup,fireEvent,render,screen,waitFor,within} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Quarantine} from './Quarantine'
import {ACTOR,OTHER,QID,RAW,deferred,qrow,response,result,review} from './quarantineFixtures'
import type {Quarantined,Seat} from './quarantineReview'
type Call={url:string;init?:RequestInit}
const label='Why this should not have been destroyed, in your words'
function wire(initial=[qrow()]){
 const calls:Call[]=[],state:{rows:Quarantined[];actor:Seat;read?:()=>Promise<Response>;prepare?:(id:string,reason:string)=>Promise<Response>;final?:(id:string,reason:string)=>Promise<Response>}={rows:initial,actor:ACTOR}
 vi.spyOn(globalThis,'fetch').mockImplementation((async(input:RequestInfo|URL,init?:RequestInit)=>{
  const url=String(input);calls.push({url,init})
  if(url.endsWith('/quarantine'))return state.read?state.read():response({quarantined:state.rows})
  const id=url.split('/').at(-2)!,reason=JSON.parse(String(init?.body)).reason
  if(url.endsWith('-review'))return state.prepare?state.prepare(id,reason):response(review(state.rows.find(q=>q.quarantine_id.toLowerCase()===id.toLowerCase())!,reason,state.actor))
  if(state.final)return state.final(id,reason)
  const r=review(state.rows.find(q=>q.quarantine_id.toLowerCase()===id.toLowerCase())!,reason,state.actor);state.rows=state.rows.filter(q=>q.quarantine_id!==id);return response(result(r))
 }) as typeof fetch)
 return {calls,state}
}
const finals=(calls:Call[])=>calls.filter(c=>c.url.endsWith('/readmit'))
async function open(id=QID){const input=document.getElementById(`put-${id}`)!;fireEvent.change(input,{target:{value:RAW}});const row=input.closest('.esc')!;const button=within(row as HTMLElement).getByRole('button',{name:'Review re-admission'});button.focus();fireEvent.click(button);await within(row as HTMLElement).findByRole('button',{name:'Re-admit this report'});return row as HTMLElement}
async function confirm(id=QID){const row=await open(id);const button=within(row).getByRole('button',{name:'Re-admit this report'});button.focus();fireEvent.click(button)}
async function mount(rows=[qrow()],props:Partial<React.ComponentProps<typeof Quarantine>>={}){const w=wire(rows);const view=render(<><input aria-label="Outside draft"/><Quarantine seat={ACTOR} sessionVersion={1} {...props}/></>);await screen.findByRole('button',{name:'Reload quarantine'});return {...w,...view}}
afterEach(()=>{cleanup();vi.restoreAllMocks()})

it('a sibling read generation disables an accepted review and requires another preparation',async()=>{
 const w=await mount([qrow(),qrow(OTHER)]),b=await open(OTHER),old=within(b).getByRole('button',{name:'Re-admit this report'}),r=deferred<Response>()
 w.state.read=()=>r.promise;await confirm();await screen.findByText(/Re-admission recorded/)
 expect(await screen.findByText('Refreshing quarantine. These records may have changed.')).toBeTruthy()
 expect((old as HTMLButtonElement).disabled).toBe(true);fireEvent.click(old);expect(finals(w.calls)).toHaveLength(1)
 await act(async()=>r.resolve(response({quarantined:[qrow(OTHER)]})))
 expect((old as HTMLButtonElement).disabled).toBe(true);fireEvent.click(old);expect(finals(w.calls)).toHaveLength(1)
 fireEvent.click(within(b).getByRole('button',{name:'Back to edit'}))
 expect((document.getElementById(`put-${OTHER}`) as HTMLInputElement).value).toBe(RAW)
 w.state.read=undefined;await confirm(OTHER);await waitFor(()=>expect(finals(w.calls)).toHaveLength(2))
 expect(w.calls.filter(c=>c.url.endsWith('-review'))).toHaveLength(3)
})
it.each([500,200])('slow sibling reread keeps the actual other input/draft, then invalid %i read removes context with owned recovery',async status=>{
 const w=await mount([qrow(),qrow(OTHER)]),p=deferred<Response>();w.state.read=()=>p.promise
 await confirm();await screen.findByText(/Re-admission recorded/)
 const input=document.getElementById(`put-${OTHER}`) as HTMLInputElement
 input.focus();fireEvent.change(input,{target:{value:'unfinished exact explanation  '}})
 expect((within(input.closest('.esc') as HTMLElement).getByRole('button',{name:'Review re-admission'}) as HTMLButtonElement).disabled).toBe(true)
 expect(document.activeElement).toBe(input)
 await act(async()=>p.resolve(response(status===200?{quarantined:[{bad:'shape'}]}:{detail:'offline'},status)))
 expect(input.isConnected).toBe(false);expect(document.activeElement).toBe(screen.getByRole('button',{name:'Reload quarantine'}))
 w.state.read=async()=>response({quarantined:[qrow(OTHER)]});fireEvent.click(screen.getByRole('button',{name:'Reload quarantine'}))
 const recovered=await screen.findByLabelText(label) as HTMLInputElement;expect(recovered.value).toBe('unfinished exact explanation  ')
})
it('a stale preparation after a newer read neither becomes final nor takes outside focus',async()=>{
 const w=await mount(),p=deferred<Response>();w.state.prepare=()=>p.promise
 fireEvent.change(screen.getByLabelText(label),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:'Review re-admission'}))
 fireEvent.click(screen.getByRole('button',{name:'Reload quarantine'}));await act(async()=>{})
 const outside=screen.getByLabelText('Outside draft');outside.focus();fireEvent.change(outside,{target:{value:'still writing elsewhere'}})
 await act(async()=>p.resolve(response(review())))
 expect(screen.queryByRole('button',{name:'Re-admit this report'})).toBeNull();expect(finals(w.calls)).toHaveLength(0)
 expect(document.activeElement).toBe(outside);expect((outside as HTMLInputElement).value).toBe('still writing elsewhere')
})
it('the prospective final description is neutral with zero submitted actions',async()=>{
 const w=await mount(),r=await open(),b=within(r).getByRole('button',{name:'Re-admit this report'})
 expect(document.getElementById(b.getAttribute('aria-describedby')!)?.textContent).toBe(`Acting as ${ACTOR.display_name} (${ACTOR.handle}) · reason required`)
 expect(finals(w.calls)).toHaveLength(0)
})
it.each(['uncertain','completed'])('retained %s facts are historical in an optional native disclosure; outcome remains visible',async kind=>{
 const w=await mount();w.state.final=async()=>kind==='completed'?response(result()):response({},502)
 await confirm();await screen.findByText(kind==='completed'?/Re-admission recorded/:/result could not be verified/)
 const status=screen.getByRole('status');expect(status.textContent).toContain(QID);expect(status.textContent).toContain(ACTOR.display_name)
 const summary=screen.getByText('Reviewed details'),details=summary.closest('details')!;expect(details.open).toBe(false)
 expect(within(details).getByText('Lane at review',{selector:'dt'})).toBeTruthy();expect(within(details).queryByText('Current lane')).toBeNull()
 expect(w.container.textContent).not.toContain('It goes back through the real intake door.')
 summary.focus();act(()=>summary.click());expect(details.open).toBe(true);expect(document.activeElement).toBe(summary)
 expect(details.textContent).toContain(RAW.trim());expect(details.textContent).toContain('tripwire_lexicon')
 act(()=>summary.click());expect(details.open).toBe(false);expect(screen.getByRole('status')).toBe(status)
 expect(finals(w.calls)).toHaveLength(1)
})
it('manual identical reread keeps stale review visibly disabled, preserves the reason and requires fresh preparation',async()=>{
 const w=await mount(),row=await open(),old=within(row).getByRole('button',{name:'Re-admit this report'})
 fireEvent.click(screen.getByRole('button',{name:'Reload quarantine'}));await act(async()=>{})
 expect(old.isConnected).toBe(true);expect((old as HTMLButtonElement).disabled).toBe(true)
 fireEvent.click(old);expect(finals(w.calls)).toHaveLength(0)
 fireEvent.click(within(row).getByRole('button',{name:'Back to edit'}));expect((screen.getByLabelText(label) as HTMLInputElement).value).toBe(RAW)
 await confirm();expect(w.calls.filter(c=>c.url.endsWith('-review'))).toHaveLength(2);expect(finals(w.calls)).toHaveLength(1)
})
it('generation-canceled preparation restores only removed owned focus and cannot displace a fresh preparation',async()=>{
 const w=await mount(),old=deferred<Response>(),fresh=deferred<Response>();let calls=0
 w.state.prepare=()=>++calls===1?old.promise:fresh.promise
 fireEvent.change(screen.getByLabelText(label),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:'Review re-admission'}))
 const firstStatus=await screen.findByRole('status');expect(document.activeElement).toBe(firstStatus)
 fireEvent.click(screen.getByRole('button',{name:'Reload quarantine'}));await act(async()=>{})
 const editor=screen.getByLabelText(label);expect(document.activeElement).toBe(editor);expect((editor as HTMLInputElement).value).toBe(RAW)
 fireEvent.click(screen.getByRole('button',{name:'Review re-admission'}));const secondStatus=await screen.findByRole('status');expect(document.activeElement).toBe(secondStatus)
 await act(async()=>old.resolve(response(review())));expect(screen.getByRole('status')).toBe(secondStatus);expect(document.activeElement).toBe(secondStatus)
 await act(async()=>fresh.resolve(response({...review(),commitment:'b'.repeat(64)})))
 const final=screen.getByRole('button',{name:'Re-admit this report'});fireEvent.click(final)
 expect(JSON.parse(String(finals(w.calls)[0].init?.body)).review_commitment).toBe('b'.repeat(64));expect(finals(w.calls)).toHaveLength(1)
})
it('failed retained reread removes old rows without taking an outside draft focus',async()=>{
 const w=await mount(),pending=deferred<Response>();w.state.read=()=>pending.promise
 fireEvent.change(screen.getByLabelText(label),{target:{value:'unfinished reason'}});fireEvent.click(screen.getByRole('button',{name:'Reload quarantine'}))
 const outside=screen.getByLabelText('Outside draft');outside.focus();fireEvent.change(outside,{target:{value:'outside text'}})
 await act(async()=>pending.resolve(response(null,503)))
 expect(screen.queryByLabelText(label)).toBeNull();expect(document.activeElement).toBe(outside);expect((outside as HTMLInputElement).value).toBe('outside text')
})
