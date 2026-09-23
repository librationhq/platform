import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {CampusSends} from '../candidate/web/src/console/CampusSends'
import {ACTOR,RAW,deferred,posture,proposal,response,result,review} from '../candidate/web/src/console/freezeFixtures'
import {SESSION_REQUIRED} from '../candidate/web/src/console/freezeReview'
import type {Posture,SendReview} from '../candidate/web/src/console/freezeReview'
const field=()=>screen.getByRole('textbox',{name:/^Why/}) as HTMLInputElement
const reload=()=>screen.getByRole('button',{name:'Reload send posture'})
afterEach(()=>{cleanup();vi.restoreAllMocks()})
function transport(){
 const pending=deferred<Response>();let reads=0, p=posture(), prepared:SendReview=review();let finals=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method){reads++;return reads===2?pending.promise:response(p)}
  const url=String(input),body=JSON.parse(String(init.body))
  if(url.endsWith('-review')){prepared=review(proposal(p,ACTOR,body.reason));return response(prepared)}
  finals++;p=result(prepared).posture;return response(result(prepared))
 })
 return {pending,setPosture:(next:Posture)=>{p=next},reads:()=>reads,finals:()=>finals}
}
async function mount(){const view=render(<CampusSends seat={ACTOR} sessionVersion={1}/>);await screen.findByRole('textbox',{name:/^Why/});return view}
async function edit(raw=RAW){fireEvent.change(field(),{target:{value:raw}})}
async function open(){fireEvent.click(screen.getByRole('button',{name:/^Review campus send/}));await screen.findByRole('button',{name:/^(Stop campus sends|Resume campus sends)$/})}
it.each(['server500','null200','incoherent200','invalidJSON200'] as const)('%s read failure recovers own focus and exact unfinished reason after a valid same-act read',async(kind)=>{
 const wire=transport();await mount();await edit();fireEvent.click(reload());await waitFor(()=>expect(wire.reads()).toBe(2))
 field().focus();fireEvent.change(field(),{target:{value:RAW+' Continued exactly.  '}})
 await act(async()=>wire.pending.resolve(kind==='server500'?response(null,500):kind==='null200'?response(null):kind==='incoherent200'?response({...posture(),frozen_globally:true}):new Response('not json',{status:200})))
 await screen.findByText('could not read');expect(document.activeElement).toBe(reload());expect(screen.queryByRole('textbox',{name:/^Why/})).toBeNull();expect(screen.queryByRole('button',{name:/^Review campus send/})).toBeNull()
 fireEvent.click(reload());await screen.findByRole('textbox',{name:/^Why/});expect(field().value).toBe(RAW+' Continued exactly.  ');expect(wire.finals()).toBe(0)
})
it('unfinished raw reason survives failure even when another draft owns focus',async()=>{
 const wire=transport();render(<><input aria-label="Outside draft"/><CampusSends seat={ACTOR} sessionVersion={1}/></>);await screen.findByRole('textbox',{name:/^Why/});await edit()
 fireEvent.click(reload());const other=screen.getByRole('textbox',{name:'Outside draft'});other.focus()
 await act(async()=>wire.pending.resolve(response(null,500)));await screen.findByText('could not read');expect(document.activeElement).toBe(other)
 fireEvent.click(reload());await screen.findByRole('textbox',{name:/^Why/});expect(field().value).toBe(RAW);expect(document.activeElement).toBe(other)
})
it.each(['heading','final','back'] as const)('failed read recovers a removed %s review focus without submitting or retaining the old review',async(owner)=>{
 const wire=transport();await mount();await edit();await open();fireEvent.click(reload())
 const owned=owner==='heading'?screen.getByRole('heading',{name:'Review campus send stop'}):screen.getByRole('button',{name:owner==='final'?'Stop campus sends':'Back to edit'});owned.focus()
 await act(async()=>wire.pending.resolve(response(null,500)));await screen.findByText('could not read');expect(document.activeElement).toBe(reload());expect(wire.finals()).toBe(0)
 fireEvent.click(reload());await screen.findByRole('textbox',{name:/^Why/});expect(field().value).toBe(RAW);expect(screen.queryByRole('button',{name:'Stop campus sends'})).toBeNull()
})
it('a failed read does not take focus from a retained completed receipt',async()=>{
 const wire=transport();await mount();await edit();await open();fireEvent.click(screen.getByRole('button',{name:'Stop campus sends'}));const done=await screen.findByText('The campus send stop was recorded as an episode.');const status=done.closest('[role=status]') as HTMLElement
 expect(document.activeElement).toBe(status);fireEvent.click(reload());status.focus();await act(async()=>wire.pending.resolve(response(null,500)));await screen.findByText('could not read');expect(document.activeElement).toBe(status);expect(wire.finals()).toBe(1)
})
it('a newer valid read prevents old failure recovery from stealing current draft focus',async()=>{
 const wire=transport();await mount();await edit();fireEvent.click(reload());fireEvent.click(reload());await waitFor(()=>expect(wire.reads()).toBe(3));field().focus()
 await act(async()=>wire.pending.resolve(response(null,500)));expect(document.activeElement).toBe(field());expect(field().value).toBe(RAW);expect(screen.queryByText('could not read')).toBeNull()
})
it.each(['operator_id','tenant_id','handle','display_name','seat','session'] as const)('%s identity/visit change clears the unfinished raw reason rather than exposing it on return',async(part)=>{
 vi.spyOn(globalThis,'fetch').mockImplementation(async()=>response(posture()));const view=await mount();await edit();const other=part==='session'?ACTOR:{...ACTOR,[part]:part.endsWith('_id')?'00000000-0000-4000-8000-0000000000DD':'Another fictional value'}
 view.rerender(<CampusSends seat={other} sessionVersion={2}/>);await screen.findByRole('textbox',{name:/^Why/});expect(field().value).toBe('')
 view.rerender(<CampusSends seat={ACTOR} sessionVersion={3}/>);await screen.findByRole('textbox',{name:/^Why/});expect(field().value).toBe('')
})
it('read401 clears unfinished reason and keeps session focus instead of read recovery',async()=>{
 const wire=transport();const view=await mount();await edit();fireEvent.click(reload());field().focus()
 await act(async()=>wire.pending.resolve(response(null,401)));await screen.findByText(SESSION_REQUIRED);expect(document.activeElement).toBe(screen.getByText(SESSION_REQUIRED));expect(screen.queryByRole('textbox',{name:/^Why/})).toBeNull()
 view.rerender(<CampusSends seat={ACTOR} sessionVersion={2}/>);await screen.findByRole('textbox',{name:/^Why/});expect(field().value).toBe('')
})
it('a stop draft is never reused for resumption or resurrected when posture returns to stop',async()=>{
 const wire=transport();await mount();await edit();wire.setPosture(posture(false,true));fireEvent.click(reload());await act(async()=>wire.pending.resolve(response(posture(false,true))));await screen.findByRole('textbox',{name:'Why this campus’s send stop is being removed, in your words'});expect(field().value).toBe('')
 await edit('Fresh resumption reason');wire.setPosture(posture());fireEvent.click(reload());await screen.findByRole('textbox',{name:'Why this campus stops, in your words'});expect(field().value).toBe('')
})
it('a verified successful act clears the draft for the next deliberate act',async()=>{
 const wire=transport();await mount();await edit();await open();fireEvent.click(screen.getByRole('button',{name:'Stop campus sends'}));await screen.findByText('The campus send stop was recorded as an episode.');await screen.findByRole('textbox',{name:/^Why/});expect(field().value).toBe('');expect(wire.finals()).toBe(1)
})
