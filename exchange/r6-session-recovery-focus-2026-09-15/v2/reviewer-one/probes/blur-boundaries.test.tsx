import {useState} from 'react'
import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {ConsoleShell} from '../candidate/web/src/console/ConsoleShell'
import {ACTOR,deferred,posture,response} from '../candidate/web/src/console/freezeFixtures'
afterEach(()=>{cleanup();vi.restoreAllMocks();window.history.replaceState({},'', '/')})
function wire(kind:'reload'|'signin'|'retired'|'child'){
 const body=deferred<unknown>(),held=response(null,kind==='retired'?410:200),decode=vi.spyOn(held,'json').mockImplementation(()=>body.promise)
 const child=deferred<Response>();let reads=0,logins=0,actions=0
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  const url=String(input)
  if(url.endsWith('/whoami'))return ++reads===1?response(kind==='child'?ACTOR:null,kind==='child'?200:kind==='reload'?500:401):held
  if(url.endsWith('/login')){logins++;return kind==='retired'?held:response({})}
  if(init?.method){actions++;throw Error('Unexpected action')}
  if(url.endsWith('/send-posture'))return response(posture())
  if(url.endsWith('/queue'))return response({rows:[],total:0})
  if(url.endsWith('/dispatch'))return response({pages:[],assignments:[]})
  if(url.endsWith('/escalations'))return response({escalations:[]})
  if(url.endsWith('/quarantine'))return kind==='child'?child.promise:response({quarantined:[]})
  throw Error(url)
 })
 return {body,decode,child,counts:()=>({reads,logins,actions})}
}
async function begin(kind:'reload'|'signin'|'retired'){
 if(kind==='reload')return await screen.findByRole('button',{name:'Reload operator session'})
 fireEvent.change(await screen.findByLabelText('Operator handle'),{target:{value:'fictional@example.edu'}})
 fireEvent.change(screen.getByLabelText('Password'),{target:{value:'fictional-password'}})
 return screen.getByRole('button',{name:'Sign in'})
}
for(const kind of ['reload','signin','retired'] as const){
 for(const move of ['explicit-blur','null-focusout','depart-return','ordinary-removal'] as const){
  it(`${kind}: ${move} preserves local claim semantics during commit gap`,async()=>{
   const s=wire(kind);render(<><input aria-label="Outside work"/><ConsoleShell/></>);const origin=await begin(kind)
   const outside=screen.getByLabelText('Outside work');origin.focus();fireEvent.click(origin);await waitFor(()=>expect(s.decode).toHaveBeenCalledTimes(1))
   await act(async()=>{
    s.body.resolve(kind==='retired'?{detail:'Fictional password route retired.'}:ACTOR);await Promise.resolve();await Promise.resolve()
    expect(origin.isConnected).toBe(true)
    if(move==='explicit-blur'){origin.blur();expect(document.activeElement).toBe(document.body)}
    // A narrowly synthetic event-level check of the null relatedTarget branch.
    // It is not presented as a native keyboard/browser departure witness.
    if(move==='null-focusout')fireEvent.focusOut(origin,{relatedTarget:null})
    if(move==='depart-return'){outside.focus();origin.focus();expect(document.activeElement).toBe(origin)}
   })
   const target=kind==='retired'?await screen.findByRole('link',{name:'Sign in with your campus account'}):await screen.findByText(ACTOR.seat)
   expect(origin.isConnected).toBe(false);expect(document.activeElement).toBe(move==='ordinary-removal'?target:document.body)
   expect(s.counts()).toEqual({reads:kind==='retired'?1:2,logins:kind==='reload'?0:1,actions:0})
  })
 }
}
for(const kind of ['signin','retired'] as const)it(`${kind}: tracked inside owner can subsequently relinquish to React-removed outside control`,async()=>{
 const s=wire(kind);let hide!:()=>void
 function Parent(){const[shown,setShown]=useState(true);hide=()=>setShown(false);return <>{shown?<input aria-label="Outside work"/>:<span/>}<ConsoleShell/></>}
 render(<Parent/>);const origin=await begin(kind),inside=screen.getByLabelText('Password'),outside=screen.getByLabelText('Outside work')
 origin.focus();fireEvent.click(origin);await waitFor(()=>expect(s.decode).toHaveBeenCalledTimes(1))
 await act(async()=>{
  s.body.resolve(kind==='retired'?{detail:'Fictional password route retired.'}:ACTOR);await Promise.resolve();await Promise.resolve()
  inside.focus();expect(document.activeElement).toBe(inside);outside.focus();hide()
 })
 if(kind==='retired')await screen.findByRole('link',{name:'Sign in with your campus account'});else await screen.findByText(ACTOR.seat)
 expect(outside.isConnected).toBe(false);expect(document.activeElement).toBe(document.body);expect(s.counts().actions).toBe(0)
})
for(const move of ['owned','outside-removed'] as const)it(`current child401 keeps ${move} focus boundary at its actual callback`,async()=>{
 const s=wire('child');let hide!:()=>void
 function Parent(){const[shown,setShown]=useState(true);hide=()=>setShown(false);return <>{shown?<input aria-label="Outside work"/>:<span/>}<ConsoleShell/></>}
 render(<Parent/>);const origin=await screen.findByLabelText('Why this campus stops, in your words'),outside=screen.getByLabelText('Outside work')
 origin.focus()
 await act(async()=>{
  s.child.resolve(response(null,401));await Promise.resolve();await Promise.resolve();await Promise.resolve();await Promise.resolve()
  expect(origin.isConnected).toBe(true)
  if(move==='outside-removed'){outside.focus();hide()}
 })
 const reload=await screen.findByRole('button',{name:'Reload operator session'})
 expect(screen.queryByText(ACTOR.seat)).toBeNull();expect(origin.isConnected).toBe(false)
 expect(document.activeElement).toBe(move==='owned'?reload:document.body);expect(s.counts()).toEqual({reads:1,logins:0,actions:0})
})
