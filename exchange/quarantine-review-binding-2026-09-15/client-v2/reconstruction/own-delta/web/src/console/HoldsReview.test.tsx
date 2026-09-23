import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { Holds } from './Holds'

import { card,seat,holds,proposal,review,receipt } from './holdsReview.fixtures'
import { labels,UNKNOWN,PRIOR,PENDING } from './holdsReview'
import type { Act,CardHolds,HoldsReview,Proposal,Seat } from './holdsReview'
import { act,within } from '@testing-library/react'
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers:{'Content-Type':'application/json'} })
afterEach(() => { cleanup(); vi.unstubAllGlobals() })
describe('three Holds untimed consumers', () => {
  for (const label of ['Review obligation discharge','Review notice ending','Review escalation resolution']) {
    it(`offers a separate native ${label} control without a timer`, async () => {
      const fetcher=vi.fn().mockResolvedValue(json(holds)); vi.stubGlobal('fetch',fetcher)
      render(<Holds cardId={card} seat={seat}/>);
      await screen.findByText('no_update')
      const button=screen.getByRole('button',{name:label})
      const input=button.parentElement!.querySelector('input,textarea')!
      fireEvent.change(input,{target:{value:'Observed reason'}})
      expect(button.getAttribute('disabled')).toBeNull()
      fireEvent.pointerDown(button)
      expect(fetcher).toHaveBeenCalledTimes(1)
    })
  }
})
function deferred<T>() {let resolve!:(value:T)=>void;const promise=new Promise<T>(r=>{resolve=r});return {promise,resolve}}
function fixture() {
  const state={data:structuredClone(holds),actor:{...seat},read:null as (()=>Response|Promise<Response>)|null,
    prepare:null as ((p:Proposal)=>Response|Promise<Response>)|null,final:null as ((r:HoldsReview)=>Response|Promise<Response>)|null}
  const snapshots=new Map<string,HoldsReview>()
  const fetcher=vi.fn((url:string,init?:RequestInit):Response|Promise<Response>=>{
    if(!init?.method)return state.read?state.read():json(state.data)
    const reason=JSON.parse(String(init.body)).reason as string
    const operation:Act=url.includes('/audiences/')?'audience_discharge':url.includes('/notices/')?'notice_resolve':'stale_resolve'
    const p=proposal(operation,reason,state.actor,state.data)
    if(operation==='audience_discharge') {p.targetId=state.data.card_id;p.audienceIdx=Number(/audiences\/(-?\d+)/.exec(url)![1])}
    if(url.endsWith('-review')) {const r=review(p);snapshots.set(url.slice(0,-7),r);return state.prepare?state.prepare(p):json(r)}
    const r=snapshots.get(url);if(!r)throw Error('Final without review')
    return state.final?state.final(r):json(receipt(r))
  })
  vi.stubGlobal('fetch',fetcher)
  return {state,fetcher,snapshots,finalCalls:()=>fetcher.mock.calls.filter(([url,init])=>init?.method==='POST'&&!url.endsWith('-review'))}
}
async function openReview(operation:Act,reason='  Observed reason  ') {
  const input=await screen.findByLabelText(labels[operation][2])
  fireEvent.change(input,{target:{value:reason}})
  fireEvent.click(screen.getByRole('button',{name:labels[operation][0]}))
  const button=await screen.findByRole('button',{name:labels[operation][1]})
  return {input,button}
}
function sign(button:HTMLElement){button.focus();fireEvent.click(button)}
const empty:CardHolds={...holds,unserved:[],in_flight:[],open_tasks:[]}
describe('Holds retained attempts and origin ownership',()=>{
  for(const operation of ['audience_discharge','notice_resolve','stale_resolve'] as Act[]) {
    it(`${operation} sends raw review then separate exact final once and displays actual receipt`,async()=>{
      const f=fixture();render(<Holds cardId={card} seat={seat}/>);
      const {button}=await openReview(operation,'  Exact raw reason  ')
      expect(f.finalCalls()).toHaveLength(0)
      expect(document.activeElement?.tagName).toBe('H3')
      sign(button);fireEvent.click(button)
      await screen.findByText(operation==='stale_resolve'?'The escalation task was recorded as resolved.':operation==='notice_resolve'?'The notice ending was recorded.':'The obligation discharge was recorded.')
      expect(f.finalCalls()).toHaveLength(1)
      expect(JSON.parse(String(f.finalCalls()[0][1]?.body))).toEqual({reason:'  Exact raw reason  ',review_commitment:'a'.repeat(64)})
      expect(screen.getByText(operation==='stale_resolve'?'Task record reference':'Staging record reference')).toBeTruthy()
      expect(screen.queryByRole('button',{name:labels[operation][0]})).toBeNull()
    })
  }
  it('Back to edit and Cancel review preserve the raw draft and move no final request',async()=>{
    const f=fixture();render(<Holds cardId={card} seat={seat}/>);const {input}=await openReview('audience_discharge')
    fireEvent.click(screen.getByRole('button',{name:'Back to edit'}));expect((input as HTMLInputElement).value).toBe('  Observed reason  ')
    expect(document.activeElement).toBe(screen.getByRole('button',{name:'Review obligation discharge'}))
    fireEvent.click(screen.getByRole('button',{name:'Review obligation discharge'}));await screen.findByRole('button',{name:'Discharge this obligation'})
    fireEvent.click(screen.getByRole('button',{name:'Cancel review'}));expect((input as HTMLInputElement).value).toBe('  Observed reason  ')
    expect(f.finalCalls()).toHaveLength(0)
  })
  it('cancels a pending review without accepting its late snapshot or stealing fresh focus',async()=>{
    const f=fixture(),d=deferred<Response>();f.state.prepare=()=>d.promise
    render(<><Holds cardId={card} seat={seat}/><input aria-label="Outside draft"/></>)
    const input=await screen.findByLabelText(labels.audience_discharge[2]);fireEvent.change(input,{target:{value:'First reason'}})
    fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}));fireEvent.click(await screen.findByRole('button',{name:'Cancel review'}))
    const outside=screen.getByLabelText('Outside draft');outside.focus()
    await act(async()=>d.resolve(json(review(proposal('audience_discharge','First reason')))))
    expect(screen.queryByRole('button',{name:labels.audience_discharge[1]})).toBeNull();expect(document.activeElement).toBe(outside);expect(f.finalCalls()).toHaveLength(0)
  })
  it('invalidates a reviewed target on a successful read that removes it',async()=>{
    const f=fixture();render(<Holds cardId={card} seat={seat}/>);const {button}=await openReview('audience_discharge')
    f.state.data={...holds,unserved:[]};fireEvent.click(screen.getByRole('button',{name:'Reload holds'}))
    await waitFor(()=>expect(screen.queryByRole('button',{name:'Discharge this obligation'})).toBeNull())
    fireEvent.click(button);expect(f.finalCalls()).toHaveLength(0)
    f.state.data=structuredClone(holds);fireEvent.click(screen.getByRole('button',{name:'Reload holds'}))
    expect((await screen.findByLabelText(labels.audience_discharge[2]) as HTMLInputElement).value).toBe('')
  })
  it('keeps pending then unknown after a sibling succeeds and rereads away the first target',async()=>{
    const f=fixture(),lost=deferred<Response>();f.state.final=r=>r.act==='audience_discharge'?lost.promise:json(receipt(r))
    render(<Holds cardId={card} seat={seat}/>);sign((await openReview('audience_discharge','Private first reason')).button)
    await screen.findByText(PENDING)
    f.state.data={...holds,unserved:[],in_flight:[]}
    sign((await openReview('notice_resolve','Sibling reason')).button)
    await screen.findByText('The notice ending was recorded.')
    expect(screen.getByText(PENDING)).toBeTruthy()
    await act(async()=>lost.resolve(json({detail:'Transport did not carry the result'},502)))
    expect(screen.getByText(UNKNOWN)).toBeTruthy();expect(screen.getAllByText('Private first reason').length).toBeGreaterThan(0)
    expect(screen.queryByRole('button',{name:'Review obligation discharge'})).toBeNull();expect(f.finalCalls()).toHaveLength(2)
  })
  it('unknown survives failed reads and empty reads without interpreting removal as success',async()=>{
    const f=fixture();f.state.final=()=>json({detail:'Lost result'},502);render(<Holds cardId={card} seat={seat}/>);
    sign((await openReview('audience_discharge')).button);await screen.findByText(UNKNOWN)
    f.state.read=()=>json({detail:'Read failed'},503);fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));await screen.findByText('what holds this card open could not be read')
    expect(screen.getByText(UNKNOWN)).toBeTruthy()
    f.state.read=()=>json(empty);fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));await screen.findByText(/This read does not establish the outcome/)
    expect(screen.getByText(UNKNOWN)).toBeTruthy();expect(screen.queryByText('The obligation discharge was recorded.')).toBeNull();expect(f.finalCalls()).toHaveLength(1)
  })
  for(const response of ['malformed200','wrong200','html409','empty422','unlisted403'])it(`keeps ${response} unknown and locked`,async()=>{
    const f=fixture();f.state.final=r=>response==='malformed200'?json({}):response==='wrong200'?json({...receipt(r),discharged_by:'different'}):response==='html409'?new Response('proxy refused',{status:409}):response==='empty422'?json({detail:[]},422):json({detail:'Forbidden'},403)
    render(<Holds cardId={card} seat={seat}/>);sign((await openReview('audience_discharge')).button);await screen.findByText(UNKNOWN)
    fireEvent.click(screen.getByRole('button',{name:'Reload holds'}));await waitFor(()=>expect(f.fetcher.mock.calls.filter(([,i])=>!i?.method).length).toBe(2))
    expect(screen.queryByRole('button',{name:'Review obligation discharge'})).toBeNull();expect(f.finalCalls()).toHaveLength(1)
  })
  it('a witnessed refusal permits only a newly prepared review and keeps the unfinished reason',async()=>{
    const f=fixture();f.state.final=()=>json({detail:'The reviewed state changed.'},409);render(<Holds cardId={card} seat={seat}/>);
    const {button}=await openReview('audience_discharge','Retained refusal draft');sign(button);await screen.findByText('The reviewed state changed.')
    expect((screen.getByLabelText(labels.audience_discharge[2]) as HTMLInputElement).value).toBe('Retained refusal draft')
    fireEvent.click(button);expect(f.finalCalls()).toHaveLength(1)
    fireEvent.click(screen.getByRole('button',{name:'Reload holds for a new review'}));await waitFor(()=>expect((screen.getByRole('button',{name:labels.audience_discharge[0]}) as HTMLButtonElement).disabled).toBe(false))
    fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}));await screen.findByRole('button',{name:labels.audience_discharge[1]})
    expect(f.fetcher.mock.calls.filter(([url])=>url.endsWith('discharge-review'))).toHaveLength(2)
  })
  for(const field of ['operator_id','tenant_id','handle','display_name','seat'] as const)it(`changing ${field} clears cached context and ignores the old preparation`,async()=>{
    const f=fixture(),pending=deferred<Response>();f.state.prepare=()=>pending.promise
    const view=render(<Holds cardId={card} seat={seat}/>);const input=await screen.findByLabelText(labels.audience_discharge[2])
    fireEvent.change(input,{target:{value:'Private old draft'}});fireEvent.click(screen.getByRole('button',{name:'Review obligation discharge'}))
    const next={...seat,[field]:field.endsWith('_id')?'11111111-0000-0000-0000-000000000001':'New identity'};f.state.actor=next
    view.rerender(<Holds cardId={card} seat={next}/>);const fresh=await screen.findByLabelText(labels.audience_discharge[2]);expect((fresh as HTMLInputElement).value).toBe('');fresh.focus()
    await act(async()=>pending.resolve(json(review(proposal('audience_discharge','Private old draft')))))
    expect(screen.queryByText('Private old draft')).toBeNull();expect(screen.queryByRole('button',{name:'Discharge this obligation'})).toBeNull();expect(document.activeElement).toBe(fresh);expect(f.finalCalls()).toHaveLength(0)
  })
  for(const kind of ['completed','refused','unauthorized'] as const)it(`late old ${kind} cannot revoke current identity, overwrite a draft or steal focus`,async()=>{
    const f=fixture(),pending=deferred<Response>(),onUnauthorized=vi.fn();f.state.final=()=>pending.promise
    const view=render(<Holds cardId={card} seat={seat} onUnauthorized={onUnauthorized}/>);sign((await openReview('audience_discharge','Old actor secret')).button)
    const next={...seat,handle:'other@example.edu',display_name:'Other operator',seat:'Example campus · Other operator'};f.state.actor=next
    view.rerender(<Holds cardId={card} seat={next} onUnauthorized={onUnauthorized}/>);const fresh=await screen.findByLabelText(labels.stale_resolve[2]);fireEvent.change(fresh,{target:{value:'New draft'}});fresh.focus()
    expect(screen.queryByText('Old actor secret')).toBeNull();expect(screen.getByText(PRIOR)).toBeTruthy()
    const old=f.snapshots.values().next().value!;await act(async()=>pending.resolve(kind==='completed'?json(receipt(old)):json({detail:'Old response'},kind==='refused'?409:401)))
    expect(onUnauthorized).not.toHaveBeenCalled();expect((fresh as HTMLTextAreaElement).value).toBe('New draft');expect(document.activeElement).toBe(fresh)
    expect(screen.queryByText('Old actor secret')).toBeNull();expect(screen.queryByText('The obligation discharge was recorded.')).toBeNull()
  })
  it('A→B→A retains a same-campus unknown target latch and redacts the old review',async()=>{
    const f=fixture();f.state.final=()=>json({},502);const view=render(<Holds cardId={card} seat={seat}/>);sign((await openReview('audience_discharge','Never reveal old draft')).button);await screen.findByText(UNKNOWN)
    const other={...seat,handle:'other@example.edu'};f.state.actor=other;view.rerender(<Holds cardId={card} seat={other}/>);await screen.findByLabelText(labels.stale_resolve[2])
    f.state.actor=seat;view.rerender(<Holds cardId={card} seat={seat}/>);await screen.findByLabelText(labels.stale_resolve[2])
    expect(screen.getByText(PRIOR)).toBeTruthy();expect(screen.queryByText('Never reveal old draft')).toBeNull();expect(screen.queryByRole('button',{name:labels.audience_discharge[0]})).toBeNull()
  })
  it('a generation change with the same actor ignores the old read and requires a fresh empty draft',async()=>{
    const f=fixture(),oldRead=deferred<Response>();f.state.read=()=>oldRead.promise
    const view=render(<Holds cardId={card} seat={seat} sessionVersion={1}/>);await waitFor(()=>expect(f.fetcher).toHaveBeenCalledTimes(1))
    f.state.read=()=>json(empty);view.rerender(<Holds cardId={card} seat={seat} sessionVersion={2}/>);await screen.findByText(/This read does not establish the outcome/)
    await act(async()=>oldRead.resolve(json(holds)));expect(screen.queryByText('no_update')).toBeNull();expect(screen.queryByRole('button',{name:labels.audience_discharge[0]})).toBeNull()
  })
  it('a stale card A callback cannot overwrite card B or its focus',async()=>{
    const f=fixture(),old=deferred<Response>();f.state.read=()=>old.promise
    const view=render(<Holds cardId={card} seat={seat}/>);await waitFor(()=>expect(f.fetcher).toHaveBeenCalledTimes(1))
    const cardB='aaaaaaaa-0000-0000-0000-000000000002';f.state.data={...holds,card_id:cardB};f.state.read=()=>json(f.state.data)
    view.rerender(<Holds cardId={cardB} seat={seat}/>);const fresh=await screen.findByLabelText(labels.audience_discharge[2]);fresh.focus()
    await act(async()=>old.resolve(json(holds)));expect(fresh.isConnected).toBe(true);expect(document.activeElement).toBe(fresh)
  })
  for(const phase of ['read','review','final'] as const)it(`current ${phase} 401 revokes before decoding its delayed body`,async()=>{
    const f=fixture(),body=deferred<unknown>(),onUnauthorized=vi.fn()
    const response={status:401,ok:false,json:()=>body.promise} as Response
    if(phase==='read')f.state.read=()=>response
    if(phase==='review')f.state.prepare=()=>response
    if(phase==='final')f.state.final=()=>response
    render(<Holds cardId={card} seat={seat} onUnauthorized={onUnauthorized}/>);
    if(phase==='review'){const input=await screen.findByLabelText(labels.audience_discharge[2]);fireEvent.change(input,{target:{value:'Reason'}});fireEvent.click(screen.getByRole('button',{name:labels.audience_discharge[0]}))}
    if(phase==='final')sign((await openReview('audience_discharge')).button)
    await waitFor(()=>expect(onUnauthorized).toHaveBeenCalledTimes(1))
    expect(screen.queryByText('no_update')).toBeNull();expect(screen.queryByRole('button',{name:'Reload holds'})).toBeNull()
    await act(async()=>body.resolve({detail:'Session expired'}));expect(screen.queryByRole('button',{name:'Discharge this obligation'})).toBeNull()
  })
  it('null or partial identities start no guarded read and expose no rows',async()=>{
    const f=fixture();const view=render(<Holds cardId={card} seat={null}/>);expect(f.fetcher).not.toHaveBeenCalled()
    view.rerender(<Holds cardId={card} seat={{handle:seat.handle,display_name:seat.display_name} as Seat}/>);expect(f.fetcher).not.toHaveBeenCalled();expect(screen.queryByText('no_update')).toBeNull()
  })
  it('failed sibling reread preserves another unfinished reason and recovers only its removed focus',async()=>{
    const f=fixture(),lastRead=deferred<Response>();render(<><Holds cardId={card} seat={seat}/><input aria-label="Outside draft"/></>);
    const {button}=await openReview('audience_discharge');const pending=deferred<Response>();f.state.final=()=>pending.promise;sign(button)
    const draft=screen.getByLabelText(labels.stale_resolve[2]);fireEvent.change(draft,{target:{value:'Unfinished clock reason'}});draft.focus()
    f.state.read=()=>lastRead.promise;const r=f.snapshots.values().next().value!;await act(async()=>pending.resolve(json(receipt(r))))
    expect(document.activeElement).toBe(draft)
    await act(async()=>lastRead.resolve(json({},503)))
    expect(document.activeElement).toBe(screen.getByRole('button',{name:'Reload holds'}))
    f.state.read=()=>json({...holds,unserved:[]});fireEvent.click(screen.getByRole('button',{name:'Reload holds'}))
    const recovered=await screen.findByLabelText(labels.stale_resolve[2]);expect((recovered as HTMLTextAreaElement).value).toBe('Unfinished clock reason')
  })
  it('a late success updates its own retained status without stealing an unrelated field focus',async()=>{
    const f=fixture(),pending=deferred<Response>();f.state.final=()=>pending.promise;render(<><Holds cardId={card} seat={seat}/><input aria-label="Outside draft"/></>)
    sign((await openReview('audience_discharge')).button);const outside=screen.getByLabelText('Outside draft');outside.focus()
    const r=f.snapshots.values().next().value!;await act(async()=>pending.resolve(json(receipt(r))))
    expect(document.activeElement).toBe(outside);expect(screen.getByText('The obligation discharge was recorded.')).toBeTruthy()
  })
  it('unavailable notice content remains reviewable and shows the queued and in-progress limits',async()=>{
    const f=fixture();f.state.prepare=p=>{const r=review(p);if(r.act==='notice_resolve')r.target.words={source:'notice_columns',body:null,refusal:'No rendered content is available.',instruction:null};return json(r)}
    render(<Holds cardId={card} seat={seat}/>);await openReview('notice_resolve')
    expect(screen.getByText('No rendered content is available.')).toBeTruthy();expect(screen.getByText(/Messages already being sent may still arrive/)).toBeTruthy()
    expect(within(screen.getByRole('region',{name:'Review notice ending'})).getByText('served')).toBeTruthy()
  })
})
it('renders the actual current and resulting stored card hold alongside the named task',async()=>{
  fixture();render(<Holds cardId={card} seat={seat}/>);await openReview('stale_resolve')
  const before=screen.getByText('Reviewed card escalation hold').parentElement!
  const after=screen.getByText('Proposed card escalation hold').parentElement!
  expect(within(before).getByText('present')).toBeTruthy();expect(within(after).getByText('not present')).toBeTruthy()
  expect(screen.getByText(/does not establish that the problem is fixed or that the card can close/)).toBeTruthy()
})
