import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Holds} from '../candidate/web/src/console/Holds'
import {card,seat,holds,proposal,review} from '../candidate/web/src/console/holdsReview.fixtures'
afterEach(()=>{cleanup();vi.unstubAllGlobals()})
const json=(v:unknown)=>new Response(JSON.stringify(v),{status:200})
function deferred<T>(){let resolve!:(v:T)=>void;const promise=new Promise<T>(r=>{resolve=r});return {resolve,promise}}
for(const outside of [false,true])it(`successful target removal ${outside?'preserves an outside draft':'restores focus after removing the owned review'}`,async()=>{
  const next=deferred<Response>();let gets=0
  const fetcher=vi.fn((url:string,init?:RequestInit)=>{
    if(!init?.method)return ++gets===1?Promise.resolve(json(holds)):next.promise
    if(url.endsWith('/discharge-review'))return Promise.resolve(json(review(proposal('audience_discharge',JSON.parse(String(init.body)).reason))))
    throw Error('Unexpected final request')
  });vi.stubGlobal('fetch',fetcher)
  render(<><Holds cardId={card} seat={seat}/><input aria-label="Outside draft" defaultValue="Keep this draft"/></>)
  const input=await screen.findByLabelText('Why this obligation is being discharged, in your words')
  fireEvent.change(input,{target:{value:'Fictional discharge account'}})
  fireEvent.click(screen.getByRole('button',{name:'Review obligation discharge'}))
  const final=await screen.findByRole('button',{name:'Discharge this obligation'})
  const reload=screen.getByRole('button',{name:'Reload holds'})
  fireEvent.click(reload)
  await waitFor(()=>expect(gets).toBe(2))
  const owned=outside?screen.getByLabelText('Outside draft'):final
  owned.focus();expect(document.activeElement).toBe(owned)
  await act(async()=>next.resolve(json({...holds,unserved:[]})))
  expect(final.isConnected).toBe(false)
  expect(screen.queryByRole('button',{name:'Discharge this obligation'})).toBeNull()
  fireEvent.click(final)
  expect(fetcher.mock.calls.filter(([,init])=>init?.method==='POST')).toHaveLength(1)
  expect((screen.getByLabelText('Outside draft') as HTMLInputElement).value).toBe('Keep this draft')
  expect(document.activeElement).toBe(outside?owned:reload)
})
