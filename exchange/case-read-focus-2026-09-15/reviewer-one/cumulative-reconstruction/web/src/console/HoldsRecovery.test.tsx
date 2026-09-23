import {act,cleanup,fireEvent,render,screen,waitFor,within} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Holds} from './Holds'
import {card,seat,holds,proposal,review,receipt,otherTask,at} from './holdsReview.fixtures'
import {labels,UNKNOWN,PENDING} from './holdsReview'
import type {Act,CardHolds,HoldsReview} from './holdsReview'
const json=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status,headers:{'Content-Type':'application/json'}})
function deferred<T>(){let resolve!:(v:T)=>void;const promise=new Promise<T>(r=>{resolve=r});return {promise,resolve}}
afterEach(()=>{cleanup();vi.unstubAllGlobals()})
function wire(actor=seat){
 const state={data:structuredClone(holds) as CardHolds,readStatus:200,final:null as ((r:HoldsReview)=>Response|Promise<Response>)|null}
 const reviews=new Map<string,HoldsReview>()
 const fetcher=vi.fn((url:string,init?:RequestInit)=>{
  if(!init?.method)return Promise.resolve(json(state.data,state.readStatus))
  const operation:Act=url.includes('/audiences/')?'audience_discharge':url.includes('/notices/')?'notice_resolve':'stale_resolve'
  const p=proposal(operation,JSON.parse(String(init.body)).reason,actor,state.data)
  if(url.endsWith('-review')){const r=review(p);reviews.set(url.slice(0,-7),r);return Promise.resolve(json(r))}
  const r=reviews.get(url)!;return state.final?state.final(r):Promise.resolve(json(receipt(r)))
 });vi.stubGlobal('fetch',fetcher)
 return {state,fetcher,reviews,finals:()=>fetcher.mock.calls.filter(([url,init])=>init?.method==='POST'&&!url.endsWith('-review'))}
}
async function open(operation:Act,reason='Raw fictional reason'){
 const field=(await screen.findAllByLabelText(labels[operation][2]))[0];fireEvent.change(field,{target:{value:reason}})
 fireEvent.click(screen.getAllByRole('button',{name:labels[operation][0]})[0]);return await screen.findByRole('button',{name:labels[operation][1]})
}
for(const operation of ['audience_discharge','notice_resolve','stale_resolve'] as Act[]){
 for(const result of ['pending','unknown','refused','completed'] as const)it(`${operation} ${result} separates retained review facts from returned records`,async()=>{
  const w=wire(),pending=deferred<Response>();w.state.final=()=>pending.promise
  render(<Holds cardId={card} seat={seat}/>);const final=await open(operation);final.focus();fireEvent.click(final);await screen.findByText(PENDING)
  if(result!=='pending')await act(async()=>pending.resolve(result==='unknown'?json({},502):result==='refused'?json({detail:'The reviewed state changed.'},409):json(receipt(w.reviews.values().next().value!))))
  const message=result==='pending'?PENDING:result==='unknown'?UNKNOWN:result==='refused'?'The reviewed state changed.':operation==='audience_discharge'?'The obligation discharge was recorded.':operation==='notice_resolve'?'The notice ending was recorded.':'The escalation task was recorded as resolved.'
  const status=screen.getByText(message).closest('[role="status"]') as HTMLElement
  expect(within(status).getByRole('heading',{name:'Facts and proposal reviewed before this request'})).toBeTruthy()
  expect(within(status).getByText('Proposed effect')).toBeTruthy()
  if(operation!=='stale_resolve'){expect(within(status).getByText('Proposed recorded reason')).toBeTruthy();expect(within(status).queryByText('Reason as recorded')).toBeNull()}
  expect(within(status).queryByText(/^Current (notice state|obligation status|audience status|open tasks)$/)).toBeNull()
  expect(within(status).queryByText(/^Resulting /)).toBeNull()
  expect(within(status).getByText(operation==='audience_discharge'?'Proposed obligation status':operation==='notice_resolve'?'Proposed notice state':'Proposed task state')).toBeTruthy()
  expect(within(status).queryByRole('heading',{name:'Record returned for this request'})!==null).toBe(result==='completed');expect(w.finals()).toHaveLength(1)
 })
}
it('stale final409 requires explicit reread, preserves raw draft and never automatically submits',async()=>{
 const w=wire();w.state.data.open_tasks.push({task_id:otherTask,kind:'other overdue task',opened_at:at});w.state.final=()=>json({detail:'This review cannot be used for this action.'},409)
 render(<Holds cardId={card} seat={seat}/>);const final=await open('stale_resolve','  Keep this exact stale reason  ');w.state.data={...holds};fireEvent.click(final)
 const recovery=await screen.findByRole('button',{name:'Reload holds for a new review'})
 expect((screen.getAllByRole('button',{name:labels.stale_resolve[0]})[0] as HTMLButtonElement).disabled).toBe(true)
 expect(screen.getByText('Reload holds before preparing this action again.')).toBeTruthy();expect(w.finals()).toHaveLength(1)
 fireEvent.click(recovery);await waitFor(()=>expect((screen.getAllByRole('button',{name:labels.stale_resolve[0]})[0] as HTMLButtonElement).disabled).toBe(false))
 expect((screen.getByLabelText(labels.stale_resolve[2]) as HTMLTextAreaElement).value).toBe('  Keep this exact stale reason  ')
 fireEvent.click(screen.getAllByRole('button',{name:labels.stale_resolve[0]})[0]);await screen.findByRole('button',{name:labels.stale_resolve[1]});expect(w.finals()).toHaveLength(1)
})
it('changed prepared task membership gives a usable reload path instead of repeating a stale proposal',async()=>{
 const w=wire();w.state.data.open_tasks.push({task_id:otherTask,kind:'other overdue task',opened_at:at})
 render(<Holds cardId={card} seat={seat}/>);const field=(await screen.findAllByLabelText(labels.stale_resolve[2]))[0];fireEvent.change(field,{target:{value:'Preserved draft'}})
 w.state.data={...holds};fireEvent.click(screen.getAllByRole('button',{name:labels.stale_resolve[0]})[0]);const recovery=await screen.findByRole('button',{name:'Reload holds for a new review'})
 expect(screen.queryByRole('button',{name:labels.stale_resolve[1]})).toBeNull();expect(w.finals()).toHaveLength(0)
 fireEvent.click(recovery);await waitFor(()=>expect((screen.getAllByRole('button',{name:labels.stale_resolve[0]})[0] as HTMLButtonElement).disabled).toBe(false))
 expect((screen.getByLabelText(labels.stale_resolve[2]) as HTMLTextAreaElement).value).toBe('Preserved draft')
 fireEvent.click(screen.getAllByRole('button',{name:labels.stale_resolve[0]})[0]);await screen.findByRole('button',{name:labels.stale_resolve[1]});expect(w.finals()).toHaveLength(0)
})
it('failed explicit recovery retains another unknown latch and the unfinished raw draft',async()=>{
 const w=wire();w.state.final=r=>r.act==='audience_discharge'?json({},502):json({detail:'The task set changed.'},409)
 render(<Holds cardId={card} seat={seat}/>);fireEvent.click(await open('audience_discharge'));await screen.findByText(UNKNOWN)
 fireEvent.click(await open('stale_resolve','Unfinished recovery draft'));const recovery=await screen.findByRole('button',{name:'Reload holds for a new review'})
 w.state.readStatus=503;recovery.focus();fireEvent.click(recovery);await screen.findByText('what holds this card open could not be read')
 expect(screen.getByText(UNKNOWN)).toBeTruthy();expect(document.activeElement).toBe(screen.getByRole('button',{name:'Reload holds'}))
 w.state.readStatus=200;fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));const draft=await screen.findByLabelText(labels.stale_resolve[2])
 expect((draft as HTMLTextAreaElement).value).toBe('Unfinished recovery draft');expect(screen.queryByRole('button',{name:labels.audience_discharge[0]})).toBeNull();expect(w.finals()).toHaveLength(2)
})
for(const status of [404,409])for(const phase of ['prepare','final'] as const)it(`recognized ${phase}${status} offers an explicit reload without automatically repeating the action`,async()=>{
 const w=wire()
 if(phase==='final')w.state.final=()=>json({detail:'The target is not available for this reviewed action.'},status)
 else {
  const original=w.fetcher.getMockImplementation()!
  w.fetcher.mockImplementation((url,init)=>url.endsWith('discharge-review')?Promise.resolve(json({detail:'The target is not available for this reviewed action.'},status)):original(url,init))
 }
 render(<Holds cardId={card} seat={seat}/>);
 if(phase==='final')fireEvent.click(await open('audience_discharge','Keep the raw draft'))
 else {const input=await screen.findByLabelText(labels.audience_discharge[2]);fireEvent.change(input,{target:{value:'Keep the raw draft'}});fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}))}
 await screen.findByRole('button',{name:'Reload holds for a new review'})
 expect((screen.getByRole('button',{name:labels.audience_discharge[0]}) as HTMLButtonElement).disabled).toBe(true)
 expect(w.finals()).toHaveLength(phase==='final'?1:0)
})
it('reason and stripped actor projections are labelled proposed before recording and after an unknown result',async()=>{
 const actor={...seat,handle:'\u0085operator@example.edu\u0085'},w=wire(actor),pending=deferred<Response>();w.state.final=()=>pending.promise
 render(<Holds cardId={card} seat={actor}/>);const final=await open('audience_discharge','  Exact raw reason  ')
 expect(screen.getByText('Proposed recorded reason')).toBeTruthy();expect(screen.getByText('Proposed recorded operator handle')).toBeTruthy()
 expect(screen.queryByText('Operator handle as recorded')).toBeNull();fireEvent.click(final)
 await act(async()=>pending.resolve(json({},502)));await screen.findByText(UNKNOWN)
 expect(screen.getByText('Proposed recorded reason')).toBeTruthy();expect(screen.getByText('Proposed recorded operator handle')).toBeTruthy()
 expect(screen.queryByRole('heading',{name:'Record returned for this request'})).toBeNull()
})
