import {useState} from 'react'
import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {ConsoleShell} from '../candidate/web/src/console/ConsoleShell'
import {ACTOR,deferred,posture,response} from '../candidate/web/src/console/freezeFixtures'

afterEach(()=>{cleanup();vi.restoreAllMocks();window.history.replaceState({},'', '/')})
function wire(initial:number){
 const s={reads:0,logins:0,posts:0,who:()=>Promise.resolve(response(initial===200?ACTOR:null,initial)),
  login:()=>Promise.resolve(response({})),hook:null as null|((url:string)=>Promise<Response>|undefined)}
 vi.spyOn(globalThis,'fetch').mockImplementation((input,init)=>{
  const url=String(input)
  if(url.endsWith('/whoami')){s.reads++;return s.who()}
  if(url.endsWith('/login')){s.logins++;return s.login()}
  if(init?.method){s.posts++;return Promise.reject(Error('Unexpected consequential request'))}
  const held=s.hook?.(url);if(held)return held
  if(url.endsWith('/send-posture'))return Promise.resolve(response(posture()))
  if(url.endsWith('/queue'))return Promise.resolve(response({rows:[],total:0}))
  if(url.endsWith('/dispatch'))return Promise.resolve(response({pages:[],assignments:[]}))
  if(url.endsWith('/escalations'))return Promise.resolve(response({escalations:[]}))
  if(url.endsWith('/quarantine'))return Promise.resolve(response({quarantined:[]}))
  return Promise.reject(Error(url))
 });return s
}
function surround(){
 let remove!:()=>void
 function Around(){const [shown,setShown]=useState(true);remove=()=>setShown(false);return <>{shown?<input aria-label="Independent outside draft"/>:<span/>}<ConsoleShell/></>}
 render(<Around/>);return {remove, outside:screen.getByLabelText('Independent outside draft')}
}
async function fill(){
 fireEvent.change(await screen.findByLabelText('Operator handle'),{target:{value:'independent@example.edu'}})
 fireEvent.change(screen.getByLabelText('Password'),{target:{value:'fictional-password'}})
 return screen.getByRole('button',{name:'Sign in'})
}

// These cases act after decoding has queued the terminal state, while the old
// focused nodes are still connected. No focusout is manufactured: focus()/blur()
// generate the DOM focus events, and React owns any outside-node removal.
for(const kind of ['reload','signin','retired'] as const){
 for(const move of ['null-blur','leave-return','continuous','chain-depart'] as const){
  it(`${kind} ${move} uses continuous ownership across the parse/commit boundary`,async()=>{
   const s=wire(kind==='reload'?500:401),around=surround(),body=deferred<unknown>()
   const held=response(null,kind==='retired'?410:200),decode=vi.spyOn(held,'json').mockImplementation(()=>body.promise)
   const owner=kind==='reload'?await screen.findByRole('button',{name:'Reload operator session'}):await fill()
   if(kind==='retired')s.login=()=>Promise.resolve(held);else s.who=()=>Promise.resolve(held)
   owner.focus();fireEvent.click(owner);await waitFor(()=>expect(decode).toHaveBeenCalledTimes(1))
   const related:unknown[]=[];owner.addEventListener('focusout',e=>related.push((e as FocusEvent).relatedTarget))
   await act(async()=>{
    body.resolve(kind==='retired'?{detail:'This fictional campus uses its identity provider.'}:ACTOR)
    await Promise.resolve();await Promise.resolve()
    expect(owner.isConnected).toBe(true);expect(document.activeElement).toBe(owner)
    if(move==='null-blur'){
     owner.blur();expect(related).toEqual([null]);expect(document.activeElement).toBe(document.body)
    }else if(move==='leave-return'){
     around.outside.focus();owner.focus();expect(document.activeElement).toBe(owner)
    }else {
     if(kind!=='reload'){
      screen.getByLabelText('Operator handle').focus()
      screen.getByLabelText('Password').focus()
      owner.focus()
      screen.getByLabelText('Password').focus()
     }
     if(move==='chain-depart'){
      around.outside.focus();around.remove()
      expect(around.outside.isConnected).toBe(true);expect(document.activeElement).toBe(around.outside)
     }
    }
   })
   const destination=kind==='retired'?await screen.findByRole('link',{name:'Sign in with your campus account'}):await screen.findByText(ACTOR.seat)
   expect(owner.isConnected).toBe(false)
   expect(document.activeElement).toBe(move==='continuous'?destination:document.body)
   expect(s.posts).toBe(0);expect(s.logins).toBe(kind==='reload'?0:1);expect(s.reads).toBe(kind==='retired'?1:2)
  })
 }
}

for(const move of ['null-blur','leave-return','same-shell-chain','outside-removed','surviving-shell'] as const){
 it(`current guarded child401 ${move} respects focus movement after revocation queues`,async()=>{
  const pending=deferred<Response>(),s=wire(200);s.hook=url=>url.endsWith('/dispatch')?pending.promise:undefined
  const around=surround(),owner=await screen.findByLabelText('Why this campus stops, in your words')
  owner.focus();fireEvent.change(owner,{target:{value:'Keep this fictional account.'}})
  const next=screen.getByRole('button',{name:'Review campus send stop'})
  const survivor=screen.getByRole('button',{name:'Reload send posture'})
  const json=vi.fn(),r={get status(){statusReads++;return 401},ok:false,json} as unknown as Response
  let statusReads=0
  await act(async()=>{
   pending.resolve(r);await Promise.resolve();await Promise.resolve();await Promise.resolve()
   expect(statusReads).toBeGreaterThan(0);expect(owner.isConnected).toBe(true)
   if(move==='null-blur')owner.blur()
   if(move==='leave-return'){around.outside.focus();owner.focus()}
   if(move==='same-shell-chain'){next.focus();owner.focus();next.focus()}
   if(move==='outside-removed'){around.outside.focus();around.remove();expect(around.outside.isConnected).toBe(true)}
   if(move==='surviving-shell')survivor.focus()
  })
  const reload=await screen.findByRole('button',{name:'Reload operator session'})
  expect(owner.isConnected).toBe(false);expect(screen.queryByText(ACTOR.seat)).toBeNull();expect(json).not.toHaveBeenCalled()
  expect(document.activeElement).toBe(move==='same-shell-chain'?reload:move==='surviving-shell'?survivor:document.body)
  expect(s.reads).toBe(1);expect(s.posts).toBe(0)
 })
}

it('an unowned SignIn heading retains focus when retirement removes only the form',async()=>{
 const s=wire(401),body=deferred<unknown>(),r=response(null,410),decode=vi.spyOn(r,'json').mockImplementation(()=>body.promise)
 render(<ConsoleShell/>);const owner=await fill();s.login=()=>Promise.resolve(r);owner.focus();fireEvent.click(owner)
 await waitFor(()=>expect(decode).toHaveBeenCalledTimes(1));const heading=screen.getByRole('heading',{name:'Sign in to the console'})
 await act(async()=>{body.resolve({detail:'Fictional retired password route.'});await Promise.resolve();await Promise.resolve();heading.focus()})
 await screen.findByRole('link',{name:'Sign in with your campus account'})
 expect(heading.isConnected).toBe(true);expect(document.activeElement).toBe(heading);expect(s.reads).toBe(1)
})

it('a new explicit recovery establishes new ownership after a prior null departure',async()=>{
 const s=wire(401),body=deferred<unknown>(),r=response(null),decode=vi.spyOn(r,'json').mockImplementation(()=>body.promise)
 render(<ConsoleShell/>);const owner=await fill();s.who=()=>Promise.resolve(r);owner.focus();fireEvent.click(owner)
 await waitFor(()=>expect(decode).toHaveBeenCalledTimes(1))
 await act(async()=>{body.resolve({});await Promise.resolve();await Promise.resolve();owner.blur()})
 const reload=await screen.findByRole('button',{name:'Reload operator session'});expect(document.activeElement).toBe(document.body)
 s.who=()=>Promise.resolve(response(ACTOR));reload.focus();fireEvent.click(reload)
 const identity=await screen.findByText(ACTOR.seat);expect(document.activeElement).toBe(identity);expect(s.reads).toBe(3);expect(s.posts).toBe(0)
})
