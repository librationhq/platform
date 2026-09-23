import {act,cleanup,fireEvent,render,screen,within} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {Holds} from '../candidate/web/src/console/Holds'
import {card,seat,holds,proposal,review,receipt} from '../candidate/web/src/console/holdsReview.fixtures'
import {labels,UNKNOWN,PRIOR,parseHolds,parseReview,parseResult,recordedActor} from '../candidate/web/src/console/holdsReview'
import type {Act,HoldsReview,Proposal} from '../candidate/web/src/console/holdsReview'
afterEach(()=>{cleanup();vi.unstubAllGlobals()})
const json=(v:unknown,status=200)=>new Response(JSON.stringify(v),{status})
function deferred<T>(){let resolve!:(v:T)=>void;const promise=new Promise<T>(r=>{resolve=r});return {resolve,promise}}
function wire(){
  const state={data:structuredClone(holds),actor:{...seat},hook:null as null|((url:string,init?:RequestInit)=>Response|Promise<Response>|undefined)}
  const prepared=new Map<string,HoldsReview>()
  const fetcher=vi.fn((url:string,init?:RequestInit):Response|Promise<Response>=>{
    const custom=state.hook?.(url,init);if(custom)return custom
    if(!init?.method)return json(state.data)
    const operation:Act=url.includes('/audiences/')?'audience_discharge':url.includes('/notices/')?'notice_resolve':'stale_resolve'
    const p:Proposal=proposal(operation,JSON.parse(String(init.body)).reason,state.actor,state.data)
    p.targetId=operation==='audience_discharge'?state.data.card_id:url.split('/').at(-2)!
    if(operation==='audience_discharge')p.audienceIdx=Number(url.split('/').at(-2))
    if(url.endsWith('-review')){const r=review(p);prepared.set(url.slice(0,-7),r);return json(r)}
    return json(receipt(prepared.get(url)!))
  });vi.stubGlobal('fetch',fetcher)
  return {state,prepared,fetcher,finals:()=>fetcher.mock.calls.filter(([url,init])=>init?.method==='POST'&&!url.endsWith('-review')),gets:()=>fetcher.mock.calls.filter(([,init])=>!init?.method)}
}
async function open(operation:Act,reason='  Fictional raw account  ',scope:HTMLElement=document.body){
  const root=within(scope)
  const input=await root.findByLabelText(labels[operation][2]);fireEvent.change(input,{target:{value:reason}})
  fireEvent.click(root.getByRole('button',{name:labels[operation][0]}))
  return root.findByRole('button',{name:labels[operation][1]})
}
function sign(b:HTMLElement){b.focus();fireEvent.click(b)}

it('rejects wrong-card guarded 200 before any row, reason input or action appears',async()=>{
  const w=wire();w.state.data={...holds,card_id:'aaaaaaaa-0000-0000-0000-000000000099',open_tasks:[{...holds.open_tasks[0],kind:'Wrong-card private kind'}]}
  expect(parseHolds(w.state.data,card)).toBeNull()
  render(<Holds cardId={card} seat={seat}/>);
  await screen.findByText('what holds this card open could not be read')
  expect(screen.queryByText('Wrong-card private kind')).toBeNull()
  expect(screen.queryByRole('button',{name:/Review (obligation|notice|escalation)/})).toBeNull()
  expect(w.finals()).toHaveLength(0)
})

it('different audience targets can be pending together; a sibling receipt and empty reads do not reconcile the lost target',async()=>{
  const w=wire(),first=deferred<Response>(),second=deferred<Response>()
  w.state.data={...holds,unserved:[...holds.unserved,{audience_idx:2,status:'unserved'}]}
  w.state.hook=(url,init)=>init?.method==='POST'&&!url.endsWith('-review')?(url.includes('/-1/')?first.promise:second.promise):undefined
  render(<Holds cardId={card.toUpperCase()} seat={seat}/>)
  const rowOne=(await screen.findByText('audience -1')).parentElement!
  sign(await open('audience_discharge','First private reason',rowOne))
  const rowTwo=screen.getByText('audience 2').parentElement!
  sign(await open('audience_discharge','Second reason',rowTwo))
  expect(w.finals()).toHaveLength(2)
  expect(w.finals().map(([,init])=>JSON.parse(String(init?.body)).reason)).toEqual(['First private reason','Second reason'])
  w.state.data={...w.state.data,unserved:[]}
  const secondReview=[...w.prepared.values()].find(r=>r.act==='audience_discharge'&&r.target.audience.audience_idx===2)!
  await act(async()=>second.resolve(json(receipt(secondReview))))
  await screen.findByText('The obligation discharge was recorded.')
  await act(async()=>first.resolve(json({detail:'Unknown transport result'},502)))
  expect(screen.getByText(UNKNOWN)).toBeTruthy()
  w.state.data={...w.state.data,unserved:[...holds.unserved,{audience_idx:2,status:'unserved'}]}
  fireEvent.click(screen.getByRole('button',{name:'Reload holds'}))
  await screen.findByText('audience -1')
  expect(screen.queryByRole('button',{name:labels.audience_discharge[0]})).toBeNull()
  expect(w.finals()).toHaveLength(2)
})

it('same actor in a new generation keeps the latch but an old final401 cannot revoke, reread or clear the new draft',async()=>{
  const w=wire(),pending=deferred<Response>(),body=deferred<unknown>(),onUnauthorized=vi.fn()
  w.state.hook=(url,init)=>init?.method==='POST'&&url.endsWith('/resolve')?pending.promise:undefined
  const view=render(<Holds cardId={card} seat={seat} sessionVersion={1} onUnauthorized={onUnauthorized}/>)
  sign(await open('notice_resolve','Old private notice reason'))
  view.rerender(<Holds cardId={card} seat={seat} sessionVersion={2} onUnauthorized={onUnauthorized}/>)
  const fresh=await screen.findByLabelText(labels.stale_resolve[2]);fireEvent.change(fresh,{target:{value:'New task draft'}});fresh.focus()
  const reads=w.gets().length
  await act(async()=>pending.resolve({status:401,json:()=>body.promise} as Response))
  expect(onUnauthorized).not.toHaveBeenCalled()
  expect(screen.getByText(PRIOR)).toBeTruthy()
  expect(screen.queryByRole('button',{name:labels.notice_resolve[0]})).toBeNull()
  expect(screen.queryByText('Old private notice reason')).toBeNull()
  await act(async()=>body.resolve({detail:'Old cookie rejected'}))
  expect(w.gets()).toHaveLength(reads)
  expect(onUnauthorized).not.toHaveBeenCalled()
  expect(document.activeElement).toBe(fresh)
  expect((fresh as HTMLTextAreaElement).value).toBe('New task draft')
  // A recognized refusal settles the old attempt. It may allow a fresh review;
  // it must not revoke this generation or issue another final on its own.
  expect(screen.getByRole('button',{name:labels.notice_resolve[0]})).toBeTruthy()
  expect((screen.getByLabelText(labels.notice_resolve[2]) as HTMLInputElement).value).toBe('')
  expect(w.finals()).toHaveLength(1)
})

it('current preparation401 removes an already-open sibling final before a delayed body arrives',async()=>{
  const w=wire(),pending=deferred<Response>(),body=deferred<unknown>(),onUnauthorized=vi.fn()
  render(<Holds cardId={card} seat={seat} onUnauthorized={onUnauthorized}/>)
  const sibling=await open('notice_resolve','Sibling private reason')
  w.state.hook=url=>url.endsWith('/discharge-review')?pending.promise:undefined
  const input=screen.getByLabelText(labels.audience_discharge[2]);fireEvent.change(input,{target:{value:'Expiring attempt'}})
  fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}));sibling.focus()
  await act(async()=>pending.resolve({status:401,json:()=>body.promise} as Response))
  expect(onUnauthorized).toHaveBeenCalledTimes(1)
  expect(sibling.isConnected).toBe(false)
  expect(screen.queryByText('Sibling private reason')).toBeNull()
  fireEvent.click(sibling);expect(w.finals()).toHaveLength(0)
  expect(document.activeElement?.textContent).toContain('a verified operator identity is required to read this record')
  await act(async()=>body.resolve({detail:'Expired current session'}))
  expect(screen.queryByRole('button',{name:labels.notice_resolve[1]})).toBeNull()
})

it('a valid-shaped notice receipt delivered under unlisted201 remains unknown and cannot unlock retry',async()=>{
  const w=wire();w.state.hook=(url,init)=>init?.method==='POST'&&url.endsWith('/resolve')?json(receipt(w.prepared.get(url)!),201):undefined
  render(<Holds cardId={card} seat={seat}/>);sign(await open('notice_resolve'))
  await screen.findByText(UNKNOWN)
  expect(screen.queryByText('The notice ending was recorded.')).toBeNull()
  expect(screen.queryByRole('button',{name:labels.notice_resolve[0]})).toBeNull()
  expect(w.finals()).toHaveLength(1);expect(w.gets()).toHaveLength(1)
})

it('stale multiline and BOM raw reasons reach both operations without Python or JS trimming',async()=>{
  const w=wire(),raw='\ufeff  Fictional first line\nSecond line\u0085'
  render(<Holds cardId={card} seat={seat}/>);sign(await open('stale_resolve',raw))
  await screen.findByText('The escalation task was recorded as resolved.')
  expect(w.fetcher.mock.calls.filter(([,init])=>init?.method==='POST').map(([,init])=>JSON.parse(String(init?.body)).reason)).toEqual([raw,raw])
})

it('review task times preserve exact microseconds while accepting an equivalent instant spelling',()=>{
  const p=proposal('stale_resolve'),r=review(p)
  if(r.act!=='stale_resolve')throw Error('Wrong fixture')
  r.target.open_tasks[0].opened_at='2026-09-14T11:00:00.123456+01:00'
  r.target.task.opened_at='2026-09-14T10:00:00.123456Z'
  expect(parseReview(r,p)).toBeTruthy()
  r.target.open_tasks[0].opened_at='2026-09-14T11:00:00.123457+01:00'
  r.target.task.opened_at='2026-09-14T10:00:00.123457Z'
  expect(()=>parseReview(r,p)).toThrow()
})

for(const operation of ['audience_discharge','notice_resolve','stale_resolve'] as Act[])it(`${operation} final rejects an exact-looking result with a substituted raw reason or actor`,()=>{
  const r=review(proposal(operation)),valid=receipt(r)
  expect(parseResult(valid,r)).toBeTruthy()
  expect(parseResult({...valid,reason:r.proposal.reason.trim()},r)).toBeNull()
  expect(parseResult({...valid,[operation==='audience_discharge'?'discharged_by':'resolved_by']:'other@example.edu'},r)).toBeNull()
})

it('actor stripping is a validated stored representation only; NEL strips and BOM survives',()=>{
  for(const edge of ['\u0085','\ufeff']){
    const p=proposal('audience_discharge');p.actor.handle=edge+seat.handle+edge
    const r=parseReview(review(p),p),raw=receipt(r),stored=recordedActor(p.actor.handle)
    expect(stored).toBe(edge==='\u0085'?seat.handle:p.actor.handle)
    expect(parseResult({...raw,discharged_by:stored},r)).toBeTruthy()
    expect(r.actor.handle).toBe(p.actor.handle)
    expect(parseResult({...raw,discharged_by:edge==='\u0085'?p.actor.handle:seat.handle},r)).toBeNull()
  }
})

for(const outcome of ['unknown','completed'] as const)it(`diagnostic: retained ${outcome} request uses unqualified current/resulting state labels`,async()=>{
  const w=wire()
  w.state.hook=(url,init)=>init?.method==='POST'&&!url.endsWith('-review')?(outcome==='unknown'?json({},502):json(receipt(w.prepared.get(url)!))):undefined
  render(<Holds cardId={card} seat={seat}/>);const final=await open('audience_discharge')
  w.state.data={...holds,unserved:[]};sign(final)
  const message=await screen.findByText(outcome==='unknown'?UNKNOWN:'The obligation discharge was recorded.')
  const retained=message.closest('[role="status"]')! as HTMLElement
  const before=within(retained).getByText('Current obligation status').parentElement!
  const after=within(retained).getByText('Resulting obligation status').parentElement!
  expect(within(before).getByText('unserved')).toBeTruthy()
  expect(within(after).getByText('discharged')).toBeTruthy()
  expect(retained.textContent).not.toMatch(/Facts reviewed before|Proposed resulting/)
  expect(w.finals()).toHaveLength(1)
})
