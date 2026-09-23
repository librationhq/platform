import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {CampusSends} from '../candidate/web/src/console/CampusSends'
import {ACTOR,RAW,deferred,posture,proposal,response,result,review} from '../candidate/web/src/console/freezeFixtures'
import {SESSION_REQUIRED,UNKNOWN} from '../candidate/web/src/console/freezeReview'
import type {Seat,SendReview} from '../candidate/web/src/console/freezeReview'

afterEach(()=>{cleanup();vi.restoreAllMocks()})
async function open(){
  const field=await screen.findByRole('textbox',{name:'Why this campus stops, in your words'})
  fireEvent.change(field,{target:{value:RAW}})
  fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}))
  await screen.findByRole('button',{name:'Stop campus sends'})
}

it.each(['completed','refused','uncertain','stale401'] as const)('old-campus %s settlement cannot replace the current reviewed act, draft or focus',async(kind)=>{
  const other:Seat={...ACTOR,tenant_id:'00000000-0000-4000-8000-0000000000DD',handle:'other-fiction',display_name:'Other Fiction',seat:'Example Campus · Other Fiction'}
  let actor=ACTOR
  const late=deferred<Response>(),slowBody=deferred<unknown>()
  let prepared=review(),firstReview=review()
  const finals:{url:string;body:unknown}[]=[]
  vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
    if(!init?.method)return response(posture())
    const url=String(input),body=JSON.parse(String(init.body))
    if(url.endsWith('-review')) {prepared=review(proposal(posture(),actor,body.reason));return response(prepared)}
    finals.push({url,body})
    if(finals.length===1){firstReview=prepared;return late.promise}
    return response(result(prepared))
  })
  const unauthorized=vi.fn()
  const draw=(seat:Seat,version:number)=><><input aria-label="Independent draft"/><CampusSends seat={seat} sessionVersion={version} onUnauthorized={unauthorized}/></>
  const view=render(draw(ACTOR,1));await open();fireEvent.click(screen.getByRole('button',{name:'Stop campus sends'}))
  actor=other;view.rerender(draw(other,2));await open()
  const currentFinal=screen.getByRole('button',{name:'Stop campus sends'})
  const draft=screen.getByRole('textbox',{name:'Independent draft'}) as HTMLInputElement
  draft.focus();fireEvent.change(draft,{target:{value:'Keep this fictional draft.'}})
  await act(async()=>late.resolve(kind==='completed'?response(result(firstReview)):kind==='refused'?response({detail:'The old campus review changed.'},409):kind==='uncertain'?response(null,500):{status:401,json:()=>slowBody.promise} as Response))
  if(kind==='stale401') {
    expect(unauthorized).not.toHaveBeenCalled();expect(screen.queryByText(SESSION_REQUIRED)).toBeNull()
    await act(async()=>slowBody.resolve({detail:'The old session expired.'}))
  }
  expect(screen.getByRole('button',{name:'Stop campus sends'})).toBe(currentFinal)
  expect((currentFinal as HTMLButtonElement).disabled).toBe(false)
  expect(document.activeElement).toBe(draft);expect(draft.value).toBe('Keep this fictional draft.')
  expect(screen.queryByText(ACTOR.tenant_id)).toBeNull();expect(screen.queryByText(UNKNOWN)).toBeNull()
  expect(unauthorized).not.toHaveBeenCalled();expect(finals).toHaveLength(1)
  fireEvent.click(currentFinal)
  await screen.findByText('The campus send stop was recorded as an episode.')
  expect(finals).toHaveLength(2)
  expect(finals[1].body).toEqual({reason:RAW,review_commitment:'a'.repeat(64)})
})

it('a parsed review snapshots exact visible data against later response-object mutation',async()=>{
  const incoming:SendReview=review()
  const calls:unknown[]=[]
  vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
    if(!init?.method)return response(posture())
    if(String(input).endsWith('-review'))return {status:200,json:async()=>incoming} as Response
    calls.push(JSON.parse(String(init.body)));return response(result(review()))
  })
  render(<CampusSends seat={ACTOR} sessionVersion={1}/>);await open()
  incoming.actor.handle='tampered-fiction';incoming.target.campus_name='Changed Campus';incoming.proposal.reason='Changed reason';incoming.commitment='b'.repeat(64)
  incoming.current.frozen_globally=true;incoming.proposal.sends_open=true
  expect(screen.queryByText('Changed Campus')).toBeNull();expect(screen.queryByText('Changed reason')).toBeNull()
  fireEvent.click(screen.getByRole('button',{name:'Stop campus sends'}))
  await screen.findByText('The campus send stop was recorded as an episode.')
  expect(calls).toEqual([{reason:RAW,review_commitment:'a'.repeat(64)}])
})

it('unknown outcome survives same-campus actor sign-out/re-entry and opposite public posture without exposing old context',async()=>{
  const late=deferred<Response>();let p=posture();let finals=0
  vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
    if(!init?.method)return response(p)
    if(String(input).endsWith('-review'))return response(review(proposal(p,ACTOR,RAW)))
    finals++;return late.promise
  })
  const view=render(<CampusSends seat={ACTOR} sessionVersion={1}/>);await open();fireEvent.click(screen.getByRole('button',{name:'Stop campus sends'}))
  await act(async()=>late.reject(new Error('Fictional lost reply')));await screen.findByText(UNKNOWN)
  view.rerender(<CampusSends seat={null} sessionVersion={2}/>);await screen.findByText(/Asking is free/)
  p=posture(false,true)
  view.rerender(<CampusSends seat={{...ACTOR,operator_id:'00000000-0000-4000-8000-0000000000EE',tenant_id:ACTOR.tenant_id.toLowerCase()}} sessionVersion={3}/>)
  await screen.findByText('A previous request for this campus still needs its recorded outcome checked.')
  await waitFor(()=>expect(screen.getByText('Sends').parentElement?.textContent).toContain('frozen'))
  expect(screen.queryByRole('button',{name:/^Review campus send/})).toBeNull()
  expect(screen.queryByText(RAW,{normalizer:v=>v})).toBeNull();expect(screen.queryByText('Recorded episode')).toBeNull();expect(finals).toBe(1)
})

it.each(['removed-editor','external-draft'] as const)('failed public reload preserves usable %s focus',async(owner)=>{
  const late=deferred<Response>();let reads=0
  vi.spyOn(globalThis,'fetch').mockImplementation(async()=>++reads===1?response(posture()):late.promise)
  render(<><input aria-label="Independent draft"/><CampusSends seat={ACTOR}/></>)
  const editor=await screen.findByRole('textbox',{name:'Why this campus stops, in your words'})
  const reload=screen.getByRole('button',{name:'Reload send posture'})
  fireEvent.click(reload);await waitFor(()=>expect(reads).toBe(2))
  const external=screen.getByRole('textbox',{name:'Independent draft'})
  const focused=owner==='removed-editor'?editor:external
  focused.focus();fireEvent.change(focused,{target:{value:'Fictional work continued while reload awaited.'}})
  await act(async()=>late.resolve(response(null,500)))
  await screen.findByText('could not read')
  expect(screen.queryByRole('textbox',{name:'Why this campus stops, in your words'})).toBeNull()
  expect(document.activeElement).toBe(owner==='removed-editor'?reload:external)
})
