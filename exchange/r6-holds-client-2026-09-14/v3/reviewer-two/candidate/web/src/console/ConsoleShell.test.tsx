import {StrictMode} from 'react'
import {act,cleanup,fireEvent,render,screen} from '@testing-library/react'
import {afterEach,describe,expect,it,vi} from 'vitest'
import {ConsoleShell} from './ConsoleShell'
import {ACTOR,RAW,deferred,posture,proposal,response,result,review} from './freezeFixtures'
import {SESSION_REQUIRED} from './freezeReview'
vi.mock('./CaseRoom',()=>({CaseRoom:()=>null}))
vi.mock('./Dispatch',()=>({Dispatch:()=>null}))
vi.mock('./Escalations',()=>({Escalations:({seat}:{seat:{handle:string}|null})=><div data-testid="sibling-seat">{seat?.handle??'no witnessed actor'}</div>}))
vi.mock('./Holds',()=>({Holds:()=>null}))
vi.mock('./Ledger',()=>({Ledger:()=>null}))
vi.mock('./Quarantine',()=>({Quarantine:()=>null}))
vi.mock('./Storm',()=>({Storm:()=>null}))
afterEach(()=>{cleanup();vi.restoreAllMocks();window.history.replaceState(null,'','/')})
function wire(who:unknown=ACTOR) {
 const calls:{url:string;body:any}[]=[]
 const fetch=vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  const url=String(input),body=init?.body?JSON.parse(String(init.body)):null;calls.push({url,body})
  if(url.endsWith('/whoami'))return response(who)
  if(url.endsWith('-review'))return response(review(proposal(posture(),ACTOR,body.reason)))
  if(init?.method)return response(result())
  return response(posture())
 });return {fetch,calls}
}
async function enterReview() {
 await screen.findByRole('textbox',{name:'Why this campus stops, in your words'});fireEvent.change(screen.getByRole('textbox'),{target:{value:RAW}})
 fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}));await screen.findByRole('button',{name:'Stop campus sends'})
}
describe('Shell identity and send consumer integration',()=>{
 it('preserves nonproduction marker, actual seat masthead and rail location',async()=>{wire();const {container}=render(<ConsoleShell/>);await screen.findByText(ACTOR.seat);expect(container.querySelector('.mast .meta')?.textContent).toBe(ACTOR.seat);expect(container.querySelector('.console .sandbox')?.textContent).toContain('SANDBOX');expect(container.querySelector('.room > .rail .campus-sends')).toBeTruthy();expect(screen.getByTestId('sibling-seat').textContent).toBe(ACTOR.handle)})
 it.each([null,[],{...ACTOR,operator_id:null},{...ACTOR,tenant_id:'not-a-uuid'},{...ACTOR,handle:'\u200b'},{...ACTOR,extra:'hidden'},{...ACTOR,seat:''}].map(body=>({body})))('malformed successful whoami never seats an actor (%j)',async({body})=>{wire(body);const {container}=render(<ConsoleShell/>);await screen.findByText('the seat could not be read');expect(container.querySelector('.mast .meta')?.textContent).not.toBe(ACTOR.seat);expect(screen.getByTestId('sibling-seat').textContent).toBe('no witnessed actor');expect(screen.queryByRole('button',{name:/^Review campus send/})).toBeNull();expect(screen.queryByRole('region',{name:'Operator sign-in'})).toBeNull()})
 it('a contradictory public posture never offers an act or reports open',async()=>{const w=wire();w.fetch.mockImplementation(async input=>response(String(input).includes('whoami')?ACTOR:{...posture(),frozen_globally:true}));render(<ConsoleShell/>);await screen.findByText('could not read');expect(screen.queryByText('open')).toBeNull();expect(screen.queryByRole('textbox')).toBeNull()})
 it('401 whoami remains distinct from malformed200 and offers the existing sign-in',async()=>{const w=wire();w.fetch.mockImplementation(async input=>String(input).includes('whoami')?response(null,401):response(posture()));render(<ConsoleShell/>);await screen.findByText('no operator signed in');expect(screen.getByRole('region',{name:'Operator sign-in'})).toBeTruthy();expect(screen.queryByRole('button',{name:/Review campus send/})).toBeNull()})
 it('a failed identity read can be explicitly re-read and accepted',async()=>{const w=wire(null);render(<ConsoleShell/>);await screen.findByText('the seat could not be read');w.fetch.mockImplementation(async input=>response(String(input).includes('whoami')?ACTOR:posture()));fireEvent.click(screen.getByRole('button',{name:'Reload operator session'}));await screen.findByRole('button',{name:'Review campus send stop'});expect(screen.getByTestId('sibling-seat').textContent).toBe(ACTOR.handle)})
 it.each(['prepare','final'])('current %s401 clears Shell and sibling actor before the body resolves',async(stage)=>{
  const body=deferred<unknown>(),w=wire();render(<ConsoleShell/>);await screen.findByRole('textbox');
  if(stage==='final')await enterReview();else fireEvent.change(screen.getByRole('textbox'),{target:{value:RAW}})
  w.fetch.mockResolvedValueOnce({status:401,ok:false,json:()=>body.promise} as Response)
  fireEvent.click(screen.getByRole('button',{name:stage==='final'?'Stop campus sends':'Review campus send stop'}))
  await screen.findByText('the seat could not be read');expect(screen.getByTestId('sibling-seat').textContent).toBe('no witnessed actor');expect(document.querySelector('.mast .meta')?.textContent).not.toBe(ACTOR.seat)
  expect(screen.queryByText(new RegExp(ACTOR.display_name))).toBeNull();expect(document.activeElement).toBe(screen.getByText(SESSION_REQUIRED))
  expect(screen.queryByRole('textbox')).toBeNull();expect(screen.queryByRole('button',{name:/^Review campus send/})).toBeNull()
  await act(async()=>body.resolve(null));expect(screen.getByRole('button',{name:'Reload operator session'})).toBeTruthy()
  fireEvent.click(screen.getByRole('button',{name:'Reload operator session'}));await screen.findByText(ACTOR.seat)
  if(stage==='final')expect(screen.queryByRole('textbox')).toBeNull();else await screen.findByRole('textbox')
 })
 it('StrictMode old whoami cannot re-seat after current action401',async()=>{
  const old=deferred<Response>(),w=wire();let who=0
  w.fetch.mockImplementation(async(input,init)=>{const url=String(input);if(url.endsWith('whoami')){who++;return who===1?old.promise:response(ACTOR)}if(url.endsWith('-review'))return response(review());if(init?.method)return response(null,401);return response(posture())})
  render(<StrictMode><ConsoleShell/></StrictMode>);await enterReview();fireEvent.click(screen.getByRole('button',{name:'Stop campus sends'}));await screen.findByText('the seat could not be read')
  await act(async()=>old.resolve(response(ACTOR)));expect(screen.getByTestId('sibling-seat').textContent).toBe('no witnessed actor');expect(screen.queryByRole('textbox')).toBeNull()
 })
 it('late whoami from an unmounted Shell cannot republish into its replacement',async()=>{
  const old=deferred<Response>(),w=wire();w.fetch.mockImplementation(async input=>String(input).includes('whoami')?old.promise:response(posture()))
  const first=render(<ConsoleShell/>);first.unmount();w.fetch.mockImplementation(async input=>String(input).includes('whoami')?response(null,401):response(posture()))
  render(<ConsoleShell/>);await screen.findByText('no operator signed in');await act(async()=>old.resolve(response(ACTOR)));expect(screen.getByTestId('sibling-seat').textContent).toBe('no witnessed actor')
 })
 it('actual final request has no actor or tenant body authority input',async()=>{const w=wire();render(<ConsoleShell/>);await enterReview();fireEvent.click(screen.getByRole('button',{name:'Stop campus sends'}));await screen.findByText('The campus send stop was recorded as an episode.');expect(w.calls.filter(x=>x.url.endsWith('/freeze'))[0].body).toEqual({reason:RAW,review_commitment:'a'.repeat(64)})})
})
