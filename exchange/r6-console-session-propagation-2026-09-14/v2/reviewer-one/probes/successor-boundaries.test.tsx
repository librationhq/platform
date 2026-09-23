import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {CampusSends} from '../candidate/web/src/console/CampusSends'
import {ConsoleShell} from '../candidate/web/src/console/ConsoleShell'
import {ACTOR,RAW,deferred,posture,response,review} from '../candidate/web/src/console/freezeFixtures'
import {PRIOR,SESSION_REQUIRED,UNKNOWN} from '../candidate/web/src/console/freezeReview'
import {CARD,notices} from '../candidate/web/src/console/noticeReview.fixtures'
afterEach(()=>{cleanup();vi.restoreAllMocks();window.history.replaceState({},'', '/')})
const field='Why this campus stops, in your words'
const turns=async()=>{for(let i=0;i<5;i++)await act(async()=>{await new Promise(r=>setTimeout(r,0))})}

it('revoked explicit public reads respect serial order without readmission, private context or unknown reconciliation',async()=>{
  const stale=deferred<Response>(),fresh=deferred<Response>();let reads=0,posts=0
  const denied=vi.fn()
  vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
    const url=String(input)
    if(url.endsWith('-review'))return response(review())
    if(init?.method){posts++;return response(null,502)}
    reads++
    if(reads===1)return response(posture())
    if(reads===2)return new Response('Fictional raw unauthorized body',{status:401})
    if(reads===3)return stale.promise
    if(reads===4)return fresh.promise
    return response(posture(true))
  })
  const view=render(<CampusSends seat={ACTOR} sessionVersion={1} onUnauthorized={denied}/>)
  fireEvent.change(await screen.findByLabelText(field),{target:{value:RAW}})
  fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}))
  fireEvent.click(await screen.findByRole('button',{name:'Stop campus sends'}))
  await screen.findByText(UNKNOWN)
  expect(document.body.textContent).toContain(RAW)
  const reload=screen.getByRole('button',{name:'Reload send posture'});reload.focus();fireEvent.click(reload)
  await screen.findByText(SESSION_REQUIRED);expect(denied).toHaveBeenCalledTimes(1)
  fireEvent.click(reload);await waitFor(()=>expect(reads).toBe(3))
  fireEvent.click(reload);await waitFor(()=>expect(reads).toBe(4))
  await act(async()=>fresh.resolve(response(posture(true))))
  await screen.findByText('Platform sends are stopped. Attribution is unavailable in this record.')
  await act(async()=>stale.resolve(response(posture())))
  expect(screen.getByText('Sends').closest('dl')?.textContent).toBe('Sendsfrozen')
  expect(document.activeElement).toBe(reload)
  expect(screen.queryByRole('button',{name:'Review campus send stop'})).toBeNull()
  expect(document.body.textContent).not.toContain(RAW);expect(denied).toHaveBeenCalledTimes(1);expect(posts).toBe(1)
  view.rerender(<CampusSends seat={ACTOR} sessionVersion={2} onUnauthorized={denied}/>)
  await screen.findByText(PRIOR)
  expect(screen.queryByRole('button',{name:'Review campus send stop'})).toBeNull()
  expect(document.body.textContent).not.toContain(RAW);expect(posts).toBe(1)
})

for(const transition of ['new-generation','A-B-A'] as const)it(`${transition}: late old401 cannot change the fresh draft; current401 still revokes and recovers owned focus`,async()=>{
  const old=deferred<Response>(),current=deferred<Response>();let reads=0
  const denied=vi.fn()
  vi.spyOn(globalThis,'fetch').mockImplementation(async()=>{
    reads++
    if(reads===2)return old.promise
    if(reads===(transition==='new-generation'?4:5))return current.promise
    return response(posture())
  })
  const view=render(<CampusSends seat={ACTOR} sessionVersion={1} onUnauthorized={denied}/>)
  await screen.findByLabelText(field);fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}))
  await waitFor(()=>expect(reads).toBe(2))
  if(transition==='A-B-A'){
    view.rerender(<CampusSends seat={{...ACTOR,handle:'other@example.edu'}} sessionVersion={1} onUnauthorized={denied}/>)
    await screen.findByLabelText(field)
  }
  const generation=transition==='new-generation'?2:1
  view.rerender(<CampusSends seat={ACTOR} sessionVersion={generation} onUnauthorized={denied}/>)
  const fresh=await screen.findByLabelText(field);fireEvent.change(fresh,{target:{value:'Fresh-generation draft'}});fresh.focus()
  await act(async()=>old.resolve(new Response('Old expired response',{status:401})))
  expect(denied).not.toHaveBeenCalled();expect(document.activeElement).toBe(fresh)
  expect((fresh as HTMLInputElement).value).toBe('Fresh-generation draft')
  fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));fresh.focus()
  await act(async()=>current.resolve(new Response('Current expired response',{status:401})))
  expect(denied).toHaveBeenCalledTimes(1)
  expect(fresh.isConnected).toBe(false)
  expect(document.activeElement).toBe(screen.getByText(SESSION_REQUIRED))
})

function shellWire(){
  const quarantine=deferred<Response>(),who=deferred<Response>();let whoReads=0,posts=0
  const state={whoStatus:200,whoDelayed:false,login:false}
  vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
    const url=String(input)
    if(url.endsWith('/whoami')){whoReads++;return state.whoDelayed?who.promise:response(state.whoStatus===200?ACTOR:null,state.whoStatus)}
    if(init?.method){posts++;if(state.login&&url.endsWith('/login'))return response({});throw Error('No consequential POST authorized in this fixture')}
    if(url.endsWith('/quarantine'))return quarantine.promise
    if(url.endsWith('/notices'))return response(notices())
    if(url.endsWith('/send-posture'))return response(posture())
    if(url.endsWith('/queue'))return response({rows:[],total:0})
    if(url.endsWith('/dispatch'))return response({pages:[],assignments:[]})
    if(url.endsWith('/escalations'))return response({escalations:[]})
    if(url.endsWith('/holds'))return response({card_id:CARD,overlay:'none',live_overlays:[],unserved:[],in_flight:[],open_tasks:[]})
    if(url.endsWith('/ledger'))return response({card_id:CARD,entries:[],chain:{entries:0,breaks:0,first_break:null,at:'2026-09-14T12:00:00Z',checked:[],unchecked:[]}})
    throw Error(url)
  });return {state,quarantine,who,counts:()=>({whoReads,posts})}
}
for(const outside of [false,true])it(`current guarded401 after admission ${outside?'preserves outside focus':'uses Shell fallback for a removed sibling control'} before body`,async()=>{
  const w=shellWire(),body=deferred<unknown>()
  window.history.replaceState({},'',`/?card=${CARD}`)
  render(<><input aria-label="Outside draft"/><ConsoleShell/></>)
  await screen.findByText(ACTOR.seat)
  const editor=await screen.findByLabelText(field);fireEvent.change(editor,{target:{value:'Private discarded draft'}})
  const owner=outside?screen.getByLabelText('Outside draft'):editor;owner.focus()
  await act(async()=>w.quarantine.resolve({status:401,json:()=>body.promise} as Response))
  await screen.findByText('the seat could not be read')
  expect(editor.isConnected).toBe(false)
  expect(document.activeElement).toBe(outside?owner:screen.getByRole('button',{name:'Reload operator session'}))
  expect(w.counts()).toEqual({whoReads:1,posts:0})
  await act(async()=>body.resolve(null));expect(document.activeElement).toBe(outside?owner:screen.getByRole('button',{name:'Reload operator session'}))
})

it('a new admitted public401 is effective after startup401, while prior loading reads cannot displace it',async()=>{
  const who=deferred<Response>(),pending:Array<ReturnType<typeof deferred<Response>>>=[]
  let gets=0
  vi.spyOn(globalThis,'fetch').mockImplementation(async(input)=>{
    const url=String(input)
    if(url.endsWith('/whoami'))return who.promise
    if(url.endsWith('/notices')){const d=deferred<Response>();pending.push(d);return d.promise}
    if(url.endsWith('/send-posture'))return response(posture())
    if(url.endsWith('/queue'))return response({rows:[],total:0})
    if(url.endsWith('/dispatch'))return response({pages:[],assignments:[]})
    if(url.endsWith('/escalations'))return response({escalations:[]})
    if(url.endsWith('/quarantine'))return response({quarantined:[]})
    if(url.endsWith('/holds'))return response({card_id:CARD,overlay:'none',live_overlays:[],unserved:[],in_flight:[],open_tasks:[]})
    if(url.endsWith('/ledger'))return response({card_id:CARD,entries:[],chain:{entries:0,breaks:0,first_break:null,at:'2026-09-14T12:00:00Z',checked:[],unchecked:[]}})
    throw Error(url)
  })
  window.history.replaceState({},'',`/?card=${CARD}`);render(<ConsoleShell/>)
  await waitFor(()=>expect(pending.length).toBeGreaterThan(0));await turns()
  const loading=[...pending];await act(async()=>loading.at(-1)!.resolve(new Response('Startup public401',{status:401})))
  expect(document.querySelector('.mast .meta')?.textContent).toBe('')
  gets=pending.length
  await act(async()=>who.resolve(response(ACTOR)));await screen.findByText(ACTOR.seat)
  await waitFor(()=>expect(pending.length).toBeGreaterThan(gets))
  const admitted=pending.at(-1)!;await act(async()=>admitted.resolve(new Response('Current public401',{status:401})))
  await screen.findByText('the seat could not be read')
  for(const d of loading)await act(async()=>d.resolve(response(notices())))
  expect(screen.getByText('the seat could not be read')).toBeTruthy()
  expect(screen.queryByRole('button',{name:'Review notice approval'})).toBeNull()
})

it('diagnostic: existing explicit operator reload401 and sign-in completion have no focus recovery',async()=>{
  const w=shellWire();w.state.whoStatus=500
  render(<ConsoleShell/>);const reload=await screen.findByRole('button',{name:'Reload operator session'})
  reload.focus();w.state.whoStatus=401;fireEvent.click(reload)
  await screen.findByRole('region',{name:'Operator sign-in'})
  expect(reload.isConnected).toBe(false);expect(document.activeElement).toBe(document.body)
  fireEvent.change(screen.getByLabelText('Operator handle'),{target:{value:'operator@example.edu'}})
  fireEvent.change(screen.getByLabelText('Password'),{target:{value:'fictional-test-password'}})
  w.state.login=true;w.state.whoStatus=200
  const signIn=screen.getByRole('button',{name:'Sign in'});signIn.focus();fireEvent.click(signIn)
  await screen.findByText(ACTOR.seat)
  expect(signIn.isConnected).toBe(false);expect(document.activeElement).toBe(document.body)
  expect(w.counts()).toEqual({whoReads:3,posts:1})
})
