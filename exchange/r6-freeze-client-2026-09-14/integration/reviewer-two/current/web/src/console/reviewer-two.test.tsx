import {act, cleanup, fireEvent, render, screen, waitFor} from '@testing-library/react'
import {afterEach, expect, it, vi} from 'vitest'
import {CampusSends} from './CampusSends'
import {ConsoleShell} from './ConsoleShell'
import {Dispatch} from './Dispatch'
import {Quarantine} from './Quarantine'
import {ACTOR, deferred, posture, proposal, response, review} from './freezeFixtures'
import {SESSION_REQUIRED} from './freezeReview'
const field=()=>screen.getByRole('textbox',{name:/^Why this campus/}) as HTMLInputElement
const reload=()=>screen.getByRole('button',{name:'Reload send posture'})
const raw=' \u00a0Keep this fictional check\u2007exactly.  '
function bodyResponse(p:Promise<unknown>,status=200){return Object.assign(response(null,status),{json:()=>p})}
function row(reason:string){return {quarantined:[{quarantine_id:'00000000-0000-4000-8000-000000000081',reason,quarantined_at:'2026-09-14T12:00:00Z',source:'worker',readmittable:false,claimed_channel:null,claimed_tier:null,claimed_lane:null}]}}
afterEach(()=>{cleanup();vi.restoreAllMocks()})
it('A: a delayed malformed body removes a focused final control, restores reload, and preserves raw draft only for a fresh review',async()=>{
 const body=deferred<unknown>();let reads=0,prepares:string[]=[],finals=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method)return ++reads===2?bodyResponse(body.promise):response(posture())
  const data=JSON.parse(String(init.body))
  if(String(input).endsWith('-review')){prepares.push(data.reason);return response(review(proposal(posture(),ACTOR,data.reason)))}
  finals++;return response(null,500)
 })
 render(<CampusSends seat={ACTOR}/>);await screen.findByRole('textbox',{name:/^Why this campus/});fireEvent.change(field(),{target:{value:raw}})
 fireEvent.click(reload());await waitFor(()=>expect(reads).toBe(2))
 fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}));const oldFinal=await screen.findByRole('button',{name:'Stop campus sends'});oldFinal.focus()
 await act(async()=>body.resolve({sends_open:true}));await screen.findByText('could not read')
 expect(oldFinal.isConnected).toBe(false);expect(document.activeElement).toBe(reload());expect(finals).toBe(0)
 fireEvent.click(reload());await screen.findByRole('textbox',{name:/^Why this campus/});expect(field().value).toBe(raw);expect(screen.queryByRole('button',{name:'Stop campus sends'})).toBeNull()
 fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}));await screen.findByRole('button',{name:'Stop campus sends'});expect(prepares).toEqual([raw,raw]);expect(finals).toBe(0)
})
it('A: draft preservation does not require owning focus, and an act change after a failed read discards it permanently',async()=>{
 let p=posture();const failed=deferred<Response>();let reads=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async()=>++reads===2?failed.promise:response(p))
 render(<><input aria-label="Other draft"/><CampusSends seat={ACTOR}/></>);await screen.findByRole('textbox',{name:/^Why this campus/});fireEvent.change(field(),{target:{value:raw}})
 fireEvent.click(reload());const outside=screen.getByRole('textbox',{name:'Other draft'});outside.focus()
 await act(async()=>failed.resolve(response(null,500)));await screen.findByText('could not read');expect(document.activeElement).toBe(outside)
 fireEvent.click(reload());await screen.findByRole('textbox',{name:/^Why this campus/});expect(field().value).toBe(raw);expect(document.activeElement).toBe(outside)
 p=posture(false,true);fireEvent.click(reload());await screen.findByRole('button',{name:'Review campus send resumption'});expect(field().value).toBe('')
 p=posture();fireEvent.click(reload());await screen.findByRole('button',{name:'Review campus send stop'});expect(field().value).toBe('');expect(document.activeElement).toBe(outside)
})
it('A: old failed-body callback cannot erase or focus a new handle visit draft even with unchanged sessionVersion',async()=>{
 const body=deferred<unknown>();let reads=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async()=>++reads===2?bodyResponse(body.promise):response(posture()))
 const view=render(<CampusSends seat={ACTOR} sessionVersion={9}/>);await screen.findByRole('textbox',{name:/^Why this campus/});fireEvent.change(field(),{target:{value:raw}});fireEvent.click(reload())
 const other={...ACTOR,handle:'ops-fiction-next'};view.rerender(<CampusSends seat={other} sessionVersion={9}/>);await screen.findByRole('textbox',{name:/^Why this campus/});expect(field().value).toBe('')
 fireEvent.change(field(),{target:{value:'New visit only'}});field().focus();await act(async()=>body.resolve(null));expect(field().value).toBe('New visit only');expect(document.activeElement).toBe(field());expect(screen.queryByText('could not read')).toBeNull()
 view.rerender(<CampusSends seat={ACTOR} sessionVersion={9}/>);await screen.findByRole('textbox',{name:/^Why this campus/});expect(field().value).toBe('')
})
it('A: old preparation cannot restore its review or steal reload focus after a failed public read',async()=>{
 const prep=deferred<Response>(),failed=deferred<Response>();let reads=0,finals=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  if(!init?.method)return ++reads===2?failed.promise:response(posture())
  if(String(input).endsWith('-review'))return prep.promise
  finals++;return response(null,500)
 })
 render(<CampusSends seat={ACTOR}/>);await screen.findByRole('textbox',{name:/^Why this campus/});fireEvent.change(field(),{target:{value:raw}})
 fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}));await screen.findByText('The campus send review is being read.');fireEvent.click(reload())
 screen.getByRole('button',{name:'Cancel review'}).focus();await act(async()=>failed.resolve(response(null,500)));await screen.findByText('could not read');expect(document.activeElement).toBe(reload())
 await act(async()=>prep.resolve(response(review(proposal(posture(),ACTOR,raw)))));expect(screen.queryByRole('button',{name:'Stop campus sends'})).toBeNull();expect(document.activeElement).toBe(reload());expect(finals).toBe(0)
 fireEvent.click(reload());await screen.findByRole('textbox',{name:/^Why this campus/});expect(field().value).toBe(raw)
})
it.each(['tenant_id','display_name','operator_id'] as const)('B: delayed quarantine JSON body is retired across null and %s visits, including return to same A',async(part)=>{
 const oldBody=deferred<unknown>();let reads=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async()=>++reads===1?bodyResponse(oldBody.promise):response(row(reads===2?'fictional-B-current':'fictional-A-current')))
 const view=render(<Quarantine seat={ACTOR}/>);await waitFor(()=>expect(reads).toBe(1));view.rerender(<Quarantine seat={null}/>);expect(screen.getByRole('status').textContent).toContain('a verified operator identity is required');expect(reads).toBe(1)
 const next={...ACTOR,[part]:part.endsWith('_id')?'00000000-0000-4000-8000-0000000000DD':'New Fiction Display'}
 view.rerender(<Quarantine seat={next}/>);await screen.findByText('fictional-B-current');view.rerender(<Quarantine seat={ACTOR}/>);expect(screen.queryByText('fictional-B-current')).toBeNull();await screen.findByText('fictional-A-current')
 await act(async()=>oldBody.resolve(row('fictional-A-private-old')));expect(screen.queryByText('fictional-A-private-old')).toBeNull();expect(screen.getByText('fictional-A-current')).toBeTruthy();expect(reads).toBe(3)
})
it.each([false,true])('B: preparation401 redacts before its body and recovers only exact vanished owner; late body cannot steal focus (outside=%s)',async outside=>{
 const pending=deferred<Response>(),body=deferred<unknown>()
 vi.spyOn(globalThis,'fetch').mockImplementation(async(_input,init)=>init?.method?pending.promise:response({pages:[],assignments:[]}))
 render(<><input aria-label="Another draft"/><Dispatch seat={ACTOR}/></>)
 fireEvent.change(await screen.findByRole('textbox',{name:'The card to assign, by its id'}),{target:{value:'00000000-0000-4000-8000-000000000032'}})
 fireEvent.change(screen.getByRole('textbox',{name:'The seat that takes it'}),{target:{value:'ops-fiction'}})
 fireEvent.click(screen.getByRole('button',{name:'Review assignment'}));const prior=await screen.findByText('Reading the current record for review.');expect(document.activeElement).toBe(prior)
 const other=screen.getByRole('textbox',{name:'Another draft'});if(outside)other.focus()
 await act(async()=>pending.resolve(bodyResponse(body.promise,401)));const status=screen.getByRole('status');expect(status.textContent).toContain('the dispatch lane could not be read');expect(prior.isConnected).toBe(false)
 expect(document.activeElement).toBe(outside?other:status);expect(screen.queryByRole('textbox',{name:'The card to assign, by its id'})).toBeNull()
 other.focus();await act(async()=>body.resolve({detail:'session expired'}));expect(document.activeElement).toBe(other)
})
it('COMPOSE: campus failed-read recovery remains focused when background Dispatch401 arrives',async()=>{
 const lateDispatch=deferred<Response>(),latePosture=deferred<Response>();let reads=0,armed=false
 vi.spyOn(globalThis,'fetch').mockImplementation(async input=>{
  const url=String(input)
  if(url.endsWith('/whoami'))return response(ACTOR)
  if(url.endsWith('/send-posture')){reads++;return armed?latePosture.promise:response(posture())}
  if(url.endsWith('/dispatch'))return lateDispatch.promise
  if(url.endsWith('/quarantine'))return response(row('fictional-composed-guarded'))
  if(url.endsWith('/escalations'))return response({escalations:[]})
  if(url.endsWith('/queue'))return response({rows:[],total:0,backlog:{waiting:0,waiting_tripwire:0,oldest_enqueued_at:null,waiting_deferred:0},assist_banner:null})
  throw new Error('Unexpected fixture path '+url)
 })
 render(<ConsoleShell/>);await screen.findByRole('textbox',{name:/^Why this campus/});fireEvent.change(field(),{target:{value:raw}});const before=reads;armed=true;fireEvent.click(reload());await waitFor(()=>expect(reads).toBe(before+1));field().focus()
 await act(async()=>latePosture.resolve(response(null,500)));await screen.findByText('could not read');expect(document.activeElement).toBe(reload())
 await act(async()=>lateDispatch.resolve(response({detail:'session expired'},401)));expect(document.activeElement).toBe(reload());expect(screen.getByText('fictional-composed-guarded')).toBeTruthy()
 armed=false;fireEvent.click(reload());await screen.findByRole('textbox',{name:/^Why this campus/});expect(field().value).toBe(raw)
})
it('COMPOSE: campus preparation401 immediately retires guarded rows before body, and late Dispatch401 preserves admission focus',async()=>{
 const body=deferred<unknown>(),dispatch=deferred<Response>();let expired=false
 vi.spyOn(globalThis,'fetch').mockImplementation(async input=>{
  const url=String(input)
  if(url.endsWith('/whoami'))return response(ACTOR)
  if(url.endsWith('/send-posture'))return response(posture())
  if(url.endsWith('/freeze-review')){expired=true;return bodyResponse(body.promise,401)}
  if(url.endsWith('/dispatch'))return expired?dispatch.promise:response({pages:[],assignments:[]})
  if(url.endsWith('/quarantine'))return response(row('fictional-guarded-before-prep'))
  if(url.endsWith('/escalations'))return response({escalations:[]})
  if(url.endsWith('/queue'))return response({rows:[],total:0,backlog:{waiting:0,waiting_tripwire:0,oldest_enqueued_at:null,waiting_deferred:0},assist_banner:null})
  throw new Error('Unexpected fixture path '+url)
 })
 render(<ConsoleShell/>);await screen.findByText('fictional-guarded-before-prep');await screen.findByRole('textbox',{name:/^Why this campus/});fireEvent.change(field(),{target:{value:raw}});fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}))
 const admission=await screen.findByText(SESSION_REQUIRED);expect(document.activeElement).toBe(admission);expect(screen.queryByText('fictional-guarded-before-prep')).toBeNull();expect(screen.queryByRole('button',{name:'Stop campus sends'})).toBeNull()
 await act(async()=>dispatch.resolve(response(null,401)));expect(document.activeElement).toBe(admission)
 await act(async()=>body.resolve({detail:'session expired'}));expect(document.activeElement).toBe(admission);expect(screen.queryByText('fictional-guarded-before-prep')).toBeNull()
})
