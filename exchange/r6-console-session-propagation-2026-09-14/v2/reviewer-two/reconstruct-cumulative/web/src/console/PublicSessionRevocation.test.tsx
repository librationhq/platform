import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {ConsoleShell} from './ConsoleShell'
import {CampusSends} from './CampusSends'
import {ACTOR,RAW,deferred,posture,response,review} from './freezeFixtures'
import {CARD,notices} from './noticeReview.fixtures'
const origins=['notices','send-posture','queue'] as const
type Origin=typeof origins[number]
type State='startup'|'unseated'|'error'|'signed-in'
const turns=async()=>{for(let i=0;i<6;i++)await act(async()=>{await new Promise(resolve=>setTimeout(resolve,0))})}
function wire(origin:Origin,state:State){
 const gate=deferred<Response>(),who=deferred<Response>(),cap=deferred<Response>()
 const control={armed:false,status:401,who:state,reads:0,whoReads:0,posts:0}
 const data=()=>origin==='notices'?notices():origin==='send-posture'?posture():{rows:[],total:0,backlog:{waiting:0,high_water:false}}
 const answer=()=>response(control.status===200?data():null,control.status)
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  const url=String(input);if(init?.method){control.posts++;throw Error('No action authorized by this fictional fixture')}
  if(url.endsWith('/whoami')){control.whoReads++;return control.who==='startup'?who.promise:response(control.who==='signed-in'?ACTOR:null,control.who==='signed-in'?200:control.who==='unseated'?401:500)}
  if(url.endsWith('/'+origin)){control.reads++;return !control.armed?gate.promise:control.reads<15?answer():cap.promise}
  if(url.endsWith('/notices'))return response(notices())
  if(url.endsWith('/send-posture'))return response(posture())
  if(url.endsWith('/queue'))return response({rows:[],total:0,backlog:{waiting:0,high_water:false}})
  if(url.endsWith('/dispatch'))return response({pages:[],assignments:[]})
  if(url.endsWith('/escalations'))return response({escalations:[]})
  if(url.endsWith('/quarantine'))return response({quarantined:[]})
  if(url.endsWith('/holds'))return response({card_id:CARD,overlay:'none',live_overlays:[],unserved:[],in_flight:[],open_tasks:[]})
  if(url.endsWith('/ledger'))return response({card_id:CARD,entries:[],chain:{entries:0,breaks:0,first_break:null,at:'2026-09-14T12:00:00Z',checked:[],unchecked:[]}})
  throw Error(url)
 })
 return {control,release:()=>{control.armed=true;gate.resolve(answer())},who}
}
async function mount(state:State){window.history.replaceState({},'',`/?card=${CARD}`);render(<><input aria-label="Outside working draft"/><ConsoleShell/></>);if(state==='signed-in')await screen.findByText(ACTOR.seat);if(state==='unseated')await screen.findByText('no operator signed in');if(state==='error')await screen.findByRole('button',{name:'Reload operator session'})}
afterEach(()=>{cleanup();vi.restoreAllMocks();window.history.replaceState({},'', '/')})
it.each(origins.flatMap(origin=>(['startup','unseated','error','signed-in'] as State[]).map(state=>({origin,state}))))('$origin401 has one stable result from $state, with no outside focus claim',async({origin,state})=>{
 const w=wire(origin,state);await mount(state);await waitFor(()=>expect(w.control.whoReads).toBe(1));const outside=screen.getByLabelText('Outside working draft');outside.focus();const before=w.control.reads
 await act(async()=>w.release());await turns();expect(w.control.reads).toBeLessThanOrEqual(before+1);expect(document.activeElement).toBe(outside);expect(w.control.posts).toBe(0);expect(w.control.whoReads).toBe(1)
 const expected=state==='signed-in'&&origin!=='queue'?'the seat could not be read':state==='startup'?'':state==='unseated'?'no operator signed in':state==='error'?'the seat could not be read':ACTOR.seat
 expect(document.querySelector('.mast .meta')?.textContent).toBe(expected)
 if(state==='startup'){w.control.status=200;await act(async()=>w.who.resolve(response(ACTOR)));await screen.findByText(ACTOR.seat);expect(w.control.whoReads).toBe(1)}
})
it.each(['notices','send-posture'] as const)('%s public retry after unsigned401 performs one read and never admits an actor',async origin=>{
 const w=wire(origin,'unseated');await mount('unseated');await act(async()=>w.release());await turns();const before=w.control.reads;w.control.status=200
 const button=await screen.findByRole('button',{name:origin==='notices'?'Reload case':'Reload send posture'});button.focus();fireEvent.click(button);await waitFor(()=>expect(w.control.reads).toBe(before+1))
 if(origin==='notices')await screen.findByText(/Sign in to approve this notice/);else expect((await screen.findByText('Sends')).closest('dl')?.textContent).toBe('Sendsopen')
 expect(document.activeElement).toBe(button);expect(screen.getByText('no operator signed in')).toBeTruthy();expect(w.control.whoReads).toBe(1);expect(w.control.posts).toBe(0);expect(screen.queryByRole('button',{name:'Review campus send stop'})).toBeNull();expect(screen.queryByRole('button',{name:'Review notice approval'})).toBeNull()
})
it.each(['notices','send-posture'] as const)('%s current401 allows deliberate operator reload with the same actor',async origin=>{
 const w=wire(origin,'signed-in');await mount('signed-in');await act(async()=>w.release());await screen.findByText('the seat could not be read');await turns();w.control.status=200
 fireEvent.click(screen.getByRole('button',{name:'Reload operator session'}));await screen.findByText(ACTOR.seat);await screen.findByLabelText('Why this campus stops, in your words');expect(w.control.whoReads).toBe(2);expect(w.control.posts).toBe(0)
})
it.each(['notices','send-posture'] as const)('%s public200 and explicit reread cannot recover a failed whoami',async origin=>{
 const w=wire(origin,'error');w.control.status=200;await mount('error');await act(async()=>w.release());const before=w.control.reads
 fireEvent.click(await screen.findByRole('button',{name:origin==='notices'?'Reload case':'Reload send posture'}));await waitFor(()=>expect(w.control.reads).toBe(before+1));expect(screen.getByText('the seat could not be read')).toBeTruthy();expect(w.control.whoReads).toBe(1);expect(screen.queryByRole('button',{name:'Review campus send stop'})).toBeNull();expect(screen.queryByRole('button',{name:'Review notice approval'})).toBeNull()
})
it.each(['outside','reload','removed editor'] as const)('standalone public posture401 respects %s focus and public retry preserves revoked action authority',async focus=>{
 const first=deferred<Response>();let reads=0,denied=false;const revoke=vi.fn()
 vi.spyOn(globalThis,'fetch').mockImplementation(async()=>{reads++;return reads===1?response(posture()):denied?response(posture()):first.promise})
 render(<><input aria-label="Outside working draft"/><CampusSends seat={ACTOR} onUnauthorized={revoke}/></>);const editor=await screen.findByLabelText('Why this campus stops, in your words');const reload=screen.getByRole('button',{name:'Reload send posture'});fireEvent.click(reload)
 const owner=focus==='outside'?screen.getByLabelText('Outside working draft'):focus==='reload'?reload:editor;owner.focus();await act(async()=>first.resolve(response(null,401)))
 const admission=screen.getByText('The operator session could not be verified. Reload the operator session before acting.');expect(document.activeElement).toBe(focus==='removed editor'?admission:owner);expect(revoke).toHaveBeenCalledTimes(1)
 denied=true;reload.focus();fireEvent.click(reload);await waitFor(()=>expect(reads).toBe(3));expect((await screen.findByText('Sends')).closest('dl')?.textContent).toBe('Sendsopen');expect(screen.queryByRole('button',{name:'Review campus send stop'})).toBeNull();expect(document.activeElement).toBe(reload);expect(revoke).toHaveBeenCalledTimes(1)
})
it.each(['pending','uncertain'] as const)('public retry cannot reconcile a %s campus attempt or reveal its revoked private review',async outcome=>{
 const final=deferred<Response>();let denied=false,reads=0,posts=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{const url=String(input);if(url.endsWith('-review'))return response(review());if(init?.method){posts++;return final.promise}reads++;return response(denied?null:posture(),denied?401:200)})
 const view=render(<CampusSends seat={ACTOR}/>);fireEvent.change(await screen.findByLabelText('Why this campus stops, in your words'),{target:{value:RAW}});fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}));fireEvent.click(await screen.findByRole('button',{name:'Stop campus sends'}));await waitFor(()=>expect(posts).toBe(1))
 if(outcome==='uncertain')await act(async()=>final.resolve(response(null,500)))
 denied=true;fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));await screen.findByText('The operator session could not be verified. Reload the operator session before acting.');expect(screen.queryByText(RAW)).toBeNull()
 denied=false;const before=reads;fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));await waitFor(()=>expect(reads).toBe(before+1));expect(screen.queryByRole('button',{name:'Review campus send stop'})).toBeNull();expect(screen.queryByText(RAW)).toBeNull();expect(posts).toBe(1)
 view.rerender(<CampusSends seat={ACTOR} sessionVersion={1}/>);await screen.findByText('A previous request for this campus still needs its recorded outcome checked.');expect(screen.queryByRole('button',{name:'Review campus send stop'})).toBeNull();expect(posts).toBe(1)
})
