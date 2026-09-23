import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Holds} from './Holds'
import {card,seat,holds,proposal,review,receipt} from './holdsReview.fixtures'
import {labels,UNKNOWN,PENDING,CHANGED} from './holdsReview'
import type {Act,HoldsReview} from './holdsReview'
const json=(v:unknown,status=200)=>new Response(JSON.stringify(v),{status})
function deferred<T>(){let resolve!:(v:T)=>void;const promise=new Promise<T>(r=>{resolve=r});return {promise,resolve}}
afterEach(()=>{cleanup();vi.unstubAllGlobals()})
const OLD='  First raw proposal  ',NEW='  New raw proposal  '
function wire(operation:Act,first:Promise<Response>|Response){
 const state={prepares:0,finals:0,last:null as HoldsReview|null,final:null as Promise<Response>|null}
 const fetcher=vi.fn((url:string,init?:RequestInit)=>{
  if(!init?.method)return Promise.resolve(json(holds))
  if(url.endsWith('-review')){
   state.prepares++;if(state.prepares===1)return Promise.resolve(first)
   state.last=review(proposal(operation,JSON.parse(String(init.body)).reason));return Promise.resolve(json(state.last))
  }
  state.finals++;return state.final??Promise.resolve(json(receipt(state.last!)))
 });vi.stubGlobal('fetch',fetcher);return {state,fetcher}
}
async function pending(operation:Act){
 const field=await screen.findByLabelText(labels[operation][2]);fireEvent.change(field,{target:{value:OLD}})
 fireEvent.click(screen.getByRole('button',{name:labels[operation][0]}));await screen.findByRole('button',{name:'Cancel review'});return field
}
async function replace(operation:Act,field:HTMLElement){
 fireEvent.click(screen.getByRole('button',{name:'Cancel review'}));fireEvent.change(field,{target:{value:NEW}})
 fireEvent.click(screen.getByRole('button',{name:labels[operation][0]}));return await screen.findByRole('button',{name:labels[operation][1]}) as HTMLButtonElement
}
for(const operation of ['audience_discharge','notice_resolve','stale_resolve'] as Act[]){
 for(const kind of ['404','409','malformed200'] as const)it(`${operation} cancelled ${kind} cannot mutate its replacement review`,async()=>{
  const old=deferred<Response>(),w=wire(operation,old.promise);render(<Holds cardId={card} seat={seat}/>);
  const field=await pending(operation),final=await replace(operation,field);final.focus()
  const body=vi.fn(async()=>kind==='malformed200'?{}:{detail:'Cancelled preparation response'})
  await act(async()=>old.resolve({status:kind==='malformed200'?200:Number(kind),json:body} as unknown as Response))
  expect(body).not.toHaveBeenCalled();expect(final.disabled).toBe(false);expect(final.isConnected).toBe(true);expect(document.activeElement).toBe(final)
  expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull();expect(w.state.finals).toBe(0)
  fireEvent.click(final);expect(w.state.finals).toBe(1)
  const last=w.fetcher.mock.calls.at(-1)![1];expect(JSON.parse(String(last?.body)).reason).toBe(NEW)
 })
 it(`${operation} cancellation during old409 body decoding fences the late recovery write`,async()=>{
  const body=deferred<unknown>(),readBody=vi.fn(()=>body.promise),w=wire(operation,{status:409,json:readBody} as unknown as Response)
  render(<Holds cardId={card} seat={seat}/>);const field=await pending(operation);await waitFor(()=>expect(readBody).toHaveBeenCalledTimes(1))
  const final=await replace(operation,field);final.focus();await act(async()=>body.resolve({detail:'Old body finished after cancellation'}))
  expect(final.disabled).toBe(false);expect(document.activeElement).toBe(final);expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull();expect(w.state.finals).toBe(0)
 })
 it(`${operation} draft A→B→A cannot restore ownership to the first preparation`,async()=>{
  const old=deferred<Response>(),w=wire(operation,old.promise);render(<Holds cardId={card} seat={seat}/>);const field=await pending(operation)
  fireEvent.change(field,{target:{value:NEW}});fireEvent.change(field,{target:{value:OLD}})
  await act(async()=>old.resolve(json({detail:'First draft failed'},409)))
  expect(screen.getByText(CHANGED)).toBeTruthy();expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull()
  expect((field as HTMLInputElement).value).toBe(OLD);fireEvent.click(screen.getByRole('button',{name:labels[operation][0]}))
  const final=await screen.findByRole('button',{name:labels[operation][1]}) as HTMLButtonElement;expect(final.disabled).toBe(false);expect(w.state.finals).toBe(0)
 })
}
it('an old cancelled preparation cannot affect a newer pending/unknown final after editor unmount',async()=>{
 const old=deferred<Response>(),last=deferred<Response>(),w=wire('audience_discharge',old.promise);w.state.final=last.promise
 render(<Holds cardId={card} seat={seat}/>);const field=await pending('audience_discharge'),final=await replace('audience_discharge',field)
 fireEvent.click(final);await screen.findByText(PENDING);await act(async()=>old.resolve(json({detail:'Old preparation failed'},409)))
 expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull();expect(screen.getByText(PENDING)).toBeTruthy()
 await act(async()=>last.resolve(json({},502)));await screen.findByText(UNKNOWN)
 fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));expect(w.state.finals).toBe(1);expect(screen.queryByRole('button',{name:labels.audience_discharge[0]})).toBeNull()
})
it('cancelling preparation does not suppress a same-visit401 session revocation',async()=>{
 const old=deferred<Response>(),w=wire('audience_discharge',old.promise),revoked=vi.fn()
 render(<Holds cardId={card} seat={seat} onUnauthorized={revoked}/>);const field=await pending('audience_discharge');await replace('audience_discharge',field)
 const body=vi.fn(async()=>({detail:'Session expired'}));await act(async()=>old.resolve({status:401,json:body} as unknown as Response))
 expect(revoked).toHaveBeenCalledTimes(1);expect(body).not.toHaveBeenCalled();expect(screen.queryByRole('button',{name:labels.audience_discharge[1]})).toBeNull();expect(w.state.finals).toBe(0)
})
