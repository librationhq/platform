import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Holds} from '../candidate/web/src/console/Holds'
import {card,seat,holds,proposal,review,receipt} from '../candidate/web/src/console/holdsReview.fixtures'
import {labels,CHANGED,PENDING,UNKNOWN,PRIOR} from '../candidate/web/src/console/holdsReview'
import type {HoldsReview} from '../candidate/web/src/console/holdsReview'
afterEach(()=>{cleanup();vi.unstubAllGlobals()})
const json=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status})
const OLD='  First fictional reason  ',NEW='  New fictional reason  '
function deferred<T>(){let resolve!:(v:T)=>void;const promise=new Promise<T>(r=>{resolve=r});return {promise,resolve}}
function harness(phase:'headers'|'body',status=409){
 const headers=deferred<Response>(),body=deferred<unknown>(),response=json(null,status)
 const decoder=vi.spyOn(response,'json').mockImplementation(()=>body.promise)
 const state={prepares:0,finals:0,actor:{...seat},snapshot:null as HoldsReview|null,final:null as Promise<Response>|null}
 vi.stubGlobal('fetch',vi.fn((url:string,init?:RequestInit)=>{
  if(!init?.method)return Promise.resolve(json(holds))
  if(url.endsWith('-review')){
   if(++state.prepares===1)return phase==='headers'?headers.promise:Promise.resolve(response)
   state.snapshot=review(proposal('audience_discharge',JSON.parse(String(init.body)).reason,state.actor));return Promise.resolve(json(state.snapshot))
  }
  state.finals++;return state.final??Promise.resolve(json(receipt(state.snapshot!)))
 }))
 return {state,decoder,async arrived(){if(phase==='body')await waitFor(()=>expect(decoder).toHaveBeenCalledTimes(1))},async finish(){await act(async()=>{headers.resolve(response);body.resolve(status===200?{}:{detail:'Obsolete preparation refusal'})})}}
}
async function start(){
 const field=await screen.findByLabelText(labels.audience_discharge[2])
 fireEvent.change(field,{target:{value:OLD}});fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}))
 await screen.findByRole('button',{name:'Cancel review'});return field
}
async function fresh(reason=NEW){
 const field=await screen.findByLabelText(labels.audience_discharge[2]);fireEvent.change(field,{target:{value:reason}})
 fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}))
 return await screen.findByRole('button',{name:labels.audience_discharge[1]}) as HTMLButtonElement
}
for(const phase of ['headers','body'] as const){
 it(`draft A→B→A expires old ownership ${phase==='headers'?'before':'after'} decoding without cancellation`,async()=>{
  const h=harness(phase);render(<Holds cardId={card} seat={seat}/>);const field=await start();await h.arrived()
  fireEvent.change(field,{target:{value:NEW}});fireEvent.change(field,{target:{value:OLD}})
  await h.finish();expect(h.decoder).toHaveBeenCalledTimes(phase==='headers'?0:1)
  expect(screen.getByText(CHANGED)).toBeTruthy();expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull()
  expect((field as HTMLInputElement).value).toBe(OLD)
  const final=await fresh(OLD);expect(final.disabled).toBe(false);expect(h.state.finals).toBe(0)
  fireEvent.click(final);expect(h.state.finals).toBe(1)
 })
 it(`identity A→B→A rejects old ${phase} result without replacing the fresh review or outside focus`,async()=>{
  const h=harness(phase,200),denied=vi.fn(),other={...seat,operator_id:'dddddddd-0000-0000-0000-000000000002',handle:'second@example.edu',display_name:'Second fictional operator'}
  const tree=(actor=seat)=><><input aria-label="Outside draft"/><Holds cardId={card} seat={actor} sessionVersion={4} onUnauthorized={denied}/></>
  const v=render(tree());await start();await h.arrived()
  h.state.actor=other;v.rerender(tree(other));await screen.findByLabelText(labels.audience_discharge[2])
  h.state.actor={...seat};v.rerender(tree());const final=await fresh()
  const outside=screen.getByLabelText('Outside draft');fireEvent.change(outside,{target:{value:'Preserve outside text'}});outside.focus()
  await h.finish();expect(h.decoder).toHaveBeenCalledTimes(phase==='headers'?0:1)
  expect(final.disabled).toBe(false);expect(final.isConnected).toBe(true);expect(document.activeElement).toBe(outside)
  expect((outside as HTMLInputElement).value).toBe('Preserve outside text');expect(denied).not.toHaveBeenCalled()
  expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull();expect(h.state.finals).toBe(0)
 })
 it(`complete component unmount fences ${phase} response from a replacement mounted for the identical identity`,async()=>{
  const h=harness(phase,phase==='headers'?401:409),denied=vi.fn()
  const v=render(<Holds cardId={card} seat={seat} onUnauthorized={denied}/>);await start();await h.arrived();v.unmount()
  render(<Holds cardId={card} seat={seat} onUnauthorized={denied}/>);const final=await fresh();final.focus()
  await h.finish();expect(h.decoder).toHaveBeenCalledTimes(phase==='headers'?0:1)
  expect(denied).not.toHaveBeenCalled();expect(final.isConnected).toBe(true);expect(final.disabled).toBe(false);expect(document.activeElement).toBe(final)
  expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull();expect(h.state.finals).toBe(0)
 })
}
for(const focus of ['owned','outside'] as const)it(`cancelled current401 still revokes before body and respects ${focus} focus`,async()=>{
 const h=harness('headers',401),denied=vi.fn()
 render(<><input aria-label="Outside draft"/><Holds cardId={card} seat={seat} onUnauthorized={denied}/></>)
 await start();fireEvent.click(screen.getByRole('button',{name:'Cancel review'}));const final=await fresh()
 const outside=screen.getByLabelText('Outside draft');fireEvent.change(outside,{target:{value:'Private outside draft'}})
 if(focus==='owned')final.focus();else outside.focus()
 await h.finish();expect(denied).toHaveBeenCalledTimes(1);expect(h.decoder).not.toHaveBeenCalled()
 expect(final.isConnected).toBe(false);expect(screen.queryByLabelText(labels.audience_discharge[2])).toBeNull()
 expect(document.body.textContent).not.toContain(NEW);expect(document.body.textContent).not.toContain(OLD)
 const admission=screen.getByRole('status');expect(admission.textContent).toContain('a verified operator identity is required')
 expect(document.activeElement).toBe(focus==='owned'?admission:outside)
 fireEvent.click(final);expect(h.state.finals).toBe(0)
})
it('old401 in the same identity but new session generation cannot revoke the fresh authority',async()=>{
 const h=harness('headers',401),denied=vi.fn()
 const v=render(<Holds cardId={card} seat={seat} sessionVersion={1} onUnauthorized={denied}/>);await start()
 v.rerender(<Holds cardId={card} seat={seat} sessionVersion={2} onUnauthorized={denied}/>);const final=await fresh();final.focus()
 await h.finish();expect(denied).not.toHaveBeenCalled();expect(h.decoder).not.toHaveBeenCalled()
 expect(final.disabled).toBe(false);expect(document.activeElement).toBe(final);fireEvent.click(final);expect(h.state.finals).toBe(1)
})
it('late malformed decoded preparation cannot alter newer pending/unknown parent attempt, including readmission latch',async()=>{
 const h=harness('body',200),sent=deferred<Response>();h.state.final=sent.promise
 const v=render(<Holds cardId={card} seat={seat} sessionVersion={1}/>);await start();await h.arrived()
 fireEvent.click(screen.getByRole('button',{name:'Cancel review'}));const final=await fresh();final.focus();fireEvent.click(final)
 await screen.findByText(PENDING);expect(final.isConnected).toBe(false);const record=document.activeElement
 await h.finish();expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull();expect(document.activeElement).toBe(record)
 expect(h.state.finals).toBe(1);await act(async()=>sent.resolve(json({},502)));await screen.findByText(UNKNOWN)
 fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));await waitFor(()=>expect(screen.queryByRole('button',{name:labels.audience_discharge[0]})).toBeNull())
 expect(screen.getByText(UNKNOWN)).toBeTruthy();expect(h.state.finals).toBe(1)
 v.rerender(<Holds cardId={card} seat={seat} sessionVersion={2}/>);await screen.findByText(PRIOR)
 expect(document.body.textContent).not.toContain(NEW);expect(screen.queryByRole('button',{name:labels.audience_discharge[0]})).toBeNull();expect(h.state.finals).toBe(1)
})
