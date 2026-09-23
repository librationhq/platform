import {act,cleanup,fireEvent,render,screen,waitFor,within} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Holds} from '../candidate/web/src/console/Holds'
import {card,seat,holds,proposal,review,receipt,otherTask,at} from '../candidate/web/src/console/holdsReview.fixtures'
import {labels,UNKNOWN} from '../candidate/web/src/console/holdsReview'
import type {Act,HoldsReview} from '../candidate/web/src/console/holdsReview'
afterEach(()=>{cleanup();vi.unstubAllGlobals()})
const json=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status})
function deferred<T>(){let resolve!:(v:T)=>void;const promise=new Promise<T>(r=>{resolve=r});return {promise,resolve}}
function wire(){
  const state={data:structuredClone(holds),actor:{...seat},readStatus:200,hook:null as null|((url:string,init?:RequestInit)=>Response|Promise<Response>|undefined)}
  const snapshots=new Map<string,HoldsReview>()
  const fetcher=vi.fn((url:string,init?:RequestInit):Response|Promise<Response>=>{
    const custom=state.hook?.(url,init);if(custom)return custom
    if(!init?.method)return json(state.data,state.readStatus)
    const op:Act=url.includes('/audiences/')?'audience_discharge':url.includes('/notices/')?'notice_resolve':'stale_resolve'
    const p=proposal(op,JSON.parse(String(init.body)).reason,state.actor,state.data)
    p.targetId=op==='audience_discharge'?state.data.card_id:url.split('/').at(-2)!
    if(op==='audience_discharge')p.audienceIdx=Number(url.split('/').at(-2))
    if(url.endsWith('-review')){const r=review(p);snapshots.set(url.slice(0,-7),r);return json(r)}
    return json(receipt(snapshots.get(url)!))
  });vi.stubGlobal('fetch',fetcher)
  return {state,fetcher,snapshots,finals:()=>fetcher.mock.calls.filter(([u,i])=>i?.method==='POST'&&!u.endsWith('-review')),gets:()=>fetcher.mock.calls.filter(([,i])=>!i?.method)}
}
async function open(op:Act,reason:string){
  const input=(await screen.findAllByLabelText(labels[op][2]))[0]
  fireEvent.change(input,{target:{value:reason}});fireEvent.click(screen.getAllByRole('button',{name:labels[op][0]})[0])
  return screen.findByRole('button',{name:labels[op][1]})
}

it('two-to-one prepared task mismatch, failed recovery and retry preserve exact raw draft and a separate unknown target',async()=>{
  const w=wire(),raw='  Fictional stale account\nSecond line  '
  w.state.data.open_tasks.push({task_id:otherTask,kind:'other fictional task',opened_at:at})
  w.state.hook=url=>url.endsWith('/discharge')?json({},502):undefined
  render(<Holds cardId={card} seat={seat}/>)
  fireEvent.click(await open('audience_discharge','Unknown sibling reason'));await screen.findByText(UNKNOWN)
  const input=screen.getAllByLabelText(labels.stale_resolve[2])[0]
  fireEvent.change(input,{target:{value:raw}});w.state.data=structuredClone(holds)
  fireEvent.click(screen.getAllByRole('button',{name:labels.stale_resolve[0]})[0])
  const recovery=await screen.findByRole('button',{name:'Reload holds for a new review'})
  expect(w.gets()).toHaveLength(1);expect(w.finals()).toHaveLength(1)
  expect(screen.queryByRole('button',{name:labels.stale_resolve[1]})).toBeNull()
  w.state.readStatus=503;recovery.focus();fireEvent.click(recovery)
  await screen.findByText('what holds this card open could not be read')
  const reload=screen.getByRole('button',{name:'Reload holds'});expect(document.activeElement).toBe(reload)
  expect(screen.getByText(UNKNOWN)).toBeTruthy()
  w.state.readStatus=200;fireEvent.click(reload)
  const restored=await screen.findByLabelText(labels.stale_resolve[2]);expect((restored as HTMLTextAreaElement).value).toBe(raw)
  expect(screen.queryByRole('button',{name:labels.audience_discharge[0]})).toBeNull()
  fireEvent.click(screen.getByRole('button',{name:labels.stale_resolve[0]}));const final=await screen.findByRole('button',{name:labels.stale_resolve[1]})
  const reviewRegion=screen.getByRole('region',{name:labels.stale_resolve[0]})
  expect(within(reviewRegion).getByText('Open tasks in this review').nextElementSibling?.children).toHaveLength(1)
  expect(w.gets()).toHaveLength(3);expect(w.finals()).toHaveLength(1)
  fireEvent.click(final);await screen.findByText('The escalation task was recorded as resolved.')
  expect(w.finals()).toHaveLength(2)
  expect(JSON.parse(String(w.finals()[1][1]?.body)).reason).toBe(raw)
  expect(screen.getByText(UNKNOWN)).toBeTruthy()
})

it('an old generation preparation409 cannot impose reload on the new identity draft',async()=>{
  const w=wire(),old=deferred<Response>(),denied=vi.fn()
  w.state.hook=url=>url.endsWith('/discharge-review')?old.promise:undefined
  const view=render(<Holds cardId={card} seat={seat} sessionVersion={1} onUnauthorized={denied}/>)
  const original=await screen.findByLabelText(labels.audience_discharge[2])
  fireEvent.change(original,{target:{value:'Old identity reason'}});fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}))
  view.rerender(<Holds cardId={card} seat={seat} sessionVersion={2} onUnauthorized={denied}/>)
  const fresh=await screen.findByLabelText(labels.audience_discharge[2]);fireEvent.change(fresh,{target:{value:'New identity draft'}});fresh.focus()
  await act(async()=>old.resolve(json({detail:'Old review is stale'},409)))
  expect(screen.queryByRole('button',{name:'Reload holds for a new review'})).toBeNull()
  expect((screen.getByRole('button',{name:labels.audience_discharge[0]}) as HTMLButtonElement).disabled).toBe(false)
  expect(document.activeElement).toBe(fresh);expect((fresh as HTMLInputElement).value).toBe('New identity draft')
  expect(denied).not.toHaveBeenCalled();expect(w.finals()).toHaveLength(0)
})

it('out-of-order explicit recovery reads accept only the latest target set and never automatically retry',async()=>{
  const w=wire(),first=deferred<Response>(),second=deferred<Response>();let recoveryReads=0
  w.state.data.open_tasks.push({task_id:otherTask,kind:'other fictional task',opened_at:at})
  const obsolete=structuredClone(w.state.data)
  w.state.hook=url=>url.endsWith('/resolve')?json({detail:'Task set changed'},409):undefined
  render(<Holds cardId={card} seat={seat}/>)
  fireEvent.click(await open('stale_resolve','Retained recovery reason'))
  const recovery=await screen.findByRole('button',{name:'Reload holds for a new review'})
  w.state.data=structuredClone(holds)
  w.state.hook=(url,init)=>!init?.method?(++recoveryReads===1?first.promise:second.promise):url.endsWith('/resolve')?json({detail:'Task set changed'},409):undefined
  recovery.focus();fireEvent.click(recovery);await waitFor(()=>expect(recoveryReads).toBe(1))
  fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));await waitFor(()=>expect(recoveryReads).toBe(2))
  const outside=document.createElement('input');outside.setAttribute('aria-label','Controlled outside input');document.body.appendChild(outside);outside.focus()
  try{
    await act(async()=>second.resolve(json(w.state.data)))
    await screen.findByLabelText(labels.stale_resolve[2])
    await act(async()=>first.resolve(json(obsolete)))
    expect(screen.getAllByLabelText(labels.stale_resolve[2])).toHaveLength(1)
    expect(screen.queryByText('other fictional task')).toBeNull()
    expect(document.activeElement).toBe(outside)
    expect(w.finals()).toHaveLength(1)
    fireEvent.click(screen.getByRole('button',{name:labels.stale_resolve[0]}))
    await screen.findByRole('button',{name:labels.stale_resolve[1]})
    expect(w.finals()).toHaveLength(1)
  }finally{outside.remove()}
})
