import {act,cleanup,fireEvent,render,screen,waitFor,within} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Quarantine} from './Quarantine'
import {ACTOR,OTHER,QID,RAW,deferred,qrow,response,result,review} from './quarantineFixtures'
import type {Quarantined,Seat} from './quarantineReview'

const edit='Why this should not have been destroyed, in your words'
type Call={url:string;init?:RequestInit}
function transport(initial=[qrow()]){
 const calls:Call[]=[],state:{rows:Quarantined[];actor:Seat;read?:()=>Promise<Response>;prepare?:(id:string,reason:string)=>Promise<Response>;final?:(id:string,reason:string)=>Promise<Response>}={rows:initial,actor:ACTOR}
 vi.spyOn(globalThis,'fetch').mockImplementation((async(input:RequestInfo|URL,init?:RequestInit)=>{
  const url=String(input);calls.push({url,init})
  if(url.endsWith('/quarantine'))return state.read?state.read():response({quarantined:state.rows})
  const id=url.split('/').at(-2)!,reason=JSON.parse(String(init?.body)).reason
  if(url.endsWith('-review'))return state.prepare?state.prepare(id,reason):response(review(state.rows.find(q=>q.quarantine_id.toLowerCase()===id.toLowerCase())!,reason,state.actor))
  return state.final?state.final(id,reason):response(result(review(qrow(id),reason,state.actor)))
 }) as typeof fetch)
 return {calls,state}
}
const finals=(calls:Call[])=>calls.filter(c=>c.url.endsWith('/readmit'))
const prepares=(calls:Call[])=>calls.filter(c=>c.url.endsWith('-review'))
const tree=(actor:Seat|null=ACTOR,version=1,revoked?:()=>void)=><><input aria-label="Other work"/><Quarantine seat={actor} sessionVersion={version} onUnauthorized={revoked}/></>
async function mount(rows=[qrow()],revoked?:()=>void){const w=transport(rows),ui=render(tree(ACTOR,1,revoked));await screen.findByRole('button',{name:'Reload quarantine'});return {...w,...ui}}
function row(id=QID){return document.getElementById(`put-${id}`)!.closest('.esc') as HTMLElement}
function start(id=QID,reason=RAW){const input=document.getElementById(`put-${id}`)!;fireEvent.change(input,{target:{value:reason}});const button=within(row(id)).getByRole('button',{name:'Review re-admission'});button.focus();fireEvent.click(button)}
async function open(id=QID,reason=RAW){start(id,reason);return await within(row(id)).findByRole('button',{name:'Re-admit this report'})}
function reload(){const button=screen.getByRole('button',{name:'Reload quarantine'});fireEvent.click(button);return button}
async function settled(){await act(async()=>{});await waitFor(()=>expect(screen.getByRole('button',{name:'Reload quarantine'}).getAttribute('aria-busy')).toBeNull())}
afterEach(()=>{cleanup();vi.restoreAllMocks()})

it.each(['Back to edit','Cancel review'])('an accepted review remains disabled after repeated identical reads; %s governs only draft recovery',async leave=>{
 const w=await mount(),old=await open(),oldRow=row(),p=deferred<Response>();w.state.read=()=>p.promise
 reload();await screen.findByText('Refreshing quarantine. These records may have changed.')
 expect(old.isConnected).toBe(true);expect((old as HTMLButtonElement).disabled).toBe(true);fireEvent.click(old);expect(finals(w.calls)).toHaveLength(0)
 await act(async()=>p.resolve(response({quarantined:[qrow()]})));await settled()
 expect(screen.getByRole('button',{name:'Re-admit this report'})).toBe(old)
 expect((old as HTMLButtonElement).disabled).toBe(true)
 w.state.read=undefined;reload();await settled();fireEvent.click(old);expect(finals(w.calls)).toHaveLength(0)
 const button=within(oldRow).getByRole('button',{name:leave});button.focus();fireEvent.click(button)
 const input=screen.getByLabelText(edit) as HTMLInputElement
 expect(input.value).toBe(leave==='Back to edit'?RAW:'')
 expect(document.activeElement).toBe(leave==='Back to edit'?screen.getByRole('button',{name:'Review re-admission'}):input)
 fireEvent.click(await open(QID,'A new explicit review'))
 await screen.findByText(/Re-admission recorded/);expect(prepares(w.calls)).toHaveLength(2);expect(finals(w.calls)).toHaveLength(1)
})

it('old preparation body resolving after a newer accepted preparation cannot replace it or steal outside focus',async()=>{
 const w=await mount(),oldBody=deferred<unknown>();let n=0
 w.state.prepare=async(id,reason)=>++n===1?({status:200,ok:true,json:()=>oldBody.promise} as Response):response({...review(qrow(id),reason),commitment:'c'.repeat(64)})
 start();await screen.findByText('Reading the current record for review.')
 reload();await settled();const final=await open(QID,'Second read generation')
 const outside=screen.getByLabelText('Other work');outside.focus();fireEvent.change(outside,{target:{value:'preserved elsewhere'}})
 await act(async()=>oldBody.resolve(review()))
 expect(screen.getByRole('button',{name:'Re-admit this report'})).toBe(final);expect(document.activeElement).toBe(outside)
 expect((outside as HTMLInputElement).value).toBe('preserved elsewhere');expect(screen.queryByText(/proposal changed/)).toBeNull()
 fireEvent.click(final);await screen.findByText(/Re-admission recorded/)
 expect(finals(w.calls)).toHaveLength(1)
 expect(JSON.parse(String(finals(w.calls)[0].init?.body))).toEqual({reason:'Second read generation',review_commitment:'c'.repeat(64)})
})

it('current-visit 401 from displaced old-generation preparation revokes before its body resolves',async()=>{
 const revoked=vi.fn(),w=await mount(undefined,revoked),old=deferred<Response>(),body=deferred<unknown>();w.state.prepare=()=>old.promise
 start();await screen.findByText('Reading the current record for review.');reload();await settled()
 const currentInput=screen.getByLabelText(edit);currentInput.focus();fireEvent.change(currentInput,{target:{value:'new generation private draft'}})
 await act(async()=>old.resolve({status:401,ok:false,json:()=>body.promise} as Response))
 expect(revoked).toHaveBeenCalledTimes(1);expect(currentInput.isConnected).toBe(false)
 expect(screen.queryByRole('button',{name:'Review re-admission'})).toBeNull();expect(screen.queryByRole('button',{name:'Reload quarantine'})).toBeNull()
 expect(w.container.textContent).not.toContain('new generation private draft');expect(w.container.textContent).not.toContain(ACTOR.display_name)
 expect(document.activeElement).toBe(screen.getByRole('status'));expect(finals(w.calls)).toHaveLength(0)
 const outside=screen.getByLabelText('Other work');outside.focus();await act(async()=>body.resolve({detail:'expired'}));expect(document.activeElement).toBe(outside)
})

it('same-position A to B to A does not admit the original preparation or let its late 401 revoke the new A visit',async()=>{
 const revoked=vi.fn(),w=await mount(undefined,revoked),old=deferred<Response>();let n=0
 w.state.prepare=async(id,reason)=>++n===1?old.promise:response({...review(qrow(id),reason,w.state.actor),commitment:'d'.repeat(64)})
 start();await screen.findByText('Reading the current record for review.')
 const b={...ACTOR,operator_id:'aaaaaaaa-0000-4000-8000-000000000009',handle:'operator-b',display_name:'Operator B',seat:'Example Campus · Operator B'}
 w.state.actor=b;w.rerender(tree(b,2,revoked));const bInput=await screen.findByLabelText(edit) as HTMLInputElement
 expect(bInput.value).toBe('');fireEvent.change(bInput,{target:{value:'B owns this draft'}})
 w.state.actor=ACTOR;w.rerender(tree(ACTOR,3,revoked));const aInput=await screen.findByLabelText(edit) as HTMLInputElement
 expect(aInput.value).toBe('');expect(aInput).not.toBe(bInput)
 const fresh=await open(QID,'New A visit');const outside=screen.getByLabelText('Other work');outside.focus()
 await act(async()=>old.resolve(response({detail:'earlier session expired'},401)))
 expect(revoked).not.toHaveBeenCalled();expect(document.activeElement).toBe(outside);expect(screen.getByRole('button',{name:'Re-admit this report'})).toBe(fresh)
 expect(w.container.textContent).not.toContain('B owns this draft');expect(w.container.textContent).not.toContain(RAW.trim())
 fireEvent.click(fresh);await screen.findByText(/Re-admission recorded/);expect(finals(w.calls)).toHaveLength(1)
 expect(JSON.parse(String(finals(w.calls)[0].init?.body))).toEqual({reason:'New A visit',review_commitment:'d'.repeat(64)})
})

it('an older GET body cannot clear a newer verified row, draft, or generation',async()=>{
 const w=await mount(),body=deferred<unknown>();let n=0
 w.state.read=async()=>++n===1?({status:200,ok:true,json:()=>body.promise} as Response):response({quarantined:[qrow()]})
 reload();await screen.findByText('Refreshing quarantine. These records may have changed.');reload();await settled()
 const final=await open(QID,'Surviving current read'),outside=screen.getByLabelText('Other work');outside.focus()
 await act(async()=>body.resolve({quarantined:[{bad:'shape',reason:'obsolete marker'}]}))
 expect(screen.getByRole('button',{name:'Re-admit this report'})).toBe(final);expect((final as HTMLButtonElement).disabled).toBe(false)
 expect(w.container.textContent).not.toContain('obsolete marker');expect(document.activeElement).toBe(outside)
 fireEvent.click(final);await screen.findByText(/Re-admission recorded/);expect(finals(w.calls)).toHaveLength(1)
})

it('an unqualified final 401 revokes immediately yet keeps the unknown target locked in a new authenticated visit',async()=>{
 const revoked=vi.fn(),w=await mount(undefined,revoked),body=deferred<unknown>();w.state.final=async()=>({status:401,ok:false,json:()=>body.promise} as Response)
 fireEvent.click(await open());await waitFor(()=>expect(revoked).toHaveBeenCalledTimes(1))
 expect(screen.queryByRole('button',{name:'Review re-admission'})).toBeNull()
 w.rerender(tree(ACTOR,2,revoked));await screen.findByText(/previous request for this report/)
 const outside=screen.getByLabelText('Other work');outside.focus();await act(async()=>body.resolve({detail:['not a qualified issue']}))
 expect(screen.queryByRole('button',{name:'Review re-admission'})).toBeNull();expect(w.container.textContent).not.toContain(RAW.trim())
 expect(revoked).toHaveBeenCalledTimes(1);expect(document.activeElement).toBe(outside)
 reload();await settled();expect(screen.queryByRole('button',{name:'Review re-admission'})).toBeNull();expect(finals(w.calls)).toHaveLength(1)
})

it.each(['Back to edit','Cancel review'])('unknown %s plus row absence and reappearance keeps one contextual outcome and cannot retry',async leave=>{
 const w=await mount(),pending=deferred<Response>();w.state.final=()=>pending.promise
 fireEvent.click(await open());w.state.rows=[];reload();await settled();await act(async()=>pending.resolve(response({detail:['malformed']},409)))
 const status=screen.getByRole('status');expect(status.textContent).toContain(QID);expect(status.textContent).toContain(ACTOR.display_name)
 const details=screen.getByText('Reviewed details').closest('details')!;expect(details.open).toBe(false)
 expect(within(details).getByText('Lane at review',{selector:'dt'})).toBeTruthy();expect(within(details).queryByText('Current lane')).toBeNull()
 expect(w.container.textContent).not.toContain('It goes back through the real intake door.')
 const button=screen.getByRole('button',{name:leave});button.focus();fireEvent.click(button)
 expect(document.activeElement).toBe(status);expect(screen.getAllByRole('status')).toHaveLength(1)
 w.state.rows=[qrow(QID.toUpperCase())];reload();await settled();expect(screen.queryByRole('button',{name:'Review re-admission'})).toBeNull()
 expect(screen.getAllByRole('status')).toHaveLength(1);expect(finals(w.calls)).toHaveLength(1)
})

it('the retained list is explicitly stale beside known admission while its sibling draft stays disabled and continuous',async()=>{
 const w=await mount([qrow(),qrow(OTHER)]),hold=deferred<Response>();w.state.read=()=>hold.promise
 const final=await open();fireEvent.click(final);await screen.findByText(/Re-admission recorded/)
 const warning=await screen.findByText('Refreshing quarantine. These records may have changed.')
 const input=document.getElementById(`put-${OTHER}`) as HTMLInputElement;input.focus();fireEvent.change(input,{target:{value:'Exact continuing sibling draft  '}})
 expect((within(row(OTHER)).getByRole('button',{name:'Review re-admission'}) as HTMLButtonElement).disabled).toBe(true)
 const count=screen.getByText('2 destroyed · never became a report')
 expect(warning.compareDocumentPosition(count)&Node.DOCUMENT_POSITION_FOLLOWING).not.toBe(0)
 console.log('RETAINED_LIST_CONTEXT',JSON.stringify({warning:warning.textContent,count:count.textContent,outcome:screen.getByRole('status').textContent,sibling_disabled:true,final_requests:finals(w.calls).length}))
 await act(async()=>hold.resolve(response({quarantined:[qrow(OTHER)]})));await settled()
 expect(document.getElementById(`put-${OTHER}`)).toBe(input);expect(document.activeElement).toBe(input);expect(input.value).toBe('Exact continuing sibling draft  ')
 expect(screen.queryByText('2 destroyed · never became a report')).toBeNull();expect(screen.getByText('1 destroyed · never became a report')).toBeTruthy()
 expect(finals(w.calls)).toHaveLength(1)
})

it('invalid reread removal cannot leave a focus request that steals a later outside interaction',async()=>{
 const w=await mount(),hold=deferred<Response>();w.state.read=()=>hold.promise
 const input=screen.getByLabelText(edit) as HTMLInputElement;input.focus();fireEvent.change(input,{target:{value:'Keep exact draft on valid recovery'}});reload()
 await screen.findByText('Refreshing quarantine. These records may have changed.')
 const outside=screen.getByLabelText('Other work');outside.focus();await act(async()=>hold.resolve(response({quarantined:null})))
 expect(input.isConnected).toBe(false);expect(document.activeElement).toBe(outside)
 w.state.read=undefined;reload();await settled();expect(document.activeElement).toBe(outside)
 expect((screen.getByLabelText(edit) as HTMLInputElement).value).toBe('Keep exact draft on valid recovery');expect(finals(w.calls)).toHaveLength(0)
})

it('the exact prospective actor description never says that preparation completed re-admission',async()=>{
 const w=await mount(),final=await open(),description=document.getElementById(final.getAttribute('aria-describedby')!)
 expect(final.getAttribute('aria-label')).toBe('Re-admit this report')
 expect(description?.textContent).toBe(`Acting as ${ACTOR.display_name} (${ACTOR.handle}) · reason required`)
 expect(finals(w.calls)).toHaveLength(0)
})

it('a definite refused attempt must describe its prepared normalized reason as proposed storage, not a recorded result',async()=>{
 const w=await mount();w.state.final=async()=>response({detail:'The reviewed record changed. No re-admission was recorded by this request.'},409)
 fireEvent.click(await open());await screen.findByText(/No re-admission was recorded by this request/)
 const details=screen.getByText('Reviewed details').closest('details')!
 act(()=>within(details).getByText('Reviewed details').click())
 const labels=Array.from(details.querySelectorAll('dt')).map(e=>e.textContent)
 console.log('REFUSED_REASON_LABEL',JSON.stringify({labels,fields:details.textContent,final_requests:finals(w.calls).length}))
 expect(within(details).queryByText('Recorded reason',{selector:'dt'})).toBeNull()
 expect(within(details).getByText('Proposed stored reason',{selector:'dt'})).toBeTruthy()
 expect(finals(w.calls)).toHaveLength(1)
})
