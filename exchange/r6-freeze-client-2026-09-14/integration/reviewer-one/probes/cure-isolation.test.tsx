import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {CampusSends} from '../candidate/web/src/console/CampusSends'
import {Dispatch} from '../candidate/web/src/console/Dispatch'
import {Quarantine,HOLD_MS} from '../candidate/web/src/console/Quarantine'
import {ACTOR,RAW,deferred,posture,response,review} from '../candidate/web/src/console/freezeFixtures'

// All names, records, calls and outcomes here are fictional. No real transport.
const B={...ACTOR,tenant_id:'00000000-0000-4000-8000-0000000000DD'}
const input=()=>screen.getByRole('textbox',{name:/^Why this campus/}) as HTMLInputElement
const reload=()=>screen.getByRole('button',{name:'Reload send posture'})
afterEach(()=>{cleanup();vi.useRealTimers();vi.restoreAllMocks()})

it('A-B-A with unchanged sessionVersion rejects an old failed read without clearing the new A draft',async()=>{
 const old=deferred<Response>();let reads=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async()=>++reads===2?old.promise:response(posture()))
 const view=render(<CampusSends seat={ACTOR}/>);await screen.findByRole('textbox',{name:/^Why this campus/})
 fireEvent.change(input(),{target:{value:RAW}});fireEvent.click(reload());await waitFor(()=>expect(reads).toBe(2))
 view.rerender(<CampusSends seat={B}/>);await screen.findByRole('textbox',{name:/^Why this campus/});expect(input().value).toBe('')
 fireEvent.change(input(),{target:{value:'Fictional B private draft'}})
 view.rerender(<CampusSends seat={ACTOR}/>);await screen.findByRole('textbox',{name:/^Why this campus/});expect(input().value).toBe('')
 fireEvent.change(input(),{target:{value:'  Current A draft  '}});input().focus();const current=input()
 await act(async()=>old.resolve(response(null,500)))
 expect(input()).toBe(current);expect(input().value).toBe('  Current A draft  ');expect(document.activeElement).toBe(current)
 expect(screen.queryByText('could not read')).toBeNull()
})

it('late preparation cannot resurrect an unmounted review over the recovered current draft',async()=>{
 const prep=deferred<Response>();let reads=0,finals=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(url,init)=>{
  if(!init?.method)return ++reads===2?response(null,500):response(posture())
  if(String(url).endsWith('-review'))return prep.promise
  finals++;return response(null,500)
 })
 render(<CampusSends seat={ACTOR}/>);await screen.findByRole('textbox',{name:/^Why this campus/})
 fireEvent.change(input(),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}))
 await screen.findByText('The campus send review is being read.');fireEvent.click(reload());await screen.findByText('could not read')
 expect(document.activeElement).toBe(reload());fireEvent.click(reload());await screen.findByRole('textbox',{name:/^Why this campus/})
 expect(input().value).toBe(RAW);fireEvent.change(input(),{target:{value:'  Current recovered draft  '}});input().focus();const current=input()
 await act(async()=>prep.resolve(response(review())))
 expect(input()).toBe(current);expect(input().value).toBe('  Current recovered draft  ');expect(document.activeElement).toBe(current)
 expect(screen.queryByRole('button',{name:'Stop campus sends'})).toBeNull();expect(finals).toBe(0)
})

const CARD='00000000-0000-4000-8000-000000000031'
it.each([false,true])('Dispatch final401 redacts before body parsing and recovers only its own removed focus, outside=%s',async outside=>{
 const final=deferred<Response>(),body=deferred<unknown>();let finals=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(url,init)=>{
  if(!init?.method)return response({pages:[],assignments:[]})
  if(String(url).endsWith('-review'))return response({act:'assign',actor:ACTOR,proposal:JSON.parse(String(init.body)),commitment:'a'.repeat(64),
   target:{page:null,assignment:null,assignee:{handle:'ops-fiction',active:true},resolve_after:'owner_assigned',
    card:{card_id:CARD,base:'active',resolve:'owner_assigned',protect:'none',overlay:'none',prior_terminal:null,stale_pending:false}}})
  finals++;return final.promise
 })
 render(<><input aria-label="Outside draft"/><Dispatch seat={ACTOR}/></>)
 fireEvent.change(await screen.findByRole('textbox',{name:'The card to assign, by its id'}),{target:{value:CARD}})
 fireEvent.change(screen.getByRole('textbox',{name:'The seat that takes it'}),{target:{value:'ops-fiction'}})
 fireEvent.click(screen.getByRole('button',{name:'Review assignment'}));fireEvent.click(await screen.findByRole('button',{name:'Assign this case'}))
 const pending=await screen.findByText(/— Waiting for the action result\./);expect(document.activeElement).toBe(pending)
 const external=screen.getByRole('textbox',{name:'Outside draft'});if(outside)external.focus()
 await act(async()=>final.resolve({status:401,ok:false,json:()=>body.promise} as Response))
 const admission=screen.getByRole('status');expect(admission.textContent).toContain('the dispatch lane could not be read')
 expect(pending.isConnected).toBe(false);expect(screen.queryByText(CARD)).toBeNull();expect(document.activeElement).toBe(outside?external:admission)
 external.focus();fireEvent.change(external,{target:{value:'Keep the current fictional draft'}})
 await act(async()=>body.resolve({detail:'Fictional expired session'}))
 expect(document.activeElement).toBe(external);expect((external as HTMLInputElement).value).toBe('Keep the current fictional draft');expect(finals).toBe(1)
})

it('an old Dispatch A read401 cannot revoke or refocus the fresh A visit after B',async()=>{
 const old=deferred<Response>();let reads=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async()=>++reads===1?old.promise:response({pages:[],assignments:[]}))
 const view=render(<Dispatch seat={ACTOR}/>);view.rerender(<Dispatch seat={B}/>)
 await screen.findByRole('textbox',{name:'The card to assign, by its id'});view.rerender(<Dispatch seat={ACTOR}/>)
 const field=await screen.findByRole('textbox',{name:'The card to assign, by its id'});field.focus();fireEvent.change(field,{target:{value:CARD}})
 await act(async()=>old.resolve(response({detail:'Old A is expired'},401)))
 expect(document.activeElement).toBe(field);expect((field as HTMLInputElement).value).toBe(CARD)
 expect(screen.queryByText('the dispatch lane could not be read')).toBeNull()
})

function quarantine(marker:string){return {quarantined:[{quarantine_id:'00000000-0000-4000-8000-000000000071',reason:marker,
 quarantined_at:'2026-09-14T12:00:00Z',source:'worker',readmittable:true,claimed_channel:null,claimed_tier:null,claimed_lane:null}]}}
const why=()=>screen.getByRole('textbox',{name:'Why this should not have been destroyed, in your words'}) as HTMLInputElement
it('Quarantine clears an old held timer before a null/return transition, without sending',async()=>{
 let posts=0;vi.spyOn(globalThis,'fetch').mockImplementation(async(_url,init)=>{if(init?.method)posts++;return response(quarantine('Fictional row'))})
 const view=render(<Quarantine seat={ACTOR}/>);await screen.findByText('Fictional row');vi.useFakeTimers()
 fireEvent.change(why(),{target:{value:'Fictional old private reason'}});fireEvent.pointerDown(screen.getByRole('button',{name:/Hold to put it back/}))
 await act(async()=>vi.advanceTimersByTimeAsync(HOLD_MS-1));view.rerender(<Quarantine seat={null}/>);expect(screen.queryByText('Fictional row')).toBeNull()
 await act(async()=>vi.advanceTimersByTimeAsync(HOLD_MS+1));expect(posts).toBe(0);vi.useRealTimers()
 view.rerender(<Quarantine seat={ACTOR}/>);await screen.findByText('Fictional row');expect(why().value).toBe('');expect(posts).toBe(0)
})

it.each(['overflowed','401','transport-loss'] as const)('old Quarantine %s settlement cannot paint, reread or refocus the fresh A view after B',async kind=>{
 const old=deferred<Response>();let reads=0,posts=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(_url,init)=>{if(init?.method){posts++;return old.promise}return response(quarantine('Fictional row '+ ++reads))})
 const view=render(<Quarantine seat={ACTOR}/>);await screen.findByText('Fictional row 1');vi.useFakeTimers()
 fireEvent.change(why(),{target:{value:'Old private reason'}});fireEvent.pointerDown(screen.getByRole('button',{name:/Hold to put it back/}))
 await act(async()=>vi.advanceTimersByTimeAsync(HOLD_MS));expect(posts).toBe(1);vi.useRealTimers()
 view.rerender(<Quarantine seat={B}/>);await screen.findByText('Fictional row 2')
 view.rerender(<Quarantine seat={ACTOR}/>);await screen.findByText('Fictional row 3')
 const current=why();fireEvent.change(current,{target:{value:'Current A private reason'}});current.focus()
 await act(async()=>{if(kind==='transport-loss')old.reject(new Error('Old transport lost'));else old.resolve(response(kind==='overflowed'?{disposition:'overflowed'}:{detail:'Old A expired'},kind==='401'?401:200))})
 expect(reads).toBe(3);expect(posts).toBe(1);expect(why()).toBe(current);expect(current.value).toBe('Current A private reason');expect(document.activeElement).toBe(current)
 expect(screen.queryByText(/it went back into the queue/)).toBeNull();expect(screen.queryByText('Old A expired')).toBeNull();expect(screen.queryByText('Old transport lost')).toBeNull()
 // This isolation assertion is NOT retained-outcome/retry qualification: the
 // legacy inner performer has no such cross-visit memory. That remains owed.
})
