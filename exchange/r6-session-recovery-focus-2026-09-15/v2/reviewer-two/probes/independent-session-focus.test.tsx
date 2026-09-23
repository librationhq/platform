import {StrictMode,useState} from 'react'
import {act,cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import {afterEach,expect,it,vi} from 'vitest'
import {ConsoleShell} from '../candidate/web/src/console/ConsoleShell'
import {ACTOR,RAW,deferred,posture,response,review} from '../candidate/web/src/console/freezeFixtures'
import {PENDING,PRIOR} from '../candidate/web/src/console/freezeReview'
afterEach(()=>{cleanup();vi.restoreAllMocks();window.history.replaceState({},'', '/')})
function wire(initial=500){
 const s={who:()=>Promise.resolve(response(initial===200?ACTOR:null,initial)),login:()=>Promise.resolve(response({})),whoReads:0,logins:0,finals:0,
  hook:null as null|((url:string,init?:RequestInit)=>Promise<Response>|Response|undefined)}
 vi.spyOn(globalThis,'fetch').mockImplementation(async(input,init)=>{
  const url=String(input)
  if(url.endsWith('/whoami')){s.whoReads++;return s.who()}
  if(url.endsWith('/login')){s.logins++;return s.login()}
  const v=s.hook?.(url,init);if(v)return v
  if(init?.method){s.finals++;throw Error('Unexpected consequential request')}
  if(url.endsWith('/send-posture'))return response(posture())
  if(url.endsWith('/queue'))return response({rows:[],total:0})
  if(url.endsWith('/dispatch'))return response({pages:[],assignments:[]})
  if(url.endsWith('/escalations'))return response({escalations:[]})
  if(url.endsWith('/quarantine'))return response({quarantined:[]})
  throw Error(url)
 });return s
}
async function fill(){
 fireEvent.change(await screen.findByLabelText('Operator handle'),{target:{value:'fictional@example.edu'}})
 fireEvent.change(screen.getByLabelText('Password'),{target:{value:'fictional-password'}})
 return screen.getByRole('button',{name:'Sign in'}) as HTMLButtonElement
}
for(const code of [201,204,404])it(`WhoAmI${code} cannot admit an operator even with a valid-looking actor body`,async()=>{
 const s=wire(401),bodySpy=vi.fn(async()=>ACTOR);render(<ConsoleShell/>);const button=await fill();button.focus()
 const r=new Response(code===204?null:'ignored',{status:code});r.json=bodySpy;s.who=()=>Promise.resolve(r)
 fireEvent.click(button);const reload=await screen.findByRole('button',{name:'Reload operator session'})
 expect(bodySpy).not.toHaveBeenCalled();expect(screen.queryByText(ACTOR.seat)).toBeNull();expect(document.activeElement).toBe(reload)
 expect(s.logins).toBe(1);expect(s.finals).toBe(0)
})
it('Tab-equivalent movement inside retained form tracks current ownership through identity-read retry',async()=>{
 const s=wire(401),body=deferred<unknown>();render(<ConsoleShell/>);const button=await fill();const form=button.closest('form')!
 const r=response(null);const decode=vi.spyOn(r,'json').mockImplementation(()=>body.promise);s.who=()=>Promise.resolve(r)
 button.focus();fireEvent.click(button);await waitFor(()=>expect(decode).toHaveBeenCalledTimes(1))
 const field=screen.getByLabelText('Password') as HTMLInputElement;field.focus();expect(field.readOnly).toBe(true)
 await act(async()=>body.resolve({}));const reload=await screen.findByRole('button',{name:'Reload operator session'})
 expect(form.isConnected).toBe(false);expect(document.activeElement).toBe(reload)
 s.who=()=>Promise.resolve(response(null,401));fireEvent.click(reload);await screen.findByRole('heading',{name:'Sign in to the console'})
 const next=await fill();const nextForm=next.closest('form')!,who=deferred<Response>();s.who=()=>who.promise
 next.focus();fireEvent.click(next);await waitFor(()=>expect(s.whoReads).toBe(4))
 const nextField=screen.getByLabelText('Operator handle') as HTMLInputElement;nextField.focus()
 await act(async()=>who.resolve(response(null,401)))
 expect(nextForm.isConnected).toBe(true);expect(document.activeElement).toBe(nextField);expect(nextField.readOnly).toBe(false)
 expect(next.getAttribute('aria-disabled')).toBe('false');expect(next.disabled).toBe(false);expect(s.logins).toBe(2)
})
it('late decoded WhoAmI after Shell replacement cannot admit or focus its old actor',async()=>{
 const s=wire(),body=deferred<unknown>(),r=response(null),decode=vi.spyOn(r,'json').mockImplementation(()=>body.promise)
 let v=render(<ConsoleShell/>);const reload=await screen.findByRole('button',{name:'Reload operator session'});s.who=()=>Promise.resolve(r);reload.focus();fireEvent.click(reload)
 await waitFor(()=>expect(decode).toHaveBeenCalledTimes(1));v.unmount()
 const newer={...ACTOR,handle:'newer@example.edu',seat:'Example Campus · Newer Operator'};s.who=()=>Promise.resolve(response(newer))
 v=render(<><input aria-label="New outside work"/><ConsoleShell/></>);await screen.findByText(newer.seat)
 const outside=screen.getByLabelText('New outside work');outside.focus();const reads=s.whoReads
 await act(async()=>body.resolve(ACTOR))
 expect(screen.getByText(newer.seat)).toBeTruthy();expect(screen.queryByText(ACTOR.seat)).toBeNull();expect(document.activeElement).toBe(outside);expect(s.whoReads).toBe(reads)
})
it('StrictMode startup obsolete identity completion cannot replace signed-out state or autofocus',async()=>{
 const s=wire(),old=deferred<Response>();s.who=()=>s.whoReads===1?old.promise:Promise.resolve(response(null,401))
 render(<StrictMode><ConsoleShell/></StrictMode>);await screen.findByRole('heading',{name:'Sign in to the console'})
 expect(s.whoReads).toBe(2);expect(document.activeElement).toBe(document.body)
 await act(async()=>old.resolve(response(ACTOR)));expect(screen.queryByText(ACTOR.seat)).toBeNull();expect(document.activeElement).toBe(document.body)
})
it('pending consequential attempt survives explicit recovery and late uncertainty without retry or focus theft',async()=>{
 const s=wire(200),quarantine=deferred<Response>(),final=deferred<Response>();let reads=0,finals=0
 s.hook=(url,init)=>{
  if(url.endsWith('/quarantine'))return ++reads===1?quarantine.promise:response({quarantined:[]})
  if(url.endsWith('/freeze-review'))return response(review())
  if(url.endsWith('/freeze')&&init?.method){finals++;return final.promise}
 }
 render(<ConsoleShell/>);const field=await screen.findByLabelText('Why this campus stops, in your words');fireEvent.change(field,{target:{value:RAW}})
 fireEvent.click(screen.getByRole('button',{name:'Review campus send stop'}));const confirm=await screen.findByRole('button',{name:'Stop campus sends'});confirm.focus();fireEvent.click(confirm)
 await screen.findByText(PENDING);expect(finals).toBe(1)
 await act(async()=>quarantine.resolve(response(null,401)));const reload=await screen.findByRole('button',{name:'Reload operator session'})
 reload.focus();fireEvent.click(reload);const identity=await screen.findByText(ACTOR.seat);expect(document.activeElement).toBe(identity)
 await screen.findByText(PRIOR);expect(screen.queryByRole('button',{name:'Review campus send stop'})).toBeNull()
 await act(async()=>final.resolve(response({},502)));expect(document.activeElement).toBe(identity);expect(screen.getByText(PRIOR)).toBeTruthy();expect(finals).toBe(1)
 s.hook=(url)=>url.endsWith('/send-posture')?response(null,401):undefined
 fireEvent.click(screen.getByRole('button',{name:'Reload send posture'}));await screen.findByText('the seat could not be read')
 expect(screen.queryByText(ACTOR.seat)).toBeNull();expect(finals).toBe(1)
})
for(const move of ['removed-outside','surviving-outside','stays-owned'] as const)it(`terminal parsing/commit gap respects React-owned ${move} focus`,async()=>{
 const s=wire(),body=deferred<unknown>(),r=response(null),decode=vi.spyOn(r,'json').mockImplementation(()=>body.promise)
 let removeOutside!:()=>void
 function Surround(){const [shown,setShown]=useState(true);removeOutside=()=>setShown(false);return <>{shown?<input aria-label="Transient outside work"/>:<span/>}<ConsoleShell/></>}
 render(<Surround/>);const reload=await screen.findByRole('button',{name:'Reload operator session'})
 const outside=screen.getByLabelText('Transient outside work')
 s.who=()=>Promise.resolve(r);reload.focus();fireEvent.click(reload);await waitFor(()=>expect(decode).toHaveBeenCalledTimes(1))
 await act(async()=>{
  body.resolve(ACTOR);await Promise.resolve();await Promise.resolve()
  expect(reload.isConnected).toBe(true)
  if(move!=='stays-owned')outside.focus()
  if(move==='removed-outside'){
   removeOutside()
   // Both terminal state and outside removal are queued. React still owns
   // this node and will remove it itself in the upcoming commit.
   expect(outside.isConnected).toBe(true);expect(document.activeElement).toBe(outside)
  }
 })
 const identity=await screen.findByText(ACTOR.seat)
 if(move==='removed-outside')expect(outside.isConnected).toBe(false)
 expect(document.activeElement).toBe(move==='removed-outside'?document.body:move==='surviving-outside'?outside:identity)
})
it('retired410 parsing/commit gap also respects departure to a removed React-owned outside control',async()=>{
 const s=wire(401),body=deferred<unknown>(),r=response(null,410),decode=vi.spyOn(r,'json').mockImplementation(()=>body.promise)
 let removeOutside!:()=>void
 function Surround(){const [shown,setShown]=useState(true);removeOutside=()=>setShown(false);return <>{shown?<input aria-label="Transient outside work"/>:<span/>}<ConsoleShell/></>}
 render(<Surround/>);const button=await fill(),outside=screen.getByLabelText('Transient outside work');s.login=()=>Promise.resolve(r)
 button.focus();fireEvent.click(button);await waitFor(()=>expect(decode).toHaveBeenCalledTimes(1))
 await act(async()=>{
  body.resolve({detail:'Fictional campus uses its identity provider.'});await Promise.resolve();await Promise.resolve()
  expect(button.isConnected).toBe(true);outside.focus();removeOutside();expect(document.activeElement).toBe(outside)
 })
 await screen.findByRole('link',{name:'Sign in with your campus account'})
 expect(outside.isConnected).toBe(false);expect(document.activeElement).toBe(document.body);expect(s.whoReads).toBe(1)
})
